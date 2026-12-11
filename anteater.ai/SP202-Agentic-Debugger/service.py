"""HTTP bridge between the Fixflow UI (ai-debugger-ui) and the SP-202 agents.

Run from this folder with the project virtual environment:

    .venv\\Scripts\\python.exe -m uvicorn service:app --port 8000

The UI's Express server forwards requests to POST /debug using
AGENT_SERVICE_URL=http://localhost:8000 (see ai-debugger-ui/.env.example).

The agents themselves are unchanged. This module runs the same
Linter -> Analyst -> Fixer -> Documenter sequence as workflow.py, but takes
the code from the request body instead of a file, and lints a temporary copy
so working_code.py is never overwritten.
"""
import tempfile
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from linter import run_linter
from analyst import analyze_issues
from fixer_agent import run_fixer, check_snippet
from documenter_agent import document_code

MAX_ITERATIONS_CAP = 3  # matches the refinement-loop limit in the project spec

app = FastAPI(title="SP-202 Agent Service")


class DebugRequest(BaseModel):
    issue: str
    code: str
    language: str
    maxIterations: int = MAX_ITERATIONS_CAP


def lint_code(code: str) -> dict:
    """Lint a temporary copy of the code. pylint analyses source only; it does not run it."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "candidate.py"
        path.write_text(code, encoding="utf-8")
        return run_linter(str(path))


def build_analyst_report(issue: str, analysis: list[dict]) -> str:
    lines = [f"User-reported issue: {issue}"]
    if analysis:
        lines += [f"Line {a['line']} ({a['type']}): {a['message']}" for a in analysis]
    else:
        lines.append("The linter found issues; see the linter output.")
    return "\n".join(lines)


async def run_debug_session(issue: str, code: str, max_iterations: int) -> dict:
    current = code
    iterations = 0
    analysis: list[dict] = []

    linter_result = lint_code(current)

    while linter_result["status"] != "PASS" and iterations < max_iterations:
        state = analyze_issues({
            "linter_result": linter_result,
            "analysis_results": [],
            "status": "START",
        })
        analysis = state["analysis_results"]

        fixer_result = await run_fixer(current, build_analyst_report(issue, analysis))
        current = fixer_result["code"]
        iterations += 1

        linter_result = lint_code(current)

    lint_passed = linter_result["status"] == "PASS"
    documentation = await document_code(current) if lint_passed else ""

    if analysis:
        explanation = "\n".join(
            f"Line {a['line']} ({a['type']}): {a['message']}" for a in analysis
        )
    else:
        explanation = "The submitted code passed linting; no changes were needed."

    return {
        "fixedCode": current,
        "explanation": explanation,
        "documentation": documentation,
        "lintPassed": lint_passed,
        "iterations": iterations,
        "issues": [
            {"severity": i["type"], "message": i["message"], "line": i["line"]}
            for i in linter_result["issues"]
        ],
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/debug")
async def debug(req: DebugRequest):
    if req.language.strip().lower() != "python":
        raise HTTPException(
            status_code=400,
            detail=f"The SP-202 agents currently support Python only; received {req.language!r}.",
        )

    try:
        check_snippet(req.code)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    max_iterations = max(1, min(req.maxIterations, MAX_ITERATIONS_CAP))

    try:
        return await run_debug_session(req.issue, req.code, max_iterations)
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
