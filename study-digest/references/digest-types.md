# Digest types

A digest is the reader's personal, trusted replacement for the source: after studying it once, they come back to the digest, not the PDF. It is not a short summary. It keeps every idea a reader needs, explains it more plainly than the source, keeps key equations and exact numbers, shows the important figures, and cites a location for everything so that a doubt sends the reader to one page, not the whole document.

`digest-plan.json` records the type in `material`. Read the general section and **only the section for that type**.

## General

- **Paper**: argues for a contribution. The digest lets the reader recall the problem, the idea, how the method works, what the evidence shows and where it is weak.
- **Chapter, notes, slides**: teach a body of knowledge. The digest lets the reader recall and *use* the concepts: what each one means, why it works, how they connect, the formulas, and a worked example.
- **Length**: whatever the content needs, typically a third to half of the source's text. Cut repetition, filler, hedging, citations lists and long related-work surveys; never cut a step of the argument or a concept later parts build on. Slides are the exception: their digest is usually *longer* than the slides, because it adds the explanation.
- **Plain explanation**: write for a PhD student in a neighbouring area. Short sentences, the source's own terms (defined on first use), an intuition before the formalism.
- **Equations**: keep the ones that carry the idea, in LaTeX (`$...$` inline, `$$...$$` display), each followed by what every symbol means and what the equation says in words. Skip routine algebra.
- **Numbers**: main results with their exact values and the comparison that matters ("88.1 vs 87.7 for the best baseline, Table 1"). Do not round or paraphrase numbers.
- **Locations**: every paragraph, list item group, equation and table ends with where it comes from: `(p.5, §3.2, Eq. 4)`. Pages are PDF pages. Slides: `(slide 12)`. Slides with notes: `(slide 12; notes p.4)`.
- **`[added]`**: anything not in the source (an explanation the source skips, an intuition of your own, a connection to outside knowledge) is tagged `[added]` so the reader knows to trust it a little less. Keep additions short and correct.
- **Figures**: the reader sees the image, then three short lines: what it shows, the takeaway, and which claim it supports. Tables are reproduced in Markdown (the rows and columns that matter, exact values) unless they are too large or complex, in which case they are cropped as images like figures.

## paper

- Sections, in this order. **Always**: TL;DR; Problem & motivation; Core idea & contributions; Method (one section per main part of the method, following the paper's own structure, e.g. "Method: formulation", "Method: architecture", "Method: training objective"); Experiments & results; Limitations & assumptions.
- **Only if the paper has real content for them**: Background & prerequisites (concepts the paper assumes); Key equations (only if the math is spread out and a single reference block helps; otherwise equations live in the Method sections); Ablations & analysis; Related work (a short positioning paragraph: what came before and how this differs, not a list of papers).
- Limitations: the authors' own, plus obvious ones they do not state (tagged `[added]`).
- Scope: the appendix only if in scope (otherwise listed in the coverage as intentionally omitted); never the references.

## chapter

- Sections, in this order. **Always**: TL;DR (what this chapter teaches and why it matters); one section per main concept ("Concept: sufficient statistics"), in the chapter's order; How the concepts connect; Key formulas & results (a one-glance cheat sheet: each formula or theorem with one line on when to use it, and a pointer to the concept section).
- Each concept section: definition in plain words; intuition; the key formula or statement with its symbols explained; a worked example from the text (with its number and page), stepped through; common confusions or pitfalls (from the text, or `[added]` if obvious and useful).
- **Only if present**: Prerequisites (from earlier chapters or outside); Algorithms / procedures (numbered steps); Proofs: the idea and the key step only, inside the relevant concept section.
- Scope: end-of-chapter exercises, bibliographic notes and further reading are listed in the coverage as intentionally omitted. Margin boxes and asides only if they carry a real idea.

## notes

- As for `chapter`. Notes often skip steps: fill an important missing step briefly, tagged `[added]`. Prerequisites often come from earlier lectures; name them as such.

## slides

- As for `chapter`, with section boundaries following the deck's topics.
- Slides are terse; the spoken explanation is missing. For each concept, give the explanation the lecturer would have given, tagged `[added]` where the slides do not say it. Diagrams and plots often carry the content: include them as figures (usually as whole slides).
- Locations are slide numbers. Incremental builds of one slide count as one slide; cite the last, complete build.
- Scope: skip title, agenda, "questions?" and reference slides.

## slides + notes

Two PDFs of the same lecture: one deck of slides, one set of notes (or a textbook section the lecture follows).
- Structure from the slides (their order and topics); explanation from the notes; figures mostly from the slides.
- Locations cite both where both cover a point: `(slide 12; notes p.4)`.
- Material in the notes but not the slides (or the other way round) is still covered; say in the text when only one source has it if that matters ("the notes add a proof the slides skip").
- Tag `[added]` only what neither source says.
