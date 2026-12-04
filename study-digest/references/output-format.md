# Output format: `digest.md`

The coordinator assembles `digest.md` from `digest-plan.json` and the section drafts. The reader opens it in Obsidian, VS Code or any Markdown viewer, ticks one box per section as they check it, and edits freely: it is theirs.

```markdown
# <Title>

<authors> · <venue_year> · Source: [<file name>](<relative path from the study folder to the PDF>), pp. <range>
<for slides+notes: both sources on this line>

**Definition of done**
- [ ] Every section below is ticked
- [ ] Open questions are written down (or I wrote "none")
- [ ] The ⭐ questions in `guide.md` are answered (skip if I did not use the study guide)
- [ ] **Done.** I do not re-read this <paper | chapter | lecture> unless I have a new, specific purpose.

**Coming back later:** the main idea → TL;DR · how it works → the Method / Concept sections · the evidence → Results and the figures · one detail → the page cited next to it · am I sure I got everything? → `coverage.md` · test yourself → `guide.md`.

`[added]` = not in the source; an explanation added for clarity. `(p.5, §3.2)` = where to look in the source.

---

## TL;DR
- [ ] Checked

<tldr from the plan>

## <heading of section 1>
- [ ] Checked

<section body>

## <heading of section 2>
- [ ] Checked

...

---

## My notes
<!-- Your own ideas, links to your research, what you would reuse. -->

## Open questions
<!-- What is still unclear, or what you doubt in the digest. "None" is a valid answer. -->

## Coverage
<one line from coverage.md: e.g. "All 9 parts of the paper covered; appendix omitted on purpose; 0 possibly missed.">  Full map: [coverage.md](coverage.md).
```

Rules:
- Every section from the plan gets a `##` heading and exactly one `- [ ] Checked` line under it. "My notes", "Open questions" and "Coverage" get no checkbox.
- Image links are relative to the study folder: `figures/<id>.png` (or `figures-new/<id>.png` on a re-run).
- The Definition of done says `paper`, `chapter` or `lecture` to match `material` (notes and slides are a lecture).
- If the study folder has no `guide.md`, drop "· test yourself → `guide.md`" from "Coming back later". Keep the Definition of done line about `guide.md` as it is: it already says to skip it, and the reader may make a guide later.
- Do not edit the section bodies while assembling, except to remove an exact duplicate paragraph across sections (keep the earlier one).
