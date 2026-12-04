# codebase-notebooks: design

## Problem

A researcher reading a paper's repository wants to know exactly how the method is implemented, not just how to run it. Reading the files is slow and leaves doubt: you can follow each function and still not know what the data looks like between them, or whether your reading of a line is right. AI explanations of code add a second doubt: they teach the AI's reading, which may differ from what the code does.

## Idea

Turn the codebase into a set of **executed notebooks** that import the original code and run it on tiny, deterministic CPU inputs. Each important function or class gets a standard block: purpose, source location, I/O table, context, a real call, and a step-by-step **Educational Decomposition** that is asserted equal to the original. Playgrounds let the reader change inputs and watch behaviour. An overview notebook gives the macro data flow; later notebooks go micro. A coverage report shows what was taught, summarized, left out, or failed. The notebooks are a permanent, runnable reference, not a one-off answer.

## Decisions (from the design session, 2026-12-05)

1. **Name**: `codebase-notebooks`. Separate from `explain-with-prints`: prints let you follow a real run, notebooks let you study one mechanism. Only the tiny-config idea is shared, as an idea, not code.
2. **The repo is read-only.** Import-time obstacles are solved inside notebook cells marked `# workaround: <why>`; if none works, the skill stops and asks. The build script snapshots the repo before and after every run and reports any change.
3. **Output**: `<repo>/codebase_understanding/`, added to `.git/info/exclude` (local, never `.gitignore`). An edited notebook is never overwritten: re-runs write `<id>.new.ipynb` (detected by a per-notebook hash in `.build/manifest/`).
4. **One command, three scopes** instead of named modes: no target → deep (from the entry point); a target → focused (target plus dependencies); `--overview` → `00_overview` only. `--paper` is independent of scope.
5. **Function block** (core tier), required in order: purpose, `Source:` line (`path:line · qualname`, checked by a script), I/O table, called-by / calls / output-used-by, import of the original, tiny meaningful input, call with real output. Required when they apply: Educational Decomposition ending in `allclose` (≥ 2 steps), mechanism-only banner (trained-weight behaviour). Optional: playground. Banned as padding: restating code, library internals, history the paper gives.
6. **Tiers** by meaning, not origin: core (full block), utility (light block: purpose, source, I/O, input, call), external (inline cell in its caller: what it computes *here*), plumbing (one row in the overview, "summarized"), stdlib (nothing). Anything central is promoted to core.
7. **Class block**: purpose and source, constructor table, tiny instance, state after `__init__` (module tree and parameter table for `nn.Module`), main method as a full function block, other methods by tier, lifecycle cell for stateful classes. Trivial config classes get the first three only.
8. **Pause after planning** in deep scope only: entry point, environment, notebooks and symbols, exclusions, then wait for "go".
9. **Playgrounds without widgets by default**: a `# ▶ change these` cell run with defaults plus 2–3 pre-run contrasting variations; `ipywidgets` only as an extra cell, because widget output is not saved.
10. **Paper mapping** with `--paper`: a final notebook with a notation table, executed equation-to-code parts, and a status for every item (implemented / differs / not found / code only / uncertain), each citing both the paper location and `path:line`; without both it is "uncertain". An existing `study-digest` digest is used to find equations, the PDF stays the source of truth. Core blocks carry a one-line paper back-link.
11. **Environment**: the repo's own venv if it imports, else a notebook venv at `<out>/.venv` from the declared dependencies with CPU torch; Jupyter is layered on with `uv run --with`, so nothing is installed into the repo's env. Ask before installs over ~1 GB; on failure stop and show the error, never loosen pins silently.
12. **Real models**: a tiny random-weight model with a "Mechanism only" banner by default; a real small model only if already in the Hugging Face cache, as an extra section. Never download.
13. **Pipeline**: planner (session model, `plan.json`) → environment → pause → parallel Sonnet writers, one per notebook, each executing its own notebook until clean → full rebuild + script checks → one independent reviewer (writes `coverage.md`) → one fix round → final build with quarantine. No second review.
14. **Files**: `codebase_understanding/` holds the `NN_*.ipynb`, `coverage.md`, `_setup.py` (repo on `sys.path`, CUDA hidden, seeds, print options, `SCRATCH` folder for anything the code saves); `.build/<run>/` holds the plan, jupytext sources, reports and review.
15. **Reviewer checks**: execution errors, asserts and `Source:` lines are script facts; the reviewer reads for truth against the code, original-first, completeness, tiny inputs, mechanism banners, padding and paper evidence.
16. **Failures**: a cell still failing after the fix round is commented out behind `⚠️ Not executed: <error>` by the build script's quarantine, and listed as ❌ in coverage. Never deleted, never faked.
17. **Deep scope on framework forks**: only what is reachable from the chosen entry point and config; framework plumbing is summarized; the authors' changes (from git history and method-named files and config keys) are promoted.
18. **Config-switch comparison** as a third standard block, for methods that differ only by a config value: the same original code on the same tiny input under each variant, differences side by side.
19. **Notebook size**: about 6 core blocks (20–30 minutes); header with what you'll understand, prerequisites and prev/next links; footer "What you now know" with three bullets.
20. **`00_overview`**: what the repo does, Mermaid execution flowchart, behaviour-changing config keys, notebook map, and a tiny end-to-end run if it takes under ~60 s on CPU.
21. **Notebooks are written as jupytext percent `.py`** and executed into `.ipynb` by `scripts/nb.py` (nbclient), which also prints compact outputs for agents (`show`) and checks sources (`check`).
22. **Language**: English.

## Choices made while building (revise after use)

- No hand-built prototype notebook first: the skill was built straight from the design, to be edited by the user and then tested on a real repo.
- `_setup.py` is copied once and never overwritten, so workarounds added to it survive re-runs. Writers put notebook-specific workarounds in their own notebook.
- Each run (deep, overview, each focus target) keeps its own `.build/<run>/` folder; the manifest of hashes is shared.
- The build sets `CUDA_VISIBLE_DEVICES=""` and `PYTHONDONTWRITEBYTECODE=1` so code falls back to CPU and no `__pycache__` appears in the repo.
- Opening the notebooks: `uv run --python <env python> --with jupyterlab jupyter lab codebase_understanding/`.

## Usage

```
/codebase-notebooks ~/research/refusal-geometry/ml-refusal-neurons
/codebase-notebooks ~/research/fed-attack/FedLoVA --paper "~/research/fed-attack/2026-FedLoVA - ….pdf"
/codebase-notebooks ~/research/fed-attack/FedLoVA aggregation
/codebase-notebooks ~/research/refusal-geometry/archive/refusal_direction --overview
```

## Deferred

- Test on a real repo: ml-refusal-neurons first (small), then FedLoVA (large framework fork, old pins needing Python 3.10).
- Whether to reuse an existing deep run's plan for a later focused run instead of re-planning.
- Evals.
