---
name: explain-with-prints
description: Add switchable "learning prints" to a Python codebase so the user can run it and watch what each part does and why. Prints are off by default (--explain flag or EXPLAIN=1), loop steps print only for the first batch, and a --toy preset makes runs finish in seconds on a CPU without overwriting real results or checkpoints. Use this whenever the user wants to understand, learn, trace or walk through a Python project (ML training, attacks, pipelines, scripts) by running it, e.g. "add prints so I understand what's happening", "instrument this code so I can follow it", "I'm on a branch to study this code", "trace what the code does when I run it", even if they don't say "skill" or "explain".
---

# Explain with prints

Goal: the user runs their own Python code and reads, step by step, **which file runs, why it runs, and what it produced**, without the prints damaging normal runs, real results or trained models.

The user's purpose is understanding, not debugging. Every print should answer "what is the aim of this code?" in plain words, then show concrete evidence (shapes, losses, counts). Raw value dumps without a "why" teach nothing.

## Workflow

### 1. Read the codebase first

Before asking anything, find:
- the entry point (`main.py`, the CLI, `run.sh`, a notebook) and how it dispatches (modes, subcommands)
- the argument parser, if there is one
- expensive loops (epochs, batches, optimisation steps) and their default sizes
- every place that **writes** files: results, figures, logs, and especially **checkpoints or model weights**
- the device (`torch.cuda.is_available()`). On a CPU-only machine, full runs can take hours, which makes the toy mode essential
- the project's virtualenv (`.venv/bin/python`, `uv run`), since a bare `python` may not exist

### 2. Ask one round of questions, each with a recommended answer

Use the format below. Word each question so that "yes" accepts the recommendation. Base the recommendations on what step 1 found, including concrete numbers.

```
❓ **Q1** - **<title>**: <question>

➡️ <recommended answer>
```

Questions to cover:
1. **Scope**: every file, or only the code path the user actually runs? (Recommend the used path; accept "all".)
2. **Switch**: add `--explain` (off by default), so normal runs and scripts keep their exact output?
3. **Loop volume**: print every step only for the first batch/epoch, then one summary line per batch? (Example: 100 steps × 20 batches would bury the useful lines.)
4. **Print content**: why + what + a `[file.py]` tag in every section header?
5. **Toy size**: add a `--toy` preset (tiny data, few steps, 1 epoch) that writes to a separate output dir? Give the run time you expect, e.g. "about 20 s on CPU".

If an answer opens new questions (e.g. "what about toy data?"), ask them in a second round. Don't edit code until the user confirms.

### 3. Add the helper module

Copy `scripts/explain.py` from this skill into the project root (or the package folder that every module can import). It provides `enable`, `plan`, `header`, `sub`, `say`, `detail`, `once`, `show_step`, `end_first_batch`, `wrote`, `quiet` and `t`. Its docstring shows the output layout: numbered stages (`━━ [3] utils.py · loading data ━━`), calls nested under them with `├─▸`, tree-indented lines, and an automatic `done in X s` block listing every file written. Colours appear only on a terminal (`NO_COLOR` turns them off). It has no dependencies. `EXPLAIN=1` also turns it on, which helps in notebooks and scripts without argparse.

Keep the helper in its own module rather than in `utils.py`. Model files and utils import it, and a separate module avoids import cycles.

### 4. Add the flags

With argparse, add `--explain` and `--toy`. For the toy preset, explicit flags must still win (`--toy --steps 50`). Do that by parsing once, then setting defaults:

```python
TOY = {"n_eval": 20, "batch_size": 10, "steps": 10, "epochs": 1}  # adapt to the project
...
p.add_argument("--explain", action="store_true", help="print what each part does and why")
p.add_argument("--toy", action="store_true", help="tiny run for learning; writes to results_toy/")
pre, _ = p.parse_known_args()
if pre.toy:
    p.set_defaults(**TOY)
args = p.parse_args()
args.results_dir = "results_toy" if args.toy else "results"
explain.enable(args.explain)
```

