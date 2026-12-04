# skills

Personal [Claude Code](https://docs.claude.com/en/docs/claude-code) skills for studying, coding and writing.

| Skill | What it does | How it starts |
|---|---|---|
| [question-driven-learning](question-driven-learning/) | Turns a PDF into questions to read *before* each part, with a separate answer key | `/question-driven-learning` only |
| [study-digest](study-digest/) | Turns a PDF into a digest you keep *instead of* re-reading the source | `/study-digest` only |
| [codebase-notebooks](codebase-notebooks/) | Turns a research repo into executed, CPU-only notebooks that run its original code on tiny inputs | `/codebase-notebooks` only |
| [explain-with-prints](explain-with-prints/) | Adds switchable "learning prints" to Python code so you can watch it run | Automatically, or `/explain-with-prints` |
| [my-grammarly](my-grammarly/) | Proofreads and polishes writing | Automatically, or `/my-grammarly` |

## Install

Clone the repo, then link each skill you want into `~/.claude/skills/`:

```bash
git clone git@github.com:mehran-sarmadi/skills.git ~/skills
mkdir -p ~/.claude/skills
for s in question-driven-learning study-digest codebase-notebooks explain-with-prints my-grammarly; do
  ln -s ~/skills/$s ~/.claude/skills/$s
done
```

With symlinks, a `git pull` updates the skills. Start a new Claude Code session afterwards; type `/` to check that they are listed. To use a skill in one project only, link it into that project's `.claude/skills/` instead.

**Requirements:**
- The two PDF skills read local PDFs with Claude Code's Read tool.
- `study-digest` crops figures with [uv](https://docs.astral.sh/uv/) (`uv run --with pymupdf`, nothing else to install). Without `uv` it falls back to whole pages via `pdftoppm` (poppler-utils).
- `pdfinfo` (poppler-utils) is used for page counts if present.
- `codebase-notebooks` needs [uv](https://docs.astral.sh/uv/): it runs Jupyter through `uv run --with`, so nothing has to be installed.

---

## question-driven-learning

For reading when long, dense text is hard to sustain. The PDF is split into 5–15 minute chunks. For each chunk you first read its questions, then read the text to find the answers, answer in your head, tick the box and move on.

```text
/question-driven-learning paper.pdf
/question-driven-learning paper.pdf appendix
/question-driven-learning book.pdf chapter pages 45-80
/question-driven-learning lecture5.pdf slides
```

Arguments after the PDF are optional and in any order:
- `paper`, `chapter`, `notes` or `slides`: the material type. It is detected automatically if you leave it out.
- `pages A-B`: only these PDF pages, e.g. one chapter of a book. For a PDF over ~60 pages without a range, it shows the table of contents and asks which chapter to use.
- `appendix`: include a paper's appendix (excluded by default).

**Output**, in `<pdf-dir>/<pdf-stem>-study/` (or `<stem>-pA-B-study/` with a page range):
- `guide.md`: the chunks in reading order, each with its pages and questions. Each question has a checkbox and a priority (⭐ essential, ◆ important, ○ optional). It contains no answers.
- `answers.md`: the answer key. It is a spoiler file, so open it only after answering.

**Check your answers:** type them and the skill grades them against the source:

```text
/question-driven-learning check chunk 3: Q3.1 the direction is the difference of mean activations ... Q3.2 ...
/question-driven-learning check wrap-up: W.1 ...
```

An existing guide is never overwritten. A re-run asks first and writes to `<stem>-study-2/`.

---

## study-digest

For the urge to re-read a paper because you do not trust your highlights or summary to have caught everything. It writes a **digest** you keep instead of the source. The digest is plain-language, organised by headings, and includes the key equations, exact numbers and figures cropped from the PDF. Every claim cites its page, so a doubt sends you to one page, not page 1.

```text
/study-digest paper.pdf
/study-digest paper.pdf appendix
/study-digest book.pdf chapter pages 45-80
/study-digest lecture5-slides.pdf lecture5-notes.pdf
```

Arguments are as for `question-driven-learning`. You can also add a **second PDF** to digest one lecture's slides and notes together: the structure comes from the slides and the explanation from the notes.

**Output**, in the same `<stem>-study/` folder:
- `digest.md`: a **Definition of done** at the top, then one section per heading, each with a `- [ ] Checked` box, then **My notes** and **Open questions**. Text tagged `[added]` is an explanation that is not in the source.
- `coverage.md`: a map from every part of the source to where the digest covers it (✅ covered, ⏭️ omitted on purpose, ⚠️ possibly missed), written by an independent reviewer.
- `figures/`: the cropped figures shown in the digest.

**How to use the digest:**
1. Read a section, with or without the source open, then tick **Checked**.
2. Rewrite anything in your own words, in any language. The file is yours.
3. Write anything still unclear under **Open questions**. "None" is a valid answer.
4. When every box in the Definition of done is ticked, you are done. Do not re-read the source unless you have a new, specific purpose.

When you come back later, start from the TL;DR. Go to the cited page only for a specific detail, and check `coverage.md` if you wonder whether something was missed.

Your `digest.md` is never overwritten. A re-run writes `digest.new.md`, `coverage.new.md` and `figures-new/` for you to merge by hand.

---

## Using the two study skills together

Both write into the same `<stem>-study/` folder and neither needs the other.

1. `/question-driven-learning paper.pdf`: read the paper chunk by chunk with `guide.md`. This is where the understanding comes from.
2. `/study-digest paper.pdf`: tick the digest's sections, add your notes and open questions, and stop.
3. Later, open `digest.md` instead of the PDF, and re-test yourself with `guide.md`.

---

## codebase-notebooks

For understanding how a paper's method is actually implemented. The skill builds notebooks in `<repo>/codebase_understanding/` that import the repo's **original** functions and classes and run them on tiny, deterministic inputs on a CPU, so every value you see is one the real code produced. It never edits the repo.

```text
/codebase-notebooks ~/research/my-repo
/codebase-notebooks ~/research/my-repo --paper paper.pdf
/codebase-notebooks ~/research/my-repo aggregation
/codebase-notebooks ~/research/my-repo --overview
```

Arguments after the repo are optional and in any order:
- a **target** (a file, `module.Class`, a function, or a concept word): only that part and what it depends on.
- `--paper <file.pdf>`: add a notebook that maps the paper's equations to the code, marking each as implemented, differs, not found, code only or uncertain.
- `--overview`: only the overview notebook.

Without a target it covers everything reachable from the main entry point, and pauses once to show you the plan before writing.

**Output**, in `<repo>/codebase_understanding/` (kept out of git with `.git/info/exclude`):
- `00_overview.ipynb`: what the repo does, a flowchart of the execution path, the config keys that matter, and a map of the other notebooks.
- `NN_<concept>.ipynb`: one notebook per concept, not per file. Each important function gets its purpose, source location, an input/output table, a real call, and an **Educational Decomposition** that re-runs it step by step and asserts the result equals the original. Some functions also get a playground to change inputs in.
- `coverage.md`: every part of the code and how it was handled (✅ full or light, 📋 summarized, ⏭️ out of scope, ❌ failed, ⚠️ missing).

Open them with `uv run --with jupyterlab jupyter lab codebase_understanding/`, using the same Python environment the skill reports, so the imports work. Results that depend on trained weights are marked **Mechanism only** when random weights were used. Your edited notebooks are never overwritten: a re-run writes `<name>.new.ipynb`.

**When to use which:** use `explain-with-prints` to watch the whole program run, and `codebase-notebooks` to study one mechanism at a time.

---

## explain-with-prints

For understanding a Python codebase (ML training, attacks, pipelines) by running it. The skill reads the code and asks one round of questions with recommended answers. It then adds a small helper module and two flags:

- `--explain` (or `EXPLAIN=1`): prints each stage with which file runs, why, and what it produced (shapes, losses, files written). Loop steps print in full only for the first batch. It is off by default, so normal runs are unchanged.
- `--toy`: a tiny preset (little data, few steps) that finishes in seconds on a CPU. It writes to `results_toy/`, so real results and checkpoints are never overwritten.

It starts automatically when you ask something like:

```text
add prints so I understand what this training code does
```

Then run your code:

```bash
python main.py train --toy --explain
```

---

## my-grammarly

Proofreads and polishes text while keeping your formatting, terminology and voice. It starts automatically on "proofread", "grammar check", "check my writing", or with `/my-grammarly <text>`. Everything after the command is treated as the text to edit, never as a request to answer.

The level is chosen from the keyword you use:

| Keyword | Level | What changes |
|---|---|---|
| "proofread" | 1: strict proofread | Grammar, spelling and punctuation only |
| (none) | 2: standard polish | Also clarity, engagement and tone |
| "critique" | 3: writing coach | Level 2, plus a Coach's Critique of patterns in your writing |

```text
/my-grammarly proofread: <your text>
Critique my essay and help me improve: <your text>
```

The output is a polished draft followed by a change log. Each change is labelled 🔴 Correctness, 🔵 Clarity, 🟢 Engagement or 🟣 Delivery.
