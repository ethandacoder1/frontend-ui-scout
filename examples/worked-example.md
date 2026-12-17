# Worked example: dashboard statistics cards

This is an illustrative end-to-end run showing the shape of a UI Scout
session. Candidates A, B, and C below are placeholders, not claims
about a specific live inspection. In a real run the agent records exact
URLs, licenses, and demo evidence for every candidate it recommends.

## Input

Project context the agent inspects first:

- Existing app: React + Tailwind dashboard for a study product.
- Current UI: four plain statistic cards (plain borders, default type,
  weak empty state). The card props already include the current value
  and the previous-period value from the existing analytics endpoint,
  but the UI does not show the change between them.
- Constraint: keep existing data fetching and card props, and only
  display data the endpoint already returns. No new heavy animation
  library.

Prompt:

```text
Use frontend-ui-scout to redesign our dashboard's statistics cards.
Explore suitable live components, choose the strongest option for our
stack, implement it, and verify desktop and mobile behavior.
```

## What the skill does

1. **Understand.** Reads the dashboard route, card component, design
   tokens, and breakpoints before browsing anywhere.
2. **Route.** A dashboard task routes to the application UI directory
   first (`references/02-application-ui.md`), with component marketplaces
   as a secondary source for motion details.
3. **Scout.** Inspects specific statistic-card and KPI components, not
   homepages: live demo, source access, dependencies, license, mobile
   behavior, and accessibility notes for each candidate.
4. **Compare.** Scores candidates with `references/evaluation-rubric.md`:
   design quality, usability, accessibility, package fit, license,
   performance, and source reliability.
5. **Implement.** Adapts the strongest pattern to the existing tokens and
   props instead of pasting a foreign design system into the app.
6. **Verify.** Runs the project checks, inspects desktop and mobile
   layouts, and reports exact source URLs and unresolved risks.

## Output shape

```text
Recommendation: adapt candidate B's stat-card pattern.
Why: matches our Tailwind tokens, no new dependency, and the change
indicator is text (for example, "up 12% vs last week") computed from
the current and previous-period values the endpoint already returns,
so it stays readable by assistive technology.
Rejected: candidate A (its license does not cover this use without a
paid plan, checked against its terms page), candidate C (needs a
large animation library for one card row).
Changed: src/components/StatCard.tsx, src/pages/Dashboard.tsx
Verified: typecheck, unit tests, 375px and 1440px layouts, empty and
zero previous-period states.
Risks: none known. No placeholder or sample data is displayed; cards
with no previous-period value omit the change indicator.
```

## Research-only variant

```text
Use frontend-ui-scout in research-only mode. Find 4 compelling
hero-section references suitable for this project. Show exact links and
explain tradeoffs. Do not edit any code.
```

Research mode is intended to return the comparison and stop: the
skill instructs the agent not to edit code, purchase assets, or deploy
anything in this mode. As with any instruction file, the agent and its
tool permissions still decide what actually happens, so keep write
access off if you need a hard guarantee.
