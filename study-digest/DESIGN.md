# study-digest: design

## Problem

After studying a paper (or chapter, or lecture), the reader does not trust their highlights or summary to have caught everything, so the next time they need it they re-read it from the start. Without a summary the same happens. The loop costs time and never feels finished. Repeated checking is known to lower confidence in one's own memory without improving it (van den Hout & Kindt), and re-reading, highlighting and summarising are weak study techniques next to self-testing and spacing (Dunlosky et al., 2013).

## Idea

An AI-written **digest** the reader keeps *instead of* the source: complete for what matters, plainer than the original, with figures inline and a location for every claim. What ends the loop is not a perfect summary but **visible evidence**: a coverage map that shows how every part of the source was handled, one "Checked" box per section, and a short Definition of done. A doubt then sends the reader to one cited page, not page 1.

The digest is a reference, not the way to learn: understanding comes from reading with `question-driven-learning` (self-testing). The two skills are independent but share the `<stem>-study/` folder.

## Decisions (from the design session)

1. **Name** `study-digest`. **Inputs**: research papers, book chapters, lecture notes, slides, and slides + notes for one lecture.
2. **Location**: the shared `<pdf-dir>/<stem>-study/` folder next to the first PDF (`<stem>-pA-B-study/` with a page range): `digest.md`, `coverage.md`, `figures/`, beside the study guide's `guide.md` and `answers.md`. A central knowledge base can come later.
3. **Language**: English. The reader may rewrite any part in any language.
4. **Paper template**: always TL;DR, Problem & motivation, Core idea & contributions, Method (split along the paper's structure), Experiments & results, Limitations & assumptions; optional Background, Key equations, Ablations, Related work; then My notes, Open questions (reader's) and Coverage.
5. **Depth**: as long as needed, roughly a third to half of the source; key equations in LaTeX with every symbol explained; main results with exact numbers; every paragraph ends with a location.
6. **Figures**: the planner picks the meaningful ones (usually 3–6 for a paper). `scripts/crop_figures.py` crops them with PyMuPDF via `uv run --with pymupdf` (nothing to install): figures from the caption upward to the nearest body text, tables via PyMuPDF's table detector. The coordinator looks at every crop and corrects it with an explicit clip or the whole page. Each figure gets Shows / Takeaway / Supports lines. Small and medium tables are Markdown tables with exact values.
7. **Checking**: one `- [ ] Checked` per section, no three-state status. Problems go under Open questions or are fixed in place.
8. **Definition of done** at the top: every section ticked; open questions written (or "none"); ⭐ study-guide questions answered if a guide was used; "Done. I do not re-read unless I have a new, specific purpose."
9. **The reader's edits are safe**: an existing `digest.md` is never overwritten; a re-run writes `digest.new.md`, `coverage.new.md` and `figures-new/`.
10. **Pipeline**: planner (session model; also writes the TL;DR) → parallel Sonnet section writers while the coordinator crops figures → assemble draft → **one** independent reviewer (accuracy and coverage; writes `coverage.md`) → one fix round for failed sections → final digest. No separate visual, math or assembler agents, and no second review: more checking would rebuild the perfectionism loop.
11. **Appendix** excluded by default and listed as omitted on purpose; `appendix` includes it.
12. **Testing**: no formal evals yet; the user tries it on 2–3 of their own documents and we improve it from that.
13. **Learning material** (chapter, notes, slides): TL;DR; one section per concept (definition, intuition, key formula, worked example, common confusions); How the concepts connect; Key formulas & results cheat sheet; optional Prerequisites, Algorithms, proof ideas.
14. **Slides + notes**: two PDFs → one digest; structure from the slides, explanation from the notes, locations cite both, folder named after the first PDF. Two PDFs at most.
15. **Slides only**: the digest adds the lecturer's missing explanation, tagged `[added]`; the reviewer checks additions. `[added]` marks anything not in the source, for every type.
16. **Whole books**: same as `question-driven-learning`: a page range, or the table of contents and a question when the PDF is over ~60 pages (~150 for slides).
17. **Rules file**: `references/digest-types.md`, separate from `question-driven-learning`'s `material-types.md`, so the skills stay independent.
18. **Type detection**: automatic, overridable by an argument; two PDFs always mean `slides+notes`.

## Choices made while building (revise after use)

- The reviewer reads the assembled draft (not separate section files), so it sees duplication and the whole TL;DR.
- Coverage statuses: ✅ covered / ✅ main points / ✅ shown / ⏭️ omitted on purpose / ⚠️ possibly missed. Gaps closed by the fix round are updated to ✅ "(added after review)" by the coordinator, not re-reviewed.
- Each section's writer gets a target length from the planner, to keep the total near a third to half of the source.
- Work files live in `<study>/.work/digest/` so they never collide with the study guide's `.work/plan.json`.
- A "Coming back later" line in the digest gives the retrieval order: TL;DR → Method/Concepts → Results and figures → the cited page → `coverage.md` → `guide.md`.

## Usage

```
/study-digest paper.pdf
/study-digest paper.pdf appendix
/study-digest book.pdf chapter pages 45-80
/study-digest lecture5-slides.pdf lecture5-notes.pdf
```

## Deferred

- A `knowledge-review` skill: spaced self-testing over old digests and study guides.
- A central research knowledge base (`<topic>/<paper>/`) and cross-paper comparison.
- Evals on the user's documents; tuning the figure cropper on two-column and slide layouts it gets wrong.
