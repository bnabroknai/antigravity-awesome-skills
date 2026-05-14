import importlib.util
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
TOOLS_SCRIPTS_DIR = REPO_ROOT / "tools" / "scripts"
if str(TOOLS_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_SCRIPTS_DIR))

def load_module(relative_path: str, module_name: str):
    module_path = REPO_ROOT / relative_path
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module

auto_categorize_skills = load_module(
    "tools/scripts/auto_categorize_skills.py",
    "auto_categorize_skills"
)

class TestAutoCategorizeSkills(unittest.TestCase):
    def test_categorize_skill_exact_match(self):
        # 'react' is a keyword for 'web-development'
        self.assertEqual(
            auto_categorize_skills.categorize_skill("React Component", "A simple UI component"),
            "web-development"
        )

    def test_categorize_skill_case_insensitive(self):
        # 'PYTHON' should match 'python' in backend
        self.assertEqual(
            auto_categorize_skills.categorize_skill("PYTHON SCRIPT", "backend automation"),
            "backend"
        )

    def test_categorize_skill_substring_match(self):
        # 'nextjs' is a keyword for 'web-development'.
        self.assertEqual(
            auto_categorize_skills.categorize_skill("MyNextJSApp", "web app"),
            "web-development"
        )

    def test_categorize_skill_ai_ml(self):
        self.assertEqual(
            auto_categorize_skills.categorize_skill("LLM Prompting", "large language models"),
            "ai-ml"
        )

    def test_categorize_skill_security(self):
        self.assertEqual(
            auto_categorize_skills.categorize_skill("Encryption Tool", "Uses AES-256"),
            "security"
        )

    def test_categorize_skill_multiple_keywords_highest_score(self):
        # Name has 'react' (web: +2)
        # Description has 'nodejs' (backend: +2) and 'express' (backend: +2)
        # backend should win with 4 points vs 2 points
        self.assertEqual(
            auto_categorize_skills.categorize_skill("React Frontend", "Connects to a nodejs express backend"),
            "backend"
        )

    def test_categorize_skill_no_match(self):
        # Using words that definitely don't appear in CATEGORY_KEYWORDS
        self.assertIsNone(
            auto_categorize_skills.categorize_skill("Zylophone", "Playing music with mallets")
        )

    def test_categorize_skill_empty_input(self):
        self.assertIsNone(
            auto_categorize_skills.categorize_skill("", "")
        )

    def test_word_boundaries(self):
        # 'app' is a keyword for 'mobile' (score 2 if exact word)
        # 'dapper' contains 'app' but is not 'app' (score 1)
        # 'react' is web-development (score 2)
        # 'web' is web-development (score 2)
        # 'Dapper React' has 'app' (substring in dapper, +1) and 'react' (exact word, +2)
        # web-development: 2, mobile: 1
        self.assertEqual(
            auto_categorize_skills.categorize_skill("Dapper React", "Using a library"),
            "web-development"
        )

    def test_categorize_skill_priority(self):
        # If there's a tie, it returns the first one found by max() which depends on dict order (stable in 3.7+)
        # We just want to ensure it returns ONE of the valid ones.
        result = auto_categorize_skills.categorize_skill("docker react", "devops and web")
        self.assertIn(result, ["web-development", "devops"])

if __name__ == "__main__":
    unittest.main()
