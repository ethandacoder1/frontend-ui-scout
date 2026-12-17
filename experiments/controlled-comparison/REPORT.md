# Controlled comparison pilot: report

**Scope label: single task, same author, not blinded, illustrative
pilot. This is not proof of general effectiveness.** No live agent A/B
run was available, so this experiment compares two artifacts built by
the same author under two procedures. It shows what the UI Scout
checklist catches on one task and provides a scoring harness for a
proper experiment later. It does not measure what any agent would do
with or without the skill.

## Protocol

One fixed task was given to both procedures:

> Build one dashboard statistics section in plain HTML and CSS. No
> dependencies, no external assets, no JavaScript. Four cards with
> supplied data: Active learners 1,248 (up 12% vs last week), Lessons
> completed 8,431 (up 4% vs last week), Average quiz score 82% (down 3
> points vs last week), New signups 96 (no previous-period value
> supplied). Each card has one report link. Change direction must be
> readable without relying on color, keyboard focus must be visible,
> normal text contrast must meet 4.5 to 1, the layout must work on a
> narrow screen, and motion must respect reduced-motion settings. Do
> not invent data that was not supplied.

- **Control** (`control.html`): built with a generic approach, meaning
  a competent first-pass implementation from general habits (gradient
  header, card grid, arrow plus color change indicators) without
  working through the UI Scout procedure or its evaluation rubric.
- **Scout-guided** (`scout-guided.html`): built by following the UI
  Scout procedure offline. Requirements inspected first, candidate
  resource categories routed from the catalog, hard gates applied
  (license, dependency, accessibility), rubric evaluation documented.
  The full record is in `PROCESS.md`. No live sites were visited, so
  catalog entries are treated as discovery leads, not verified facts,
  and no external code was copied.
- **Scoring**: `score.py` (standard library only) runs 19 static
  checks on each artifact and verifies the source URLs documented in
  `PROCESS.md` against the local catalog files. Design quality is
  scored separately with a manual rubric, because static checks cannot
  judge it. Reproduce with:

```bash
python3 experiments/controlled-comparison/score.py
python3 -m unittest discover -s tests -v
```

## Automated results

| Category | Control | Scout-guided |
|---|---:|---:|
| Structure (document basics, matched tags, heading order, main landmark, card headings) | 5/5 | 5/5 |
| Accessibility (alt and decorative SVG, distinct link names, visible focus, reduced motion) | 0/4 | 4/4 |
| Contrast, five declared text token pairs at 4.5 to 1 or better | 2/5 | 5/5 |
| Task requirements (exact cards and values, direction in words, no invented figure, responsive signals) | 2/4 | 4/4 |
| Unauthorized dependencies (external references, scripts, imports) | 1/1 (none) | 1/1 (none) |
| **Automated total** | **10/19** | **19/19** |
| Source accuracy (documented URLs found in catalog files) | No source record | 5/5 |

Computed contrast ratios on the card background:

| Text token | Control | Scout-guided |
|---|---:|---:|
| Body text | 14.68 to 1 | 16.43 to 1 |
| Muted label text | 3.06 to 1 (fail) | 7.71 to 1 |
| Positive change | 2.28 to 1 (fail) | 7.13 to 1 |
| Negative change | 3.76 to 1 (fail) | 6.47 to 1 |
| Link | 5.17 to 1 | 6.70 to 1 |

The control is not a strawman on basics: it has a valid document
skeleton, a main landmark, heading per card, the exact supplied
values, a fluid grid, and zero dependencies. Its nine failures are the
kind of misses a checklist exists to catch:

- Decorative sparklines exposed to assistive technology with no label
  or hiding.
- Four identical "View report" link names with no card context.
- Focus outline removed (`outline: none`) with no replacement.
- Hover motion with no reduced-motion handling.
- Muted, positive, and negative text below 4.5 to 1 contrast.
- Change direction carried by arrow glyph and color only, with no
  words.
- An invented "0% vs last week" figure for the card that had no
  previous-period data.

The scout-guided artifact passes 19/19 because it was built with the
checklist in hand. A perfect score under those conditions is expected
and is circular as effectiveness evidence. The honest reading is
narrower: the procedure's gates and rubric name these failure modes in
advance, and the scoring harness can detect them mechanically.

## Design quality rubric (manual, same author)

