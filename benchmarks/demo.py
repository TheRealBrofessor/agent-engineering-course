"""Show a live foundations call, its resolved note, and the course gates."""
import json
from tempfile import TemporaryDirectory

from agent_course.checks import _post_json, check_embedding_response, lookup_foundations_note
from agent_course.cli import main as course_cli
from agent_course.models import ModelConfig
from agent_course.sources import source_route


def main():
    config = ModelConfig.from_env()
    chat = _post_json(*config.chat_request())
    embedding = _post_json(*config.embed_request())
    note = lookup_foundations_note(chat)
    print("Model:", config.chat_model)
    print("Model response:", json.dumps(chat["choices"][0]["message"]))
    print("Resolved tool result:", json.dumps(note))
    if not note or not check_embedding_response(embedding):
        raise SystemExit("Live tool or embedding check failed")
    print("Embedding dimensions:", len(embedding["data"][0]["embedding"]))
    mode, notes = source_route("AI agent model tools memory routing", fetch=lambda _: b"")
    if mode != "offline" or not notes:
        raise SystemExit("Offline fallback probe failed")
    print("Offline fallback probe:", notes[0]["url"])
    with TemporaryDirectory(prefix="purkora-demo-") as root:
        course_cli(["--root", root, "status"])
        if course_cli(["--root", root, "check", "--tier", "0"]):
            raise SystemExit("Tier 0 check failed")
        if course_cli(["--root", root, "check", "--tier", "1"]) != 2:
            raise SystemExit("Tier 1 gate did not reject the skipped tier")


if __name__ == "__main__":
    main()