Then:
- Replace every hard-coded `"results/..."` path with `args.results_dir`. If a standalone script (e.g. a table builder) reads the results, give it the same `--toy` flag, and make it look for the toy run names (e.g. `pgd10`, not `pgd100`).
- Cut the datasets to a small `Subset` when `--toy` is on: train, val and test, so that the evaluation inside training is fast too.
- **Protect trained weights.** If a mode saves a checkpoint, `--toy` must save it under `results_toy/`, not over the real one. Overwriting a checkpoint that took hours to train is the worst thing this skill can do.
- Add the toy output dir to `.gitignore`.

### 5. Add the prints

Go file by file through the path the user runs. Patterns that work:

| Where | What to print |
|---|---|
| Entry point | `plan([...])` with the stages in order, then one line saying what the chosen mode does and which task it serves |
| Arguments | the values that matter for this mode, with units (`eps=0.0078 (2/255)`) |
| Data loading | dataset sizes, one sample's shape and value range, batch count, preprocessing that matters later (e.g. "not normalised here; the model normalises") |
| Model build / first forward | `sub()` + parameter count; shapes through each stage, wrapped in `once("key")` so they print once |
| Core algorithm | `header()` with a why line that names the idea (the paper concept, the assignment task); then key shapes |
| Loops | `if explain.show_step(i, steps): explain.detail(...)` with loss, progress metric (e.g. "fooled 3/9"), constraint values |
| End of batch | `explain.end_first_batch()` right after the per-batch summary |
| Checks / asserts | after they pass, say what was proven ("max\|delta\| = 2.000/255 <= eps") |
| Outputs | `wrote(path, "what it holds")` after each save; the end block lists them (no extra line mid-run) |

Rules for the layout:
- `header()` only for top-level stages the user should count (args, data, model, the mode's main function, final numbers). A function called **inside** a stage (a forward hook, an attack, a mask builder, a per-batch block) uses `sub()`, and its lines use `detail()` so they sit under it.
- A helper called many times (e.g. Grad-CAM 4×) gets the full explanation once (`once("key")`) and a one-line `-> name: result` on later calls. Repeating a 5-line block is the main source of noise.
- Wrap noisy library calls (dataset download messages) in `with explain.quiet():`. `enable()` already hides `FutureWarning`s.
- Never explain with a dummy input (e.g. `torch.zeros`): the first-forward prints would show a meaningless range. Let the first real batch trigger them.

Rules for the text:
- The **why** names the purpose in domain terms ("push the prediction away from the true class y"), not the mechanics ("compute the gradient").
- Point out non-obvious behaviour the user might miss: something is recomputed only for a metric, an RNG is reseeded per batch so resumes reproduce, wrongly classified images are skipped.
- Read the project's glossary or README and use its terms.
- Wrap expensive explain-only computations in `if explain.ON and explain.DETAIL:` so they cost nothing when the switch is off.
- Don't change behaviour. No changed control flow, RNG calls or tensor math. A print that consumes randomness changes the results.

**Editing technique.** For large mechanical insertions, write a small patch script to the scratchpad that does `assert text.count(old) == 1` before each replace, then run it. If one replacement fails, the script stops before writing, so nothing is half-patched. Then fix and re-run. Keep the script in a file, not a heredoc, so a re-run doesn't need it retyped.

### 6. Verify

Run all of these, and report the real output:
1. Every mode the user runs, with `--toy --explain`. Read the output once as the user would: is the order logical, is each header followed by a why line, is anything flooding the screen?
2. The same mode with `--toy` and no `--explain`. The output must be identical to before your changes (apart from file paths).
3. `md5sum` the real checkpoints before and after a toy `train` run. They must match.
4. `ls results/`. The real results folder must be unchanged.

A `BrokenPipeError` after piping into `head` comes from `head` closing the pipe, not from the code.

Say plainly when toy numbers are not meaningful (e.g. "10 PGD steps is too few; toy ASR is not the real ASR").

### 7. Document and hand over

- Add a short "Learning mode: `--explain` and `--toy`" section to the README, with one example command.
- Don't commit unless asked.
- Finish with the one command to run first, and a suggested reading order (e.g. the simplest mode first, then the core one), naming the section of the output to read first.
