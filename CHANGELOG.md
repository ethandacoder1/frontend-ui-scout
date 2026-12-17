# Changelog

## Unreleased

- Limit duplicate URL normalization to safe host and root-path changes, check CRLF using raw bytes, and clarify that URL validation is offline and syntactic. Remove the cosmetic punctuation test.

- Harden `scripts/validate_skill.py`: parse SKILL.md frontmatter with a real YAML parser (PyYAML, development-only dependency in `requirements-dev.txt`) including duplicate-key detection, and validate catalog URLs with `urlsplit` (HTTPS only, hostname required, credentials and malformed ports rejected, duplicates detected after normalization).
- Add negative regression tests for duplicate YAML keys, invalid YAML, missing fields, wrong skill name, unresolved references, and malformed or duplicate URLs, using temporary fixture packages.
- Clarify the MIT copyright holder as Ethan Zaydman.
- Soften README claims to intended behavior, document the research-only path in the architecture diagram, state compatibility and limitations precisely, and remove the repeated per-directory boilerplate from the catalog references.
- Fix the worked example so it no longer ships mocked analytics data.

## 1.0.0 - 2026-10-30

- First Agent Skills-compliant release of UI Scout.
- Convert the October 2026 Frontend UI Component Research & Selection Playbook into a task-triggered workflow.
- Preserve all 61 resource links in seven focused reference files.
- Add research protocol, evaluation rubric, response templates, examples and security safeguards.
- Add GitHub-ready documentation and offline validation.
