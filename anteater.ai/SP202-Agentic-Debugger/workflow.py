import asyncio

from state import (
    create_state,
    update_linter_result,
    increase_iteration,
    can_continue,
    save_working_code
)

from linter import run_linter
from analyst import analyze_issues
from fixer_agent import run_fixer
from documenter_agent import document_code


async def run_workflow(file_name: str):
    state = create_state(file_name)

    print("Starting SP-202 workflow")
    print("Original file:", state["file_name"])
    print("Working file:", state["working_file"])
    print("Status:", state["status"])
    print()

    save_working_code(state)
    validation_attempt = 1

    while True:
        print("Validation attempt:", validation_attempt)

        linter_result = run_linter(state["working_file"])
        state = update_linter_result(state, linter_result)

        print("Linter issues:", state["linter_result"]["issue_count"])
        print("Linter status:", state["linter_result"]["status"])
        print("System state:", state["status"])

        if state["status"] == "LINTER_PASS":
            print("Working code passed linting.")
            break

        print("Code requires analysis.")

        state = analyze_issues(state)

        print("Analysis status:", state["status"])
        print("Issues analyzed:", len(state["analysis_results"]))

        if state["status"] == "ANALYSIS_FAILED":
            print("Analysis failed.")
            break

        print("Code requires refinement.")

        if not can_continue(state):
            print("Maximum iterations reached.")
            break

        analyst_report = "\n".join(
            f"Line {issue['line']} ({issue['type']}): {issue['message']}"
            for issue in state["analysis_results"]
        )
        if not analyst_report:
            analyst_report = "The linter found issues; see the linter output."

        fixer_result = await run_fixer(state["current_code"], analyst_report)
        state["current_code"] = fixer_result["code"]
        state["fixer_lint_passed"] = fixer_result["lint_passed"]
        state["fixer_lint_report"] = fixer_result["lint_report"]
        print("Fixer lint status:", "PASS" if fixer_result["lint_passed"] else "FAIL")

        state = save_working_code(state)
        state = increase_iteration(state)

        print("Working code saved.")
        print("Refinement cycle completed.")
        print("Iteration:", state["iteration"])
        print()

        validation_attempt += 1

    if state["status"] == "LINTER_PASS":
        print("Documenting validated code...")
        state["documentation"] = await document_code(state["current_code"])
        print("\n--- CODE DOCUMENTATION ---\n")
        print(state["documentation"])
    else:
        state["documentation"] = ""
        print("Documentation skipped because the code did not pass linting.")

    print()
    print("Workflow finished")
    print("Original file:", state["file_name"])
    print("Working file:", state["working_file"])
    print("Final status:", state["status"])
    print("Iterations:", state["iteration"])
    return state


if __name__ == "__main__":
    asyncio.run(run_workflow(input("Enter Python file to analyze: ")))