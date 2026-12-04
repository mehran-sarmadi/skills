# Output format

Two files. `guide.md` is what the learner looks at while reading, so it must contain no answers and as little visual noise as possible. `answers.md` mirrors it with the same numbering.

Use `material` from `plan.json` for the few wording differences below (noted inline). Priority symbols: `essential` → ⭐, `important` → ◆, `optional` → ○. The question's `kind` is not shown in either file.

## guide.md

```markdown
# <Title>: study guide

**How to use:** for each chunk, read its questions first, then read the pages (or slides) to find the answers. Answer each one in your head *without looking*, then tick it. Stuck? Mark it and move on. Some chunks have many questions: read the chunk more than once if you need to, rather than trying to hold every question at once.
**Low energy?** Do only the ⭐ questions. · ⭐ essential · ◆ important · ○ optional
**Total:** <N> chunks · <Q> questions (<E> ⭐) · ~<M> min
**Check answers:** `/question-driven-learning check chunk 3: Q3.1 ... Q3.2 ...` · Answer key: `answers.md` (spoilers)

## Before you start
Concepts this <paper | chapter | lecture> assumes:
- **KL divergence**: <one-line definition>

---

## Chunk 1 · Introduction: why refusal might be one direction (pp. 1–2, ~8 min)
> <orientation line>

- [ ] ⭐ **Q1.1** <question>
- [ ] ◆ **Q1.2** <question>
- [ ] ○ **Q1.3** <question>
- [ ] 🔁 **Recap:** look away and explain this chunk in 2 sentences.

---

## Wrap-up: the whole paper
- [ ] ⭐ **W.1** <synthesis question>
- [ ] ◆ **W.2** <synthesis question>
```

Wording by material:
- Chunk heading location: `(pp. 1–2, ~8 min)` for paper, chapter and notes; `(slides 5–14, ~10 min)` for slides.
- Wrap-up heading: `## Wrap-up: the whole paper` for a paper; `## Wrap-up: practice` for chapter, notes and slides.
- If `plan.json` has `exercises_tip`, add it as a final line under the wrap-up: `**Exercises:** <tip>`.
- For slides, add one line under the header: `**Slides are terse:** an answer tagged [inferred] may explain what the lecturer would have said; that is expected.`

Omit "Before you start" if there are no prerequisites. Pages are PDF page numbers.

## answers.md

```markdown
# <Title>: answer key

> Spoilers. Look here only after you have tried. `[stated]`: written in the text. `[inferred]`: you have to reason to it.

## Chunk 1 · Introduction: why refusal might be one direction

**Q1.1** <question>
<answer> `[stated]` (p.1, §1)

**Q1.2** <question>
<answer> `[inferred]` (p.2, Fig. 1)    ← for slides: (slide 12)

## Wrap-up

**W.1** <question>
<answer>
```

The recap prompt has no entry in answers.md.
