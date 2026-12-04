# Output format

Two files. `guide.md` is what the learner looks at while reading, so it must contain no answers and as little visual noise as possible. `answers.md` mirrors it with the same numbering.

Priority symbols: `essential` → ⭐, `important` → ◆, `optional` → ○. The question's `kind` is not shown in either file.

## guide.md

```markdown
# <Paper title>: study guide

**How to use:** for each chunk, read its questions first, then read the pages to find the answers. Answer each one in your head *without looking*, then tick it. Stuck? Mark it and move on.
**Low energy?** Do only the ⭐ questions. · ⭐ essential · ◆ important · ○ optional
**Total:** <N> chunks · <Q> questions (<E> ⭐) · ~<M> min
**Check answers:** `/question-driven-learning check chunk 3: Q3.1 ... Q3.2 ...` · Answer key: `answers.md` (spoilers)

## Before you start
Concepts this paper assumes:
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

Omit "Before you start" if there are no prerequisites. Pages are PDF page numbers.

## answers.md

```markdown
# <Paper title>: answer key

> Spoilers. Look here only after you have tried. `[stated]`: written in the text. `[inferred]`: you have to reason to it.

## Chunk 1 · Introduction: why refusal might be one direction

**Q1.1** <question>
<answer> `[stated]` (p.1, §1)

**Q1.2** <question>
<answer> `[inferred]` (p.2, Fig. 1)

## Wrap-up

**W.1** <question>
<answer>
```

The recap prompt has no entry in answers.md.
