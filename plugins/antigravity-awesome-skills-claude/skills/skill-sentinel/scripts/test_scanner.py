import unittest
from scanner import _parse_yaml_frontmatter

class TestScannerFrontmatter(unittest.TestCase):
    def test_simple_frontmatter(self):
        content = "---\nname: my-skill\nversion: 1.0\n---\nBody content"
        expected = {"name": "my-skill", "version": "1.0"}
        self.assertEqual(_parse_yaml_frontmatter(content), expected)

    def test_no_frontmatter(self):
        content = "No frontmatter here"
        self.assertEqual(_parse_yaml_frontmatter(content), {})

    def test_unclosed_frontmatter(self):
        content = "---\nname: my-skill\nversion: 1.0\nBody content"
        self.assertEqual(_parse_yaml_frontmatter(content), {})

    def test_comments_and_empty_lines(self):
        content = "---\n# Comment\nname: my-skill\n\nversion: 1.0\n---\n"
        expected = {"name": "my-skill", "version": "1.0"}
        self.assertEqual(_parse_yaml_frontmatter(content), expected)

    def test_quoted_values(self):
        content = "---\nname: 'single-quoted'\ndescription: \"double-quoted\"\n---\n"
        expected = {"name": "single-quoted", "description": "double-quoted"}
        self.assertEqual(_parse_yaml_frontmatter(content), expected)

    def test_extra_spaces(self):
        content = "---\nname:    extra-spaces   \n---\n"
        expected = {"name": "extra-spaces"}
        self.assertEqual(_parse_yaml_frontmatter(content), expected)

    def test_empty_frontmatter(self):
        content = "---\n---\nBody content"
        self.assertEqual(_parse_yaml_frontmatter(content), {})

    def test_multiline_description(self):
        """Test that multiline descriptions using >- or > are correctly parsed."""
        content = """---
name: multiline-skill
description: >-
  This is a
  multiline description.
---
"""
        expected = {"name": "multiline-skill", "description": "This is a multiline description."}
        self.assertEqual(_parse_yaml_frontmatter(content), expected)

if __name__ == "__main__":
    unittest.main()
