import asyncio
from io import BytesIO
import os
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from PIL import Image, ImageDraw
import tools

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

#make the model
model = LiteLlm(
    model=f"openai/{os.environ['LEHMUS_GEMMA_ID']}",
    api_base=os.environ["LEHMUS_BASE_URL"],
    api_key=os.environ["LEHMUS_GEMMA_API_KEY"],
)

#give it "personality"
root_agent = LlmAgent(
    name="painter",
    model=model,
    instruction=(
        "You are a painter. Draw the picture requested by the user on the "
        "500x500 canvas. Use the drawing tools several times to make a "
        "recognizable picture. Coordinates must be between 0 and 499. "
        "Use colors that suit the subject. For polygons, pass coordinates as "
        "a flat list of alternating x and y integers."
    ),
    tools=[tools.draw_line, tools.draw_rectangle, tools.draw_ellipse, tools.draw_text, tools.draw_arc, tools.draw_polygon],
)


async def run_painter(prompt: str) -> None:
    canvas = Image.new("RGB", (500, 500), "white")
    tools.set_canvas(canvas)
    image = BytesIO()
    canvas.save(image, format="PNG")

    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name="painting_agent",
        session_service=session_service,
    )
    session = await session_service.create_session(
        app_name="painting_agent",
        user_id="artist",
    )

    message = types.Content(
        role="user",
        parts=[
            types.Part(text=prompt),
            types.Part(
                inline_data=types.Blob(
                    mime_type="image/png",
                    data=image.getvalue(),
                )
            ),
        ],
    )
    async for event in runner.run_async(
        user_id="artist",
        session_id=session.id,
        new_message=message,
    ):
        if event.is_final_response() and event.content:
            for part in event.content.parts or []:
                if part.text:
                    print(part.text)


def main() -> None:
    prompt = input("What would you like the painter to draw? ").strip()
    if not prompt:
        raise SystemExit("Please enter a subject to draw.")
    asyncio.run(run_painter(prompt))
    print(f"Picture saved to {tools.image_file}")


if __name__ == "__main__":
    main()
