import pytest

from agent_workflow import TaskExecutionError
from examples.mock_support import workflow


def test_billing_reply():
    reply, report = workflow.run_with_report("Invoice please")
    assert reply == "Open Billing to download your invoice."
    assert report.status == "succeeded"
    assert [task.name for task in report.tasks] == ["classify", "mock_provider", "validate"]


def test_missing_reply():
    with pytest.raises(TaskExecutionError) as caught:
        workflow.run_with_report("Reset my password")
    assert isinstance(caught.value.__cause__, ValueError)
    report = caught.value.report
    assert report.status == "failed"
    assert [task.status for task in report.tasks] == ["succeeded", "succeeded", "failed"]
    assert report.tasks[-1].error_type == "ValueError"
