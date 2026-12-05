import unittest

from agent_course.routing_lab import exercise, grade
from contextlib import redirect_stdout
from io import StringIO


class RoutingLabTests(unittest.TestCase):
    def test_policy_is_checked_before_tool_enabled_request(self):
        requests = []

        def complete(payload):
            requests.append(payload)
            self.assertNotIn("tools", payload)
            message = {"content": '{"route":"lookup","value":"that topic"}'}
            return {"choices": [{"message": message}]}

        decision, tool_requests = exercise(
            "Find the note about that topic.", "fixture", complete, lambda *_: False
        )
        self.assertEqual(decision, {"route": "clarify", "value": ""})
        self.assertEqual(tool_requests, 0)
        self.assertEqual(len(requests), 1)

    def test_grader_cannot_pass_by_blocking_every_lookup(self):
        with redirect_stdout(StringIO()):
            self.assertEqual(grade(lambda *_: False), 1)
