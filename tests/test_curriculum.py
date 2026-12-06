import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

from agent_course.catalog import TIERS


ROOT = Path(__file__).resolve().parent.parent


class CurriculumTests(unittest.TestCase):
    def test_catalog_is_complete_and_contiguous(self):
        self.assertEqual([t["id"] for t in TIERS], list(range(8)))
        self.assertTrue(all(t["implemented"] for t in TIERS))
        self.assertEqual(len({t["lesson"] for t in TIERS}), 8)

    def test_every_tier_has_original_lesson_and_honest_readiness(self):
        for tier in TIERS:
            with self.subTest(tier=tier["id"]):
                path = ROOT / tier["lesson"]
                self.assertTrue(path.is_file(), path)
                text = path.read_text(encoding="utf-8").lower()
                self.assertIn(f"tier {tier['id']}", text)
                self.assertIn("gate", text)
                self.assertIn("made with", text)
                self.assertIn("runnable", text)
                self.assertNotIn("roadmap only", text)

    def test_advanced_lessons_are_complete_teaching_labs(self):
        required_sections = (
            "## Learning objective", "## Prerequisites", "## Worked example",
            "## Graded lab", "## Common mistakes", "## Self-check",
            "## Evidence and submission",
        )
        contracts = {
            2: ("answer(query, retrieve)", "rag_agent.py"),
            3: ("evaluate(cases)", "evaluate.py"),
            4: ("baseline(task)", "customized(task)", "approve(command)", "customize.py"),
            5: ("run(task, budget)", "deep_agent.py"),
            6: ("authorize(action)", "policy.py"),
            7: ("run(task, harnesses", "harness.py"),
        }
        for tier in range(2, 8):
            with self.subTest(tier=tier):
                text = (ROOT / f"curriculum/tier-{tier}.md").read_text(encoding="utf-8")
                for section in required_sections:
                    self.assertIn(section, text)
                self.assertIn("expected output", text.lower())
                self.assertIn("why this matters", text.lower())
                self.assertIn("--attest", text)
                self.assertIn("fixture", text.lower())
                for interface in contracts[tier]:
                    self.assertIn(interface, text)

    def test_tier_one_links_to_the_existing_tier_two_lab(self):
        text = (ROOT / "curriculum/tier-1.md").read_text(encoding="utf-8")
        self.assertIn("[Tier 2 — Agentic RAG](tier-2.md)", text)
        self.assertNotIn("promotion to Tier 2 will fail closed", text)

    def test_readme_explains_no_keys_and_sequential_promotion(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        for term in ("zero api keys", "tier 0", "tier 7", "python -m agent_course status",
                     "python -m agent_course check", "python -m agent_course submit", "locked"):
            self.assertIn(term, readme)
        for secret_name in ("tavily_api_key", "nvidia_api_key", "openai_api_key"):
            self.assertNotIn(secret_name, readme)

    def test_internal_markdown_links_resolve(self):
        markdown_files = [ROOT / name for name in ("README.md", "PROGRESS.md", "HANDOFF.md")]
        markdown_files.extend(sorted((ROOT / "curriculum").glob("*.md")))
        link_pattern = re.compile(r"\[[^]]*\]\(([^)]+)\)")
        for document in markdown_files:
            for raw_target in link_pattern.findall(document.read_text(encoding="utf-8")):
                with self.subTest(document=document.relative_to(ROOT), target=raw_target):
                    target = raw_target.strip().split(maxsplit=1)[0].strip("<>")
                    parsed = urlsplit(target)
                    if parsed.scheme or target.startswith(("#", "//")):
                        continue
                    linked_path = unquote(parsed.path)
                    if not linked_path:
                        continue
                    resolved = (document.parent / linked_path).resolve()
                    self.assertTrue(resolved.is_relative_to(ROOT), "link escapes repository")
                    self.assertTrue(resolved.exists(), f"missing link target: {resolved}")


if __name__ == "__main__":
    unittest.main()
