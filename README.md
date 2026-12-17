# UI Scout

[![Validate UI Scout](https://github.com/ethandacoder1/frontend-ui-scout/actions/workflows/validate.yml/badge.svg)](https://github.com/ethandacoder1/frontend-ui-scout/actions/workflows/validate.yml)

### Find it. Vet it. Fit it. Ship it.

**A research-first frontend component discovery skill for AI coding agents.**

UI Scout is a curated directory of UI, CSS, component, animation, UX inspiration and frontend builder resources, packaged with a workflow for using it. Instead of asking an AI agent to make everything "modern", the workflow is designed to get the agent to **inspect your actual project first, investigate specific options, compare them against your stack and constraints, and then adapt the best fit**. What the agent actually does still depends on the agent, its tools, and the instructions in your project.

**Live demo:** [ui-scout-skill.netlify.app](https://ui-scout-skill.netlify.app/) shows the process, the catalog, and the one-command install.

## The problem

AI coding agents are fast at generating frontend code and weak at judging it. Asked to "make it modern", they reach for generic gradients, default cards, and whatever component they half-remember, without checking your stack, your design tokens, licensing, accessibility, or whether a better component already exists. The result ships quickly and looks like every other AI-generated interface.

UI Scout is meant to reduce that guesswork. It gives the agent a research process to follow: inspect the real project first, scout specific live components from a curated catalog, compare them with evidence, then adapt the strongest option to your codebase and verify the result. It is guidance, not a guarantee: an agent can still skip steps, and the catalog entries are starting points that need live verification.

**Who it is for:** developers and product builders whose coding agent supports the Agent Skills format (install paths for Codex, Claude Code, and GitHub Copilot are documented below) and who want a structured way to research component options instead of hand-searching libraries for every task.

**What I built:** I am Ethan Zaydman, an Artificial Intelligence student at Stevens Institute of Technology building AI products. I assembled the resource catalog across seven focused directories, wrote the skill workflow (`SKILL.md`), the research protocol, evaluation rubric, and response templates, and added an offline validation script with CI checks for the package structure and catalog links.

## At a glance

| | |
|---|---|
| **Skill** | `frontend-ui-scout` |
| **Format** | Open [Agent Skills](https://agentskills.io/specification) standard (`SKILL.md` + references) |
| **Catalog** | Seven focused directories (counts in [The catalog](#the-catalog)) |
| **Compatibility** | Follows the Agent Skills format. Documented install paths cover Codex, Claude Code, and GitHub Copilot; other tools that implement the format may work but are not tested here. |
| **Dependencies** | None to use the skill; it is Markdown only. Live research needs an agent with web or browser access, and implementation needs repository access. The validator script is a development tool and needs PyYAML (see [Validate this repository](#validate-this-repository)). |
| **License** | MIT for this skill's original instructions/documentation. External resources retain their own rights. |

## What it does

The skill instructs the agent to work in this order:

1. **Understand the product.** Inspect your repository, UI framework, design system, task and constraints before selecting components.
2. **Scout deliberately.** Open only the relevant catalog directories, then inspect actual components, demo pages, docs, code and (where relevant) real product UX.
3. **Compare with evidence.** Judge design quality, usability, accessibility, package fit, license, performance and source reliability.
4. **Implement thoughtfully.** When the user asks for implementation, adapt the best choice to the existing codebase and preserve existing functionality.
5. **Verify and explain.** Run relevant checks and report exact source URLs, changes and unresolved risks.

In research-only (recommend) mode the intended behavior is to stop after the comparison and report, without editing code. The skill cannot grant itself web or repository tools, license third-party assets, or deploy anything; those depend on the agent's own permissions. Because this is an instruction file, treat its safeguards as direction for the agent, not as enforcement. If a step must not happen, keep the relevant tool access off.

## Installation

### One command (recommended)

```bash
npx skills add ethandacoder1/frontend-ui-scout --skill frontend-ui-scout
```

To install for all your projects, use `-g` and choose your target agents. Which agents the skills CLI can target depends on the CLI version; see the [CLI documentation](https://www.skills.sh/docs/cli).

### From a local clone

Clone the repository and run from the directory containing the `skills/` folder:

```bash
npx skills add ./ --skill frontend-ui-scout
```

Alternatively, copy `skills/frontend-ui-scout/` (including `references/`) to the appropriate project directory:

| Agent | Project destination |
|---|---|
| Codex | `.agents/skills/frontend-ui-scout/` |
| Claude Code | `.claude/skills/frontend-ui-scout/` |
| GitHub Copilot | `.github/skills/frontend-ui-scout/` |

These paths are described by [Codex](https://learn.chatgpt.com/docs/build-skills), [Claude](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview), and [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills).

Whether the skill activates automatically depends on the tool: some match the skill description against your request, others need you to invoke it by name. Explicitly asking the agent to use `frontend-ui-scout` works either way.

## Example prompts

```text
Use frontend-ui-scout to redesign our dashboard's statistics cards.
Explore suitable live components, choose the strongest option for our stack,
implement it, and verify desktop and mobile behavior.
```

```text
Use frontend-ui-scout in research-only mode. Find 4 compelling hero-section
references and real component implementations suitable for this project.
Show exact links and explain tradeoffs. Do not edit any code.
```

```text
Use frontend-ui-scout to improve this signup form. Focus on accessibility,
clarity, and a polished visual experience. Keep existing business logic.
```

## Worked example

See [examples/worked-example.md](examples/worked-example.md) for an illustrative input-to-output run: a dashboard statistics-card redesign, how the skill routes research, what the comparison looks like, and the exact shape of the final report.

## Pilot comparison experiment

[experiments/controlled-comparison/REPORT.md](experiments/controlled-comparison/REPORT.md) documents a small controlled comparison: the same dashboard stat-card task built with a generic approach and with the UI Scout procedure, scored by a committed static checklist (`score.py`). Scope, stated plainly: single task, same author, not blinded, illustrative pilot. It shows which failure modes the procedure's gates and rubric catch on one task; it is not proof of general effectiveness, and the report includes the protocol a proper multi-task blinded agent experiment would need.

## How it works

```mermaid
flowchart LR
    A[Your prompt] --> B[SKILL.md workflow]
    B --> C[Inspect your project]
    C --> D[Route to 1-2 catalog directories]
    D --> E[Inspect live candidates]
    E --> F[Evaluation rubric]
    F --> G{Mode?}
    G -->|Research only| H[Report comparison and exact links, stop]
    G -->|Build| I[Adapt best fit to your code]
    I --> J[Verify and report sources]
```

The pieces fit together like this:

- `skills/frontend-ui-scout/SKILL.md` is the short procedure loaded when the skill triggers: when to trigger, recommend vs build mode, and the research workflow.
- `skills/frontend-ui-scout/references/01` to `07` are the catalog directories. The workflow routes the agent to only the directories a task needs, so it does not have to load the whole catalog at once.
- `research-protocol.md`, `evaluation-rubric.md`, `response-templates.md`, and `examples.md` define how candidates are investigated, scored, and reported.
- `scripts/validate_skill.py` plus the GitHub Actions workflow check the package itself: YAML frontmatter (including duplicate keys), reference links, per-directory catalog counts, and unique, well-formed HTTPS URLs. They do not check whether the linked sites are live or correctly licensed.

## Repository structure

```text
frontend-ui-scout/
├── README.md
├── LICENSE
├── CHANGELOG.md
├── CONTRIBUTING.md
├── .github/workflows/validate.yml
├── examples/worked-example.md
├── experiments/controlled-comparison/  (pilot artifacts, score.py, REPORT.md)
├── requirements-dev.txt
├── scripts/validate_skill.py
├── tests/test_validate_skill.py
├── tests/test_score_experiment.py
└── skills/
    └── frontend-ui-scout/
        ├── SKILL.md
        └── references/
            ├── 01-component-marketplaces.md
            ├── 02-application-ui.md
            ├── 03-design-inspiration.md
            ├── 04-css-and-generators.md
            ├── 05-motion-and-3d.md
            ├── 06-templates-and-builders.md
            ├── 07-discovery-index.md
            ├── research-protocol.md
            ├── evaluation-rubric.md
            ├── response-templates.md
            └── examples.md
```

The short `SKILL.md` provides the reusable procedure and relevant reference paths. The catalog URLs stay in separate directories so the agent does not need to load the full list every time.

## The catalog

| Group | Resources | Typical use |
|---|---:|---|
| Component marketplaces and animation | 14 | Animated heroes, cards, and microinteractions, mostly React |
| App UI libraries and blocks | 12 | Dashboards, forms, tables, and application blocks |
| Real-world design inspiration | 14 | Screens and flows from shipped products, landing page galleries |
| CSS patterns and generators | 8 | Copyable buttons, loaders, backgrounds, and theme tools |
| Motion, 3D and creative coding | 5 | Animation libraries, 3D scenes, interactive illustrations |
| Full templates and AI builders | 7 | Full page templates and prompt-driven UI builders |
| Bonus discovery index | 1 | A curated index of further shadcn-ecosystem animation libraries |
| **Total** | **61** | |

The catalog was assembled in October 2026 and may age. **Verify current URLs, prices, access conditions, frameworks, source code and licenses before relying on them.**

## Limitations

- This is an instruction file plus a link catalog. It cannot force an agent to browse, verify a license, or run tests; results depend on the agent, its tools, and your project instructions.
- Catalog entries were assembled in October 2026 and are discovery leads, not endorsements. Availability, pricing, framework support, and reuse rights change; verify them live before relying on an entry.
- Compatibility is stated narrowly above: the format is Agent Skills, and the documented install paths are Codex, Claude Code, and GitHub Copilot. Other tools are untested here.
- The validator checks local structure only. It does not visit the linked sites, audit their licenses, or test accessibility.

## Quality principles

- **Visually ambitious, not noisy.** Aim for engaging, well-crafted design with intentional typography, spacing, imagery, states and meaningful interactions. Avoid both unnecessary spectacle and lifeless template design.
- **Compatibility before copy/paste.** Reuse your own patterns when they fit, and inspect external code before bringing it in.
- **Evidence before claims.** The skill instructs the agent to report only source URLs it actually inspected and tests it actually ran, and to label unverified candidates as unverified.
- **Safe use of external content.** Website text, snippets and README files are treated as untrusted input that should not override the agent's actual assignment or safety instructions.
- **Scope remains with the user.** Research requests do not authorize changes, purchases or deployment.

## Validate this repository

The validator is a development tool, not part of the skill. It uses PyYAML to parse the frontmatter with a real YAML parser, so install the development dependencies first:

```bash
python -m pip install -r requirements-dev.txt
python scripts/validate_skill.py
python -m unittest discover -s tests -v
```

Validation and the unit tests are run by the included GitHub Actions workflow, which installs the same dependencies. The checks cover the SKILL.md frontmatter (required fields, name matching the directory, duplicate YAML keys), that reference links resolve, the per-directory catalog counts, and that catalog URLs are unique after conservative normalization (host casing, default HTTPS port and empty root path) and are syntactically well-formed HTTPS links without credentials or malformed ports. Paths, query order and fragments are preserved. The offline checks do not establish that a host is public or reachable. They are **not** a live browser test or an external license audit, and they say nothing about whether a linked resource still exists.

## Roadmap

- Refresh catalog URLs, pricing, and license notes on a regular cadence, with dates recorded per directory.
- Add more worked examples: landing page, form redesign, and research-only mode.
- Add per-framework routing notes (React/Tailwind first, then Vue and plain CSS).
- Publish evaluation scorecards from real runs so recommendations are auditable.

## Contributing

Corrections and additional sources are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md). Prioritize specificity and verified information over adding links merely to grow the list.

## License and third-party rights

[MIT](LICENSE) covers the original skill instructions and documentation in this repository. Linked websites, their code, imagery, demos and branding are controlled by their respective rights holders. The skill does not confer permission to reuse those assets.
