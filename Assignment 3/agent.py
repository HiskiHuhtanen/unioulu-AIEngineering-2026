import os
from io import BytesIO
from pathlib import Path
from dotenv import load_dotenv
from google.adk.agents import LlmAgent, LoopAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_request import LlmRequest
from google.adk.models.lite_llm import LiteLlm
from google.genai import types
from PIL import Image

import tools

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

MAX_ROUNDS = 30
MODEL_TIMEOUT_MS = 120_000
ROUND_DIR = Path(__file__).resolve().parent / "rounds"

#make the model
model = LiteLlm(
    model=f"openai/{os.environ['LEHMUS_GEMMA_ID']}",
    api_base=os.environ["LEHMUS_BASE_URL"],
    api_key=os.environ["LEHMUS_GEMMA_API_KEY"],
)

model_request_config = types.GenerateContentConfig(
    http_options=types.HttpOptions(timeout=MODEL_TIMEOUT_MS)
)

#give it "personality"
painter_agent = LlmAgent(
    name="painter",
    model=model,
    generate_content_config=model_request_config,
    instruction=(
        "You are a painter. Draw the requested subject on the 200x200 canvas. "
        "Inspect the attached current image before drawing. Use the drawing "
        "tools several times and keep coordinates between 0 and 199. For "
        "polygons, pass a flat list of alternating x and y integers. In later "
        "rounds, follow the Critic's feedback from the previous tool response."
    ),
    tools=[tools.draw_line, tools.draw_rectangle, tools.draw_ellipse, tools.draw_text, tools.draw_arc, tools.draw_polygon],
)


def attach_canvas(context: CallbackContext, request: LlmRequest) -> None:
    if context.state.get("canvas_attached"):
        return
    image = BytesIO()
    tools.canvas.save(image, format="PNG")
    request.contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part(text="Current rendered canvas:"),
                types.Part(
                    inline_data=types.Blob(
                        mime_type="image/png",
                        data=image.getvalue(),
                    )
                ),
            ],
        )
    )
    context.state["canvas_attached"] = True


def reset_canvas_attachment(context: CallbackContext) -> None:
    context.state["canvas_attached"] = False


def save_round(context: CallbackContext) -> None:
    reset_canvas_attachment(context)
    round_number = context.state.get("round_count", 0) + 1
    context.state["round_count"] = round_number
    ROUND_DIR.mkdir(parents=True, exist_ok=True)
    tools.canvas.save(ROUND_DIR / f"round_{round_number:03}.png")


critic_agent = LlmAgent(
    name="critic",
    model=model,
    generate_content_config=model_request_config,
    instruction=(
        "You are a visual critic. Inspect the attached canvas image and give "
        "an assessment. Make exactly one tool call for this review. Call "
        "redo_with_feedback(feedback) with specific improvements if anything "
        "should be better, then finish your turn with a short message and do "
        "not call another tool. Call end_iterations() only when the requested "
        "subject is clear, the composition is coherent, and important details "
        "are present. Make sure the image fits the given prompt and is visually pleasing "
        "Pay attention to the background. Make sure it is not dull. "
    ),
    tools=[tools.redo_with_feedback, tools.end_iterations],
    before_agent_callback=save_round,
    before_model_callback=attach_canvas,
)

painter_agent.before_agent_callback = reset_canvas_attachment
painter_agent.before_model_callback = attach_canvas
drawing_loop = LoopAgent(
    name="painter_critic_loop",
    sub_agents=[painter_agent, critic_agent],
    max_iterations=MAX_ROUNDS,
)
