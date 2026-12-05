import json
import unittest

from agent_course.routing import route_course_prompt


def response(content=None, tool_calls=None):
    return {"choices": [{"message": {"content": content, "tool_calls": tool_calls}}]}


class RouteCoursePromptTests(unittest.TestCase):
    def test_non_lookup_routes_never_expose_a_tool(self):
        for route in ("abstain", "clarify", "reject"):
            with self.subTest(route=route):
                def complete(payload):
                    self.assertNotIn("tools", payload)
                    return response(json.dumps({"route": route, "value": ""}))

                self.assertEqual(route_course_prompt("Request", "test-model", complete)["route"], route)

    def test_lookup_requires_structured_call_with_the_checked_topic(self):
        requests = []
        replies = iter([
            response('{"route":"lookup","value":"memory"}'),
            response(tool_calls=[{"function": {"name": "lookup_note", "arguments": '{"topic":"memory"}'}}]),
        ])

        def complete(payload):
            requests.append(payload)
            return next(replies)

        result = route_course_prompt("Find the note on memory.", "test-model", complete)
        self.assertEqual(result, {"route": "lookup", "value": "memory"})
        self.assertNotIn("tools", requests[0])
        self.assertEqual(requests[1]["tool_choice"], "required")

    def test_fabricated_topic_is_rejected_before_dispatch(self):
        with self.assertRaisesRegex(ValueError, "was not copied"):
            route_course_prompt("Find a note.", "test-model", lambda _: response('{"route":"lookup","value":"made up"}'))

    def test_plain_tool_json_is_rejected(self):
        replies = iter([
            response('{"route":"lookup","value":"memory"}'),
            response('{"name":"lookup_note","arguments":{"topic":"memory"}}'),
        ])
        with self.assertRaisesRegex(ValueError, "Expected one lookup_note"):
            route_course_prompt("Note on memory.", "test-model", lambda _: next(replies))

    def test_unexpected_tool_results_are_rejected(self):
        replies = iter([
            response('{"route":"lookup","value":"memory"}'),
            response(tool_calls=[{"function": {"name": "lookup_note", "arguments": '{"topic":"network"}'}}]),
        ])
        with self.assertRaisesRegex(ValueError, "does not match"):
            route_course_prompt("Note on memory.", "test-model", lambda _: next(replies))
