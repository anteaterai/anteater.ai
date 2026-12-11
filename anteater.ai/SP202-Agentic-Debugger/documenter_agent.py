from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.runners import InMemoryRunner
from google.genai import types


MODEL = "gemini-3.6-flash"

documenter_llm = LlmAgent(
    name="documenter_llm",
    model=MODEL,
    generate_content_config=types.GenerateContentConfig(max_output_tokens=256),
    instruction="""Briefly document the supplied Python code snippet for a developer.

In at most 150 words, summarize its purpose and the key functions, inputs,
outputs, or notable errors. Use concise bullets. Do not reproduce the code.
Do not guess about details that are not apparent from the snippet.

Code snippet:
{code_snippet}
""",
    output_key="documentation",
)


async def document_code(code: str) -> str:
    """Generate developer-facing documentation for a Python code snippet."""
    if not code.strip():
        raise ValueError("No code was provided to document.")

    load_dotenv(Path(__file__).with_name(".env"))
    app_name = "sp202_documenter"
    user_id = "sp202_user"
    runner = InMemoryRunner(agent=documenter_llm, app_name=app_name)
    session = await runner.session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        state={"code_snippet": code},
    )

    async for _ in runner.run_async(
        user_id=user_id,
        session_id=session.id,
        new_message=types.Content(
            role="user",
            parts=[types.Part(text="Document this code snippet.")],
        ),
    ):
        pass

    final = await runner.session_service.get_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session.id,
    )
    documentation = final.state.get("documentation")
    if not isinstance(documentation, str) or not documentation.strip():
        raise RuntimeError("The documenter agent returned no documentation.")
    return documentation.strip()
