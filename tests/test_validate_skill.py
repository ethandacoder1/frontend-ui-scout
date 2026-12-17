"""Unit tests for scripts/validate_skill.py and catalog integrity.

Positive tests run the validator against this repository exactly the way
CI does. Negative tests build small throwaway skill packages in a
temporary directory and assert that validate_skill() rejects duplicate
YAML keys, invalid YAML, missing fields, a wrong skill name, unresolved
references, and malformed or duplicate catalog URLs.

The frontmatter tests need PyYAML (requirements-dev.txt). Without it
they skip with a clear reason instead of failing obscurely; CI installs
the development dependencies, so they always run there.
"""
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REFERENCES = ROOT / "skills" / "frontend-ui-scout" / "references"

_spec = importlib.util.spec_from_file_location(
    "validate_skill", ROOT / "scripts" / "validate_skill.py"
)
validator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validator)

DIRECTORIES = validator.DIRECTORIES
HAS_YAML = validator.yaml is not None

VALID_FRONTMATTER = (
    "name: frontend-ui-scout\n"
    "description: Research and evaluate frontend UI components.\n"
    "license: MIT\n"
)


def build_fixture(root, frontmatter=VALID_FRONTMATTER, body=None, urls=None):
    """Create a minimal skill package under root; return expected_counts.

    urls maps a directory filename to its list of catalog URLs. By
    default every directory gets one unique, valid URL.
    """
    skill = Path(root) / "skills" / "frontend-ui-scout"
    references = skill / "references"
    references.mkdir(parents=True)
    if body is None:
        body = "# Fixture skill\n\nSee [protocol](references/research-protocol.md).\n"
    (skill / "SKILL.md").write_text(
        f"---\n{frontmatter}---\n\n{body}", encoding="utf-8"
    )
    (references / "research-protocol.md").write_text(
        "# Protocol\n", encoding="utf-8"
    )
    if urls is None:
        urls = {
            filename: [f"https://example.com/{index}"]
            for index, filename in enumerate(DIRECTORIES)
        }
    expected_counts = []
    for filename in DIRECTORIES:
        entries = urls.get(filename, [])
        expected_counts.append(len(entries))
        rows = "".join(
            f"| [Resource {i}]({url}) | use | inspect |\n"
            for i, url in enumerate(entries)
        )
        (references / filename).write_text(
            f"# Directory\n\n| Resource | Use when | What to inspect |\n"
            f"|---|---|---|\n{rows}",
            encoding="utf-8",
        )
    return tuple(expected_counts)


