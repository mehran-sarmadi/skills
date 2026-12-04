# Material types

The skill handles four kinds of material. They share the same pipeline, but differ in what the reader should take away, how much text fits in a chunk, which questions help, and what the wrap-up practises. `plan.json` records the type in `material`. Read the general section and **only the section for that type**.

## General: research vs learning material

- A **paper** argues for a contribution. The reader's goal is to follow and judge the argument: problem, idea, evidence, limits.
- A **chapter**, **notes** or **slides** teach a body of knowledge. The reader's goal is to understand and *use* the concepts: define them, see how they connect, follow the worked examples, and apply them to a new case. Critique matters less; application matters more.

## paper

A research paper or preprint.
- Skeleton: `problem`, `core_idea`, `contributions`, `notation`.
- Chunks: 1–3 pages of a dense two-column paper, split along the paper's sections.
- Question mix: factual, conceptual, mechanistic, mathematical, reasoning (why this design choice), critical (assumptions, failure modes). Figures, tables and key equations by number.
- Wrap-up (`synthesis`): whole-paper questions, one per main thread of the paper, such as the contribution in one sentence, the weakest assumption, how the parts fit together, how a researcher could use or extend the work.
- Scope: related work gets few questions; appendix only on request; never the references.

## chapter

One chapter (or a page range) of a textbook or monograph.
- Skeleton: `goal` (what the reader should be able to do after this chapter), `main_concepts`, `how_they_connect`, `notation`.
- Chunks: usually 2–5 pages, split along the chapter's sections and subsections. A worked example belongs in the same chunk as the concept it illustrates.
- Question mix:
  - **definition**: "In your own words, what is a sufficient statistic?" Ask for the meaning, not the verbatim wording.
  - **worked example**: "In Example 3.2, what is the key step that makes the integral tractable?"
  - **mechanistic / mathematical**: what a theorem, algorithm or equation says, step by step or term by term.
  - **connection**: how this concept relates to an earlier one in the chapter, or differs from a similar one.
  - **apply it**: a small new case the text does not cover, answerable by applying what the chunk taught ("What would the estimator give if all samples were equal?"). Ask one wherever the chunk teaches something that can be applied, and none where it doesn't; tag their answers `[inferred]`.
  - Proofs: ask about the idea or the key step of a proof, not every line.
- Wrap-up (`synthesis`): practice items, as many as the main concepts need: explain the chapter's main idea in a few sentences, plus short problems that apply its concepts, with worked answers. If the chapter ends with exercises, the planner may add one line recommending 1–3 of them by number ("Try Exercises 3.4 and 3.7: they practise X"), without solving them.
- Scope: end-of-chapter exercises, bibliographic notes and "further reading" get no chunk questions. Margin boxes and asides only if they carry a real idea.

## notes

Lecture notes or course handouts written as continuous text (not slides).
- Everything as for `chapter`, with two differences:
  - Notes are often terser than a textbook and skip steps. When a step is implied, ask about it and tag the answer `[inferred]`, explaining the missing step in the answer.
  - Prerequisites often come from earlier lectures of the course. Name them as such ("from an earlier lecture: the bias–variance decomposition").

## slides

Lecture slides exported to PDF, usually one slide per page.
- Skeleton: as for `chapter`.
- Chunks: by topic, not by page count. A slide holds far less text than a page of prose, so a chunk is typically **8–20 slides** (5–15 minutes of study, not of flipping). Merge title slides, agenda slides and section dividers into the next chunk. Never make a chunk of only one or two slides unless it is a dense derivation.
- Locations: use slide numbers, which are PDF page numbers ("slide 12"). If the deck repeats a slide with incremental builds (the same slide revealed step by step), treat the builds as one slide.
- Question mix: as for `chapter`, but expect less explanation on the page. Slides often show a formula, diagram or bullet list whose explanation was spoken in the lecture.
  - Prefer questions the slides do answer: what a diagram shows, what each term of a formula means, the steps of an algorithm listed on a slide, the takeaway of a plot.
  - For an essential idea the slides only gesture at, still ask, tag the answer `[inferred]`, and in the answer give the short explanation the lecture would have given, so the learner is not stuck.
  - Ask about diagrams and plots more than for text-heavy material: on slides they often carry the content.
- Wrap-up (`synthesis`): as for `chapter`.
- Scope: skip title, agenda, "questions?" and reference slides.
