import unittest

from app.services.agent import AgentService


class Day2WorkflowTests(unittest.TestCase):
    def test_infers_multi_step_workflow_from_request(self):
        service = AgentService.__new__(AgentService)

        plan = service._infer_workflow_steps(
            "Research the latest AI news, summarize it, and draft an email update"
        )

        self.assertEqual(plan, ["web_search", "summarize_text", "generate_email"])

    def test_infers_slack_and_email_steps(self):
        service = AgentService.__new__(AgentService)

        plan = service._infer_workflow_steps(
            "Summarize this report and send it to Slack and email"
        )

        self.assertIn("summarize_text", plan)
        self.assertIn("send_slack_message", plan)
        self.assertIn("generate_email", plan)


if __name__ == "__main__":
    unittest.main()
