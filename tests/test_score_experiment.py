"""Unit tests for experiments/controlled-comparison/score.py.

Covers the contrast math against known WCAG values, the checklist
scoring on small fixtures, the committed pilot artifacts, and source
verification against the local catalog files.
"""
import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPERIMENT = ROOT / "experiments" / "controlled-comparison"

_spec = importlib.util.spec_from_file_location(
    "score_experiment", EXPERIMENT / "score.py"
)
score = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(score)

MINIMAL_PASSING = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Fixture</title>
<style>
  :root {
    --card: #ffffff; --text: #000000; --muted: #44546a;
    --up: #166534; --down: #b91c1c; --link: #1d4ed8;
  }
  .grid { display: grid;
          grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
  a:focus-visible { outline: 3px solid #1d4ed8; }
</style>
</head>
<body>
<main>
  <h1>Learning dashboard</h1>
  <div class="stat-card"><h2>Active learners</h2><p>1,248</p>
    <p>Up 12% vs last week</p>
    <a href="#a" aria-label="View report for active learners">View report</a></div>
  <div class="stat-card"><h2>Lessons completed</h2><p>8,431</p>
    <p>Up 4% vs last week</p>
    <a href="#b" aria-label="View report for lessons completed">View report</a></div>
  <div class="stat-card"><h2>Average quiz score</h2><p>82%</p>
    <p>Down 3 points vs last week</p>
    <a href="#c" aria-label="View report for average quiz score">View report</a></div>
  <div class="stat-card"><h2>New signups</h2><p>96</p>
    <p>No previous period data</p>
    <a href="#d" aria-label="View report for new signups">View report</a></div>
</main>
</body>
</html>
"""


def failed_names(html_text):
    return {check.name for check in score.evaluate(html_text) if not check.passed}


class ContrastTests(unittest.TestCase):
    def test_black_on_white_is_21_to_1(self):
        self.assertAlmostEqual(
            score.contrast_ratio("#000000", "#ffffff"), 21.0, places=2
        )

    def test_same_color_is_1_to_1(self):
        self.assertAlmostEqual(
            score.contrast_ratio("#44546a", "#44546a"), 1.0, places=6
        )

    def test_known_aa_boundary_grey(self):
        # #767676 on white is the commonly cited lightest grey that
        # still meets 4.5 to 1 for normal text.
        ratio = score.contrast_ratio("#767676", "#ffffff")
        self.assertAlmostEqual(ratio, 4.54, places=2)
        self.assertGreaterEqual(ratio, 4.5)

    def test_ratio_is_symmetric_and_accepts_short_hex(self):
        self.assertAlmostEqual(
            score.contrast_ratio("#fff", "#000"),
            score.contrast_ratio("#000000", "#ffffff"),
            places=6,
        )

    def test_invalid_color_is_rejected(self):
        with self.assertRaises(ValueError):
            score.contrast_ratio("blue", "#ffffff")


class ChecklistTests(unittest.TestCase):
    def test_minimal_passing_fixture_passes_every_check(self):
        checks = score.evaluate(MINIMAL_PASSING)
        self.assertEqual([c.name for c in checks if not c.passed], [])
        self.assertEqual(len(checks), 19)

    def test_low_contrast_token_fails_only_its_pair(self):
        html = MINIMAL_PASSING.replace("--muted: #44546a", "--muted: #8a94a6")
        failures = failed_names(html)
        self.assertEqual(len(failures), 1)
        self.assertIn("--muted", failures.pop())

    def test_external_dependency_is_flagged(self):
        html = MINIMAL_PASSING.replace(
            "</body>",
            '<script src="https://example.com/app.js"></script></body>',
        )
        self.assertIn(
            "No external dependencies or assets", failed_names(html)
        )

    def test_invented_change_figure_is_flagged(self):
        html = MINIMAL_PASSING.replace(
            "No previous period data", "0% vs last week"
        )
        self.assertIn(
            "No invented change figure for the card without previous data",
            failed_names(html),
        )

    def test_duplicate_link_names_are_flagged(self):
        html = MINIMAL_PASSING.replace(
            ' aria-label="View report for lessons completed"', ""
        ).replace(' aria-label="View report for active learners"', "")
        self.assertIn(
            "Link accessible names are present and distinct",
            failed_names(html),
        )


class CommittedArtifactTests(unittest.TestCase):
    def test_scout_guided_artifact_passes_every_check(self):
        _checks, passed, total = score.score_file(
            EXPERIMENT / "scout-guided.html"
        )
        self.assertEqual((passed, total), (19, 19))

    def test_control_artifact_score_is_the_documented_one(self):
        # REPORT.md publishes 10/19 for the control. If the artifact is
        # edited, update the report and this expectation together.
        _checks, passed, total = score.score_file(EXPERIMENT / "control.html")
        self.assertEqual((passed, total), (10, 19))

    def test_documented_sources_exist_in_catalog(self):
        process = (EXPERIMENT / "PROCESS.md").read_text(encoding="utf-8")
        verified, unverified = score.verify_sources(
            process, score.catalog_urls()
        )
        self.assertEqual(unverified, [])
        self.assertEqual(len(verified), 5)

    def test_unknown_source_url_is_reported_unverified(self):
        verified, unverified = score.verify_sources(
            "See [made up](https://example.com/not-in-catalog).",
            score.catalog_urls(),
        )
        self.assertEqual(verified, [])
        self.assertEqual(unverified, ["https://example.com/not-in-catalog"])


if __name__ == "__main__":
    unittest.main()
