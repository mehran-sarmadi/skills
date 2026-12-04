# question-driven-learning: design

Agreed in a grilling session on 2026-12-04; decisions 19–23 (other material types) added the same day with defaults chosen by Claude, to be revised after real use. This file records *why* the skill is shaped the way it is; the skill itself is `SKILL.md` plus `references/`.

## Problem

Reading a research paper is a large, vague task with a delayed reward, and attention runs out before the paper does. The skill turns a paper into a sequence of small, ordered missions: before reading each chunk, the learner reads that chunk's questions, then reads the text to find the answers, answers in their head without looking, ticks the box, and moves on.

Grounding: prequestioning (questions before reading improve learning of the questioned material), retrieval practice and self-explanation (answer without looking), chunking (small units), visible progress.

## Decisions

| # | Decision | Choice |
|---|---|---|
| 1 | Input | Local PDF path only. Papers, book chapters, lecture notes and slides (see 19–23) |
| 2 | Reading setup | PDF viewer + Markdown checkboxes in VS Code / Obsidian |
| 3 | Session style | Static files generated up front; optional `check` command grades typed answers |
| 4 | Depth | No Quick/Standard/Deep modes. Every question has a priority (⭐ Essential, ◆ Important, ○ Optional); the learner filters at reading time |
| 5 | Unit of work | A chunk: 5–15 min of reading, one question per key idea (plus one per figure, table or equation that carries meaning) + a recap prompt. No upper or lower limit on the count beyond one; see 24. Long sections are split by meaning |
| 6 | Architecture | Planner → parallel per-chunk generators → independent reviewer → one targeted fix round. Single-agent + reviewer is the baseline to beat in evals |
| 7 | Answer key | Every answer has a location (page, section, Fig./Eq./Table) and a tag: `[stated]` or `[inferred]` |
| 8 | Scope | Figures, tables, key equations: yes. Related work: a few questions. Appendix: only on request. References: never |
| 9 | Output location | `<pdf-dir>/<pdf-stem>-study/` with `guide.md`, `answers.md`, `.work/` |
| 10 | Language | English, matching the paper's terminology |
| 11 | Guide format | Per chunk: heading with pages and minutes, one-line orientation (no answers), checkbox questions with priority symbol, recap prompt. Question types shape the writing but are not shown |
| 12 | Prerequisites | "Before you start" box at the top: at most 5 assumed concepts, one line each |
| 13 | Wrap-up | Whole-document synthesis questions after the last chunk, one per main thread |
| 14 | Answer checking | The learner types answers in chat: `check chunk 4: ...`. Claude grades against answers.md and the paper |
| 15 | Review loop | At most one fix round, only for failed chunks; remaining issues are listed in `.work/review.md` |
| 16 | Triggering | Explicit only: `/question-driven-learning` (`disable-model-invocation: true`) |
| 17 | Models | Generators on Sonnet; planner and reviewer on the session model |
| 18 | Existing study folder | Ask first; if regenerating, write to `<stem>-study-2/` (never overwrite) |
| 19 | Material types | `paper`, `chapter`, `notes`, `slides`. Optional argument; otherwise the planner detects it and the report names it. One pipeline; the differences live in `references/material-types.md`, which every agent reads |
| 20 | Whole books | Not one guide. `pages A-B` selects a chapter; with no range and >60 pages (>150 for slides) the coordinator lists chapters from the table of contents and asks. Folder `<stem>-pA-B-study/` so chapters don't collide |
| 21 | Learning material vs paper | Skeleton is goal / main concepts / how they connect instead of problem / contributions. Question mix adds definition, worked-example, connection and apply-it questions; fewer critical ones. Wrap-up is practice (explain the main idea, small problems with worked answers), plus an optional pointer to 1–3 end-of-chapter exercises |
| 22 | Slides | Chunks by topic, typically 8–20 slides. Locations are slide numbers. Terse slides: still ask about essential ideas, tag `[inferred]` and give the missing explanation in the answer; the guide warns that this is expected |
| 23 | Wrap-up checking | `check wrap-up: W.1 ...`; for apply-it and practice items, valid alternative reasoning counts |
| 24 | Question counts | Content decides, not a fixed number. No cap per chunk (was 8): a dense chunk is re-read rather than split or trimmed, and the guide's "How to use" says so. No essential quota (was 1–3); zero is allowed. Apply-it questions wherever the chunk teaches something applicable (was at most 1–2). Filler is the risk a cap used to limit: the generator asks only about key ideas and figures, tables or equations that carry meaning, and the reviewer flags filler. Prerequisites stay at most 5 and chunks stay 5–15 min: those limit attention, not coverage. Decided 2026-12-04 |

## Commands

```
/question-driven-learning papers/refusal.pdf              # generate study folder
/question-driven-learning papers/refusal.pdf appendix     # also cover the appendix
/question-driven-learning book.pdf chapter pages 45-80   # one chapter of a book
/question-driven-learning lecture3.pdf slides             # a slide deck
/question-driven-learning check chunk 4: Q4.1 ... Q4.2 ...  # grade typed answers
/question-driven-learning check wrap-up: W.1 ...
```

## Pipeline

```
PDF ──► Planner (whole paper)
          └─► .work/plan.json: skeleton, prerequisites, chunk map (pages, key ideas,
              figures/equations, orientation), synthesis questions + answers
      ──► Generators, one per chunk, in parallel (Sonnet)
          input: skeleton + chunk entry; each reads its own pages from the PDF
          └─► .work/chunk-<id>.md: questions + answers + locations + tags
      ──► Reviewer (whole paper, fresh context)
          checks coverage, correctness, order, answer leakage, duplicates, clarity
          └─► .work/review.md: PASS/FAIL per chunk with concrete issues
      ──► Fix: re-run generator for FAIL chunks only, with the issues (one round)
      ──► Assemble: guide.md + answers.md (orchestrator)
```

Why the planner gives a skeleton to every generator: a chunk agent that sees only its pages cannot ask "why does this loss address the problem in §1?". The skeleton is small, so context stays cheap.

Why the reviewer reads the paper itself rather than trusting the planner's key-idea list: it should catch what the planner missed, not just confirm the plan.

## Deferred (v2+)

- Evals on 2–3 papers the user knows well; compare multi-agent vs single-agent + reviewer, and Sonnet vs session-model generators.
- Personal "concepts I know" profile to filter prerequisites.
- Per-type evals: one chapter, one set of notes, one slide deck.
- Arxiv IDs/URLs as input.
- HTML view with a progress bar.
