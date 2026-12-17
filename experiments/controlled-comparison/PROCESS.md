# Scout-guided process record

This is the documented procedure behind `scout-guided.html`, following
`skills/frontend-ui-scout/SKILL.md`. It is an offline record: no live
sites were visited for this pilot, so every catalog entry below is a
discovery lead taken from the local catalog files, not a verified live
inspection. `score.py` checks that each linked URL below exists in the
catalog files exactly as written.

## 1. Inspect the requirements first

Task: one dashboard statistics section in plain HTML and CSS, no
dependencies, no external assets, no JavaScript. Four cards with fixed
supplied data. One card (new signups) has no previous-period value, so
no change figure may be invented for it. Each card has one report link.
Success means: the supplied numbers are exact, change direction is
readable without relying on color, keyboard focus is visible, text
contrast meets WCAG AA for normal text (4.5 to 1), the grid works on a
narrow screen, and motion respects reduced-motion settings.

There is no existing project to inspect in this pilot, which is itself
a limitation: the skill's first step normally reads the real codebase,
tokens, and breakpoints.

## 2. Route to candidate resource categories

A dashboard task routes to the application UI directory first, with the
CSS directory second for a plain CSS constraint:

- [Tremor](https://www.tremor.so/) from
  `references/02-application-ui.md`: catalogued for analytics and
  metrics, dashboard and KPI patterns. Relevant pattern category.
- [shadcn/ui](https://ui.shadcn.com/) from
  `references/02-application-ui.md`: catalogued as composable source
  components for application patterns.
- [coss ui (formerly Origin UI)](https://coss.com/ui) from
  `references/02-application-ui.md`: catalogued for restrained
  dashboards and forms.
- [tweakcn](https://tweakcn.com/) from
  `references/04-css-and-generators.md`: catalogued for coherent
  colors, radii, and tokens.
- [Glass CSS](https://css.glass/) from
  `references/04-css-and-generators.md`: catalogued as a glass surface
  editor, with the catalog's own note to use it sparingly for
  readability.

Catalog descriptions above are paraphrases of the local catalog rows.
They are not claims about the current live sites, their pricing, or
their licenses, none of which were checked in this offline pilot.

## 3. Hard gates before scoring

Following `references/evaluation-rubric.md`, hard gates come before any
weighted score:

| Candidate category | Gate result | Reason |
|---|---|---|
| React component libraries (Tremor, shadcn/ui, coss ui patterns copied as code) | Rejected for code reuse in this task | The task allows plain HTML and CSS only, with no dependencies. Importing a framework component would break the stated constraint. The KPI card pattern category stays usable as layout inspiration only. |
| Glass surface treatment (Glass CSS category) | Rejected | Translucent surfaces put text contrast at risk, and the catalog itself flags readability. This task has a hard contrast requirement. |
| Copying any external code or assets | Rejected | License and reuse rights were not verified live in this offline pilot, and unknown rights are not permission. All markup and CSS in `scout-guided.html` is original to this experiment. |
| Animated or motion-led card treatments | Rejected | No motion requirement in the task, and any animation would need reduced-motion handling. A subtle border-color transition with a reduced-motion override is the ceiling here. |
| Token-first plain CSS (tweakcn category, applied by hand) | Accepted as approach | Named color tokens make contrast pairs auditable, which is what `score.py` checks. No tool output was copied. |

## 4. Rubric evaluation of the accepted approach

Weights from `references/evaluation-rubric.md`, scored 0 to 5 as a
subjective self-assessment by the same author who built the artifact.
These scores guided the build; they are not independent evidence.

| Dimension | Weight | Score | Evidence in the artifact |
|---|---:|---:|---|
| UX and visual fit | 25% | 4 | Label, value, change, and link in a fixed order on every card. Restrained dashboard styling, no decorative gradient. |
| Technical fit | 20% | 5 | Plain HTML and CSS, zero dependencies, zero external assets, zero JavaScript. |
| Accessibility and usability | 20% | 4 | Landmarks, heading per card, text change direction, distinct link names, visible focus, reduced-motion override, contrast pairs checked by script. Not tested with a screen reader or a rendered browser. |
| Performance and responsive behavior | 15% | 4 | One small file, auto-fit grid with a minmax floor that cannot overflow a narrow screen. Not rendered at real viewports in this pilot. |
| Source quality and maintenance | 10% | 4 | Original, inspectable code with named tokens. No external source to maintain. |
| Licensing and reusability | 10% | 5 | Nothing copied, so no third-party rights are involved. |

Weighted total: 4.30 out of 5. Treat this as a build checklist record,
not a measured quality claim.

## 5. What was adapted, not copied

The accepted pattern is the generic KPI stat-card shape (label, large
value, period change, detail link) that the application UI catalog
category points at. Layout, colors, typography, and code were written
for this task. Change direction is stated in words ("Up 12% vs last
week"), the card without previous-period data says so instead of
showing an invented figure, and decorative sparklines are hidden from
assistive technology because the numbers already carry the meaning.