class ValidatorScriptTests(unittest.TestCase):
    @unittest.skipUnless(HAS_YAML, "PyYAML not installed (requirements-dev.txt)")
    def test_validator_passes_on_this_repository(self):
        result = subprocess.run(
            [sys.executable, "scripts/validate_skill.py"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS", result.stdout)
        self.assertIn("unique resource URLs", result.stdout)

    @unittest.skipUnless(HAS_YAML, "PyYAML not installed (requirements-dev.txt)")
    def test_validate_skill_accepts_this_repository(self):
        self.assertEqual(validator.validate_skill(ROOT), [])


class CatalogIntegrityTests(unittest.TestCase):
    def test_catalog_urls_are_unique_https_and_well_formed(self):
        urls = []
        for filename in DIRECTORIES:
            content = (REFERENCES / filename).read_text(encoding="utf-8")
            urls.extend(validator.extract_catalog_urls(content))
        self.assertEqual(len(urls), sum(validator.EXPECTED_COUNTS))
        normalized = [validator.normalize_url(url) for url in urls]
        self.assertEqual(len(normalized), len(set(normalized)))
        for url in urls:
            self.assertIsNone(validator.validate_url(url), url)

    def test_skill_frontmatter_name_matches_directory(self):
        text = (
            ROOT / "skills" / "frontend-ui-scout" / "SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("name: frontend-ui-scout", text)

    def test_readme_install_command_uses_real_repo(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("npx skills add ethandacoder1/frontend-ui-scout", readme)
        self.assertNotIn("YOUR_USERNAME", readme)



class UrlValidationTests(unittest.TestCase):
    def test_accepts_clean_https_urls(self):
        for url in (
            "https://example.com/",
            "https://ui.example.co.uk/path?q=1",
            "https://example.com:8443/path",
        ):
            with self.subTest(url=url):
                self.assertIsNone(validator.validate_url(url))

    def test_rejects_malformed_urls(self):
        cases = {
            "http://example.com/": "https",
            "ftp://example.com/": "https",
            "https://user:secret@example.com/": "credentials",
            "https://user@example.com/": "credentials",
            "https://example.com:99999/": "port",
            "https://example.com:notaport/": "port",
            "https:///path-only": "hostname",
            "https://exa mple.com/": "whitespace",
            "https://example/": "hostname",
            "https://-bad-.example.com/": "hostname",
            "not-a-url": "https",
            "": "Invalid URL",
        }
        for url, fragment in cases.items():
            with self.subTest(url=url):
                error = validator.validate_url(url)
                self.assertIsNotNone(error)
                self.assertIn(fragment, error)

    def test_normalization_collides_safe_variants(self):
        variants = ["https://example.com", "https://EXAMPLE.com:443/",
                    "HTTPS://example.com/"]
        self.assertEqual({validator.normalize_url(url) for url in variants},
                         {"https://example.com/"})

    def test_normalization_preserves_potentially_distinct_urls(self):
        for left, right in (
            ("https://example.com/a", "https://example.com/a/"),
            ("https://example.com/a?sort=1&sort=2", "https://example.com/a?sort=2&sort=1"),
            ("https://example.com/a#one", "https://example.com/a#two"),
            ("https://example.com/a", "https://example.com/%61"),
            ("https://example.com/", "https://example.com/?"),
            ("https://example.com/", "https://example.com/#"),
        ):
            with self.subTest(left=left, right=right):
                self.assertNotEqual(validator.normalize_url(left), validator.normalize_url(right))


@unittest.skipUnless(HAS_YAML, "PyYAML not installed (requirements-dev.txt)")
class NegativeFixtureTests(unittest.TestCase):
    def validate(self, **kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            expected_counts = build_fixture(tmp, **kwargs)
            return validator.validate_skill(tmp, expected_counts)

    def assert_error_contains(self, errors, fragment):
        self.assertTrue(
            any(fragment in error for error in errors),
            f"expected an error containing {fragment!r}, got {errors}",
        )

    def test_valid_fixture_passes(self):
        self.assertEqual(self.validate(), [])

    def test_duplicate_yaml_keys_are_rejected(self):
        frontmatter = (
            "name: frontend-ui-scout\n"
            "name: frontend-ui-scout\n"
            "description: Research frontend UI components.\n"
        )
        errors = self.validate(frontmatter=frontmatter)
        self.assert_error_contains(errors, "duplicate key")

    def test_duplicate_nested_yaml_keys_are_rejected(self):
        frontmatter = VALID_FRONTMATTER + (
            "metadata:\n  author: one\n  author: two\n"
        )
        errors = self.validate(frontmatter=frontmatter)
        self.assert_error_contains(errors, "duplicate key")

    def test_invalid_yaml_is_rejected(self):
        frontmatter = "name: [unclosed\ndescription: broken\n"
        errors = self.validate(frontmatter=frontmatter)
        self.assert_error_contains(errors, "Invalid YAML")

    def test_missing_frontmatter_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            expected_counts = build_fixture(tmp)
            skill_md = (
                Path(tmp) / "skills" / "frontend-ui-scout" / "SKILL.md"
            )
            skill_md.write_text("# No frontmatter\n", encoding="utf-8")
            errors = validator.validate_skill(tmp, expected_counts)
        self.assert_error_contains(errors, "YAML frontmatter")

    def test_missing_required_fields_are_rejected(self):
        cases = {
            "description: Only a description.\n": "missing required field: name",
            "name: frontend-ui-scout\n": "missing required field: description",
            "name: frontend-ui-scout\ndescription: ''\n": "non-empty",
            "name: frontend-ui-scout\ndescription: 42\n": "non-empty string",
        }
        for frontmatter, fragment in cases.items():
            with self.subTest(frontmatter=frontmatter):
                errors = self.validate(frontmatter=frontmatter)
                self.assert_error_contains(errors, fragment)

    def test_wrong_skill_name_is_rejected(self):
        frontmatter = (
            "name: some-other-skill\n"
            "description: Research frontend UI components.\n"
        )
        errors = self.validate(frontmatter=frontmatter)
        self.assert_error_contains(errors, "must match skill directory")

    def test_unresolved_reference_is_rejected(self):
        body = "# Fixture\n\nSee [missing](references/does-not-exist.md).\n"
        errors = self.validate(body=body)
        self.assert_error_contains(errors, "Unresolved reference")

    def test_missing_directory_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            expected_counts = build_fixture(tmp)
            (
                Path(tmp) / "skills" / "frontend-ui-scout" / "references"
                / DIRECTORIES[0]
            ).unlink()
            errors = validator.validate_skill(tmp, expected_counts)
        self.assert_error_contains(errors, "Missing directory file")

    def test_malformed_catalog_urls_are_rejected(self):
        bad_urls = [
            "http://example.com/insecure",
            "ftp://example.com/file",
            "https://user:secret@example.com/",
            "https://example.com:99999/",
            "https://example.com:notaport/",
        ]
        for bad_url in bad_urls:
            with self.subTest(url=bad_url):
                urls = {
                    filename: [f"https://example.com/{index}"]
                    for index, filename in enumerate(DIRECTORIES)
                }
                urls[DIRECTORIES[0]] = [bad_url]
                errors = self.validate(urls=urls)
                self.assertTrue(errors, f"{bad_url} was accepted")

    def test_duplicate_catalog_urls_are_rejected(self):
        urls = {
            filename: [f"https://example.com/{index}"]
            for index, filename in enumerate(DIRECTORIES)
        }
        urls[DIRECTORIES[1]] = [urls[DIRECTORIES[0]][0]]
        errors = self.validate(urls=urls)
        self.assert_error_contains(errors, "Duplicate catalog URL")

    def test_crlf_catalog_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            expected_counts = build_fixture(tmp)
            path = Path(tmp) / "skills" / "frontend-ui-scout" / "references" / DIRECTORIES[0]
            path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
            self.assert_error_contains(validator.validate_skill(tmp, expected_counts), "Windows newlines")

    def test_normalized_duplicate_catalog_urls_are_rejected(self):
        urls = {
            filename: [f"https://example.com/{index}"]
            for index, filename in enumerate(DIRECTORIES)
        }
        urls[DIRECTORIES[0]] = ["https://example.com/shared"]
        urls[DIRECTORIES[1]] = ["https://EXAMPLE.com:443/shared"]
        errors = self.validate(urls=urls)
        self.assert_error_contains(errors, "Duplicate catalog URL")


if __name__ == "__main__":
    unittest.main()
