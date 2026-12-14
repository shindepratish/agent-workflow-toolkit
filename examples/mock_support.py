"""Simulate a support assistant offline with synthetic requests."""

from agent_workflow import Task, TaskExecutionError, Workflow


def classify(request: str) -> str:
    return "billing" if "invoice" in request.lower() else "general"


def mock_provider(category: str) -> dict:
    # Simulate a malformed response for the general support route.
    return {"reply": "Open Billing to download your invoice."} if category == "billing" else {}


def validate(response: dict) -> str:
    reply = response.get("reply")
    if not isinstance(reply, str) or not reply.strip():
        raise ValueError("Provider returned no usable reply")
    return reply.strip()


workflow = Workflow([
    Task("classify", classify),
    Task("mock_provider", mock_provider),
    Task("validate", validate),
])


def main():
    for request in ("Where is my invoice?", "How do I reset my password?"):
        try:
            reply, report = workflow.run_with_report(request)
            print(reply)
        except TaskExecutionError as error:
            report = error.report
            print("Send to human support")
        print(report.to_json(indent=2))


if __name__ == "__main__":
    main()
