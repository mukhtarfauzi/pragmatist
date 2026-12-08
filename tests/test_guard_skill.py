import importlib.util
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("pragmatist_guard", os.path.join(ROOT, "hooks", "guard.py"))
guard = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = guard
spec.loader.exec_module(guard)

REPLACED = {"brainstorming": "perfectionist-think"}


class SkillDecisionTest(unittest.TestCase):
    def project(self, readme):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        if readme is not None:
            os.makedirs(os.path.join(tmp.name, "docs", "features"))
            with open(os.path.join(tmp.name, "docs", "features", "README.md"), "w") as fh:
                fh.write(readme)
        sub = os.path.join(tmp.name, "src")
        os.makedirs(sub)
        return sub  # hooks may run from a subdirectory

    def decide(self, skill, readme):
        data = {"tool_name": "Skill", "tool_input": {"skill": skill}, "cwd": self.project(readme)}
        return guard.skill_decision(data, REPLACED)

    def test_denies_replaced_skill_in_perfectionist_project(self):
        out = self.decide("superpowers:brainstorming", "---\nperfectionist: standard\n---\n# Features\n")
        self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
        reason = out["hookSpecificOutput"]["permissionDecisionReason"]
        self.assertIn("perfectionist-think", reason)
        self.assertIn("/brainstorming", reason)

    def test_allows_in_projects_without_the_key(self):
        self.assertIsNone(self.decide("brainstorming", "# Features\n"))
        self.assertIsNone(self.decide("brainstorming", None))

    def test_allows_other_skills(self):
        self.assertIsNone(self.decide("pdf", "---\nperfectionist: standard\n---\n"))

    def test_shipped_stages_replace_their_skills(self):
        self.assertEqual(guard.REPLACED_SKILLS, {
            "brainstorming": "perfectionist-think",
            "writing-plans": "perfectionist-plan",
            "executing-plans": "perfectionist-build",
            "subagent-driven-development": "perfectionist-build",
        })

    def test_denies_both_executors_with_build(self):
        for skill in ("executing-plans", "subagent-driven-development"):
            data = {"tool_name": "Skill", "tool_input": {"skill": "superpowers:" + skill},
                    "cwd": self.project("---\nperfectionist: standard\n---\n")}
            out = guard.skill_decision(data, guard.REPLACED_SKILLS)
            self.assertEqual(out["hookSpecificOutput"]["permissionDecision"], "deny")
            self.assertIn("perfectionist-build", out["hookSpecificOutput"]["permissionDecisionReason"])


if __name__ == "__main__":
    unittest.main()