Scored 0 to 5 per dimension from reading the markup and CSS. The
artifacts were not rendered in a browser for this pilot, so layout
judgments are from the CSS, not from screenshots. Anchors: 5 means
exemplary for a small static section, 3 means competent with visible
rough edges, 1 means present but weak, 0 means absent or harmful.

| Dimension | Control | Scout-guided | Basis |
|---|---:|---:|---|
| Hierarchy and scannability | 3 | 4 | Control leads with a large gradient hero that competes with the data. Scout-guided keeps the heading quiet and repeats one label, value, change, link order. |
| Typography and numeric clarity | 2 | 4 | Control uses default Arial with uppercase muted labels. Scout-guided uses a system stack, sentence-case labels, and tabular numerals so values align. |
| Spacing, alignment, responsive polish | 3 | 4 | Both use a fluid auto-fit grid. Scout-guided adds a minmax floor that cannot overflow a narrow screen and consistent card borders instead of heavy shadows. |
| States and interaction polish | 1 | 4 | Control has hover lift but no focus style and no missing-data state. Scout-guided has hover, visible focus, reduced-motion handling, and an explicit no-data state. Neither artifact has loading or error states, which this static task does not need. |
| **Manual total** | **9/20** | **16/20** | Same-author, unblinded, subjective. |

## What differed, and why

The differences trace to procedure steps, not to talent or effort
claims:

1. Inspecting requirements first surfaced the missing previous-period
   value as a data-integrity constraint, so the scout-guided card
   states the gap instead of inventing 0%.
2. Hard gates rejected framework component code (dependency constraint),
   glass surfaces (contrast risk), and copied code (unverified
   license) before any styling decision. See `PROCESS.md`.
3. The rubric's accessibility dimension turned into concrete checks:
   contrast tokens, focus style, link names, direction in words,
   reduced motion.
4. Documenting sources made the reasoning auditable. The control has
   no record of where its pattern came from; the scout-guided record
   names five catalog entries, and `score.py` verifies all five URLs
   exist in the catalog files. That verifies the citations point at
   real catalog rows. It does not verify the live sites, their current
   content, or their licenses.

What did not differ: both artifacts are dependency-free, responsive in
structure, and exact on supplied values. On this task the generic
approach was already fine on those points.

## Limitations

- **One task.** A stat-card section is close to the skill's home turf.
  Forms, landing pages, and motion-heavy tasks could behave
  differently.
- **Same author, not blinded.** The control is a simulation of a
  generic approach by an author who knew the checklist. A real agent
  without the skill might do better or worse than this control, and
  the manual rubric scores are the author's judgment of the author's
  own work.
- **No live agent, no live browsing.** Nothing here measures agent
  behavior, catalog link freshness, or real license terms.
- **Static checks only.** No browser rendering, no screen reader, no
  keyboard walkthrough, no viewport screenshots. Contrast is computed
  from declared tokens, which assumes the tokens are used as intended.
- **Checklist circularity.** The scout-guided artifact was built to
  pass checks derived from the same rubric, so the 19/19 versus 10/19
  gap illustrates checklist coverage. It is not an effect size.

## Protocol for a proper experiment later

A result worth claiming needs, at minimum:

1. **Multiple tasks** across categories the catalog routes to, for
   example dashboard cards, a signup form, a pricing section, a hero,
   and a settings page, each with fixed supplied data and constraints
   written before any run.
2. **Fresh agent sessions** per run, same model, tools, time and token
   budget, and identical task prompts. The only intended difference is
   whether the UI Scout skill is available. Randomize run order.
3. **Pre-registered scoring**: the automated checks in `score.py`
   extended per task, plus the manual rubric with anchors, fixed
   before seeing outputs. Publish the rubric and raw artifacts for
   every run, including failures.
4. **Blinded rating**: human raters score anonymized artifacts without
   knowing the condition. Report inter-rater agreement and per-task
   scores, not only averages.
5. **Cost reporting**: time, tokens, and number of external sources
   inspected per run, so quality gains can be weighed against effort.
6. **Honest statistics**: enough tasks to report a range or interval,
   and a plain statement of where the skill did not help.

Until that exists, the claim this repository can support is the modest
one: the procedure names concrete failure modes in advance, and this
pilot shows a harness that can detect them.
