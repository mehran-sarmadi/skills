# Notebook standards

The contract every notebook meets. The planner plans against it, writers write to it, the reviewer checks it. One source of truth: if a rule changes, change it here.

The reader is a researcher who wants to understand how a paper's method is *actually* implemented, and who finds long material hard to sustain. After the notebooks they should rarely need the source files, but can always reach them. Every value they see must be one the original code really produced.

## Core rules

- **Original first.** Import and call the project's own function or class. Re-implement only inside an **Educational Decomposition**, and check it against the original.
- **Real outputs only.** Every output in a notebook comes from executing it. A cell that cannot run is shown as not executed (see *Failures*), never with a guessed output.
- **Tiny and deterministic.** Seeded inputs; every tensor dimension ≤ 8 unless the mechanism needs more (then as small as it allows); CPU only; random weights unless trained weights are cached and needed (see *Mechanism only*). A reader must be able to check a printed tensor by eye.
- **The repo is read-only.** Nothing in a notebook edits a repo file or writes into the repo. Anything the original code saves goes to `codebase_understanding/.scratch/` (pass an output path or a temporary directory; if the code hard-codes a path inside the repo, do not call that part and say why). Import-time obstacles are solved inside the notebook with a cell marked `# workaround: <why>`.
- **One block, one symbol.** A code cell does one thing for one symbol. A block never spans unrelated functions.

## Tiers

The planner gives each symbol a tier by its **meaning for the method**, not by where it lives:

| Tier | What | Treatment |
|---|---|---|
| `core` | The method itself: the algorithm, architecture, loss, aggregation, intervention, whatever the paper claims | Full **function block** or **class block** |
| `utility` | Project code that supports the method: data processing, metrics, helpers | **Light block**: elements 1, 2, 3, 6, 7 of the function block |
| `external` | A library call (torch, numpy, transformers…) that does real work in a core or utility block | **Inline cell** inside its caller's block: one line on what it computes *here*, input and output shapes and values printed. Never the library's internals |
| `plumbing` | Config system, logging, registries, CLI parsing, framework glue | One row in `00_overview`'s flow; `summarized` in coverage |
| `stdlib` | `os`, `json`, `argparse`… | Nothing |

Anything central to the method is promoted to `core`, even an external call (e.g. the `einsum` that *is* the attention score).

## Function block (tier `core`)

In this order:

1. **Purpose**: 1–2 sentences: what it computes and why the method needs it.
2. **Source** line, exactly this format (a script checks it):
   `**Source:** \`relative/path.py:LINE\` · \`qualname\``
   where `LINE` is the line of the `def` (or `class`), relative to the repo root.
3. **I/O table**: `| Variable | Type / shape | Meaning |`, one row per argument that matters and one per return value. Shapes in symbols (`(N, D)`) with what each symbol is.
4. **Context** line: `**Called by:** … · **Calls:** … · **Output used by:** …` (qualnames; `—` if none; link the notebook that covers each when there is one).
5. **Import** of the original (`from pkg.mod import fn`).
6. **Tiny input**: seeded, small, printed. Make it *meaningful*: values whose result a reader can predict (weights `[1, 2, 1]`, not `randn`), unless randomness is the point.
7. **Call** the original and print the result.

Then, when they apply:

- **Educational Decomposition** (required when the body has ≥ 2 meaningful steps). A markdown cell titled `### Educational Decomposition` that says it re-implements the original step by step, then one cell per step, each printing its intermediate value with its shape. It ends with
  `assert torch.allclose(original_out, decomposed_out)` (or `np.allclose`, or `==` for non-float results) and a print saying the check passed. Use the original's own variable names. If an exact match is impossible (sampling inside, dropout), seed both or put the module in `eval()` mode; if still impossible, say why instead of asserting.
- **Playground** (optional): only when changing a parameter changes behaviour in a way worth seeing. A cell that begins with `# ▶ change these` and a few named parameters, run once with defaults, then 2–3 pre-run variations that show contrasting behaviour (a weight going to zero, one client dominating, a mask all ones), each with a one-line comment on what to notice. `ipywidgets` may be added as an extra cell after these, never as the only view, because widget output is not saved.
- **Mechanism only** banner (required when real behaviour depends on trained weights or real data): `> ⚠️ **Mechanism only.** Random weights / synthetic data: this shows how the computation works, not what the trained model does.`
- **Paper** back-link (when a paper is given and this symbol implements part of it): `**Paper:** Eq. 3, §3.2 → see [NN_paper_mapping](NN_paper_mapping.ipynb)`.

