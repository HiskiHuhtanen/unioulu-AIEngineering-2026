import asyncio
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from PIL import Image
import tools
from agent import ROUND_DIR, drawing_loop

LOG_FILE = Path(__file__).resolve().parent / "log.txt"


class Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, text: str) -> int:
        for stream in self.streams:
            stream.write(text)
            stream.flush()
        return len(text)

    def flush(self) -> None:
        for stream in self.streams:
            stream.flush()


async def run_painter(prompt: str) -> None:
    tools.set_canvas(Image.new("RGB", (200, 200), "white"))

    session_service = InMemorySessionService()
    runner = Runner(
        agent=drawing_loop,
        app_name="painting_agent",
        session_service=session_service,
    )
    session = await session_service.create_session(
        app_name="painting_agent",
        user_id="artist",
    )

    message = types.Content(
        role="user",
        parts=[types.Part(text=prompt)],
    )
    async for event in runner.run_async(
        user_id="artist",
        session_id=session.id,
        new_message=message,
    ):  #prints
        if event.content:
            for part in event.content.parts or []:
                if part.text:
                    print(f"[{event.author}] {part.text}")
                if part.function_call:
                    print(
                        f"[{event.author}] {part.function_call.name}: "
                        f"{part.function_call.args}"
                    )
                if part.function_response:
                    print(
                        f"[{event.author}] {part.function_response.name} result: "
                        f"{part.function_response.response}"
                    )


def main() -> None:
    prompt = input("What would you like the painter to draw? ").strip()
    if not prompt:
        raise SystemExit("Please enter a subject to draw.")
    with LOG_FILE.open("w", encoding="utf-8") as log_file:
        with redirect_stdout(Tee(sys.stdout, log_file)), redirect_stderr(
            Tee(sys.stderr, log_file)
        ):
            print(f"Given prompt: {prompt}", flush=True)
            print(
                "Starting Painter and Critic. Each model request times out after "
                "120 seconds.",
                flush=True,
            )
            asyncio.run(run_painter(prompt))
            print(f"Round images saved to {ROUND_DIR}")


if __name__ == "__main__":
    main()