## Class block (tier `core`)

1. **Purpose** and **Source** line (as above, pointing at the `class` line).
2. **Constructor table**: `| Argument | Default | Value used here | Meaning |`.
3. **Tiny instance** from a mini config (smallest sizes that keep the structure: 1–2 layers, hidden 8, vocab 16…).
4. **State after `__init__`**: for an `nn.Module`, print the module tree, then a table of parameter name, shape and count (a cell computing it, not typed by hand). For other classes, a table of the attributes that matter, printed from the instance.
5. **Main method** (`forward`, `step`, `aggregate`, `__call__`…): the full function block, elements 2–7 and the applicable extras.
6. **Other public methods**: each by its own tier (a `core` method gets a function block, a `utility` method a light block, trivial getters nothing).
7. **Lifecycle** (stateful classes: a server, client, optimizer, hook manager, context manager): one cell that calls the methods in the order the real code does and prints the state after each call.

Trivial dataclasses and config classes get only 1–3.

## Config-switch comparison

For methods that differ only by configuration (e.g. which parameter names stay local in federated LoRA variants). A markdown cell names the config key and lists the variants with their values and the config files they come from (`path:line`). Then one cell runs the **same original code** on the **same tiny input** under each variant, and prints the difference side by side as a table (which parameters are shared or kept, which output changes). End with one sentence on what the comparison shows.

## Notebook layout

Each notebook is a jupytext percent-format `.py` file (`# %%` code cells, `# %% [markdown]` markdown cells) that the build script executes into `.ipynb`.

- **Header** (first markdown cell):
  ```
  # NN · Title
  **You'll understand:** one line.
  **You need first:** previous notebooks, or "nothing".
  ← [prev](NN-1_name.ipynb) · [next](NN+1_name.ipynb) →
  ```
- **Setup** (first code cell): `from _setup import *`. It puts the repo on `sys.path`, hides CUDA, seeds `random`/`numpy`/`torch`, sets compact print options, and defines `REPO` and `SCRATCH`.
- Then the blocks, each under a `## qualname` heading, in the order that tells the story (data before the function that consumes it, callee before caller when the caller's block needs it).
- **Footer**: `## What you now know` with three bullets, each a fact the reader could not have stated before.
- **Size**: about 6 core blocks at most (a 20–30 minute sitting). Bigger is split.

### `00_overview`

1. One paragraph: what the repo does and which part of it is the paper's method.
2. The execution path from the entry point as a Mermaid flowchart (a ```` ```mermaid ```` block in markdown), method nodes marked.
3. Table of the config keys that change behaviour: key, value in the chosen config, `path:line`, effect.
4. Notebook map: notebook, the concepts and symbols it covers, reading order.
5. A tiny real end-to-end run if one finishes on CPU in under ~60 s; otherwise one line pointing to the end-to-end notebook, or saying why there is none.

## Prose

Prose carries what the code cannot show: purpose, why a step exists, what to notice in an output. Every markdown line passes the test "does the reader learn something the next cell will not show them?". Write the target, not the padding:

- Say what an output shows in one line *after* the cell, not a paraphrase of the code before it.
- Explain a library call by what it computes on these values, not by how the library works.
- Motivation and history belong to the paper; link to it instead.

## Mechanism only

When behaviour depends on trained weights (a refusal direction from LLM activations, a classifier's decision), the default is a tiny random-weight model built from the repo's own classes or a tiny config of the library model, plus the banner. If a small real model is **already in the Hugging Face cache** and the plan says to use it, add a separate `### With a real model` part after the mechanism part; it never replaces it. No notebook downloads a model.

## Failures

A cell that still fails after the fix round is not deleted and not faked. The build script's quarantine turns it into a commented-out cell preceded by `> ⚠️ **Not executed:** <ErrorType: first line of the message>`. Coverage lists it as `failed`.
