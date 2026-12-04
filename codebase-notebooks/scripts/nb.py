#!/usr/bin/env python3
"""Build, inspect and check codebase-notebooks output.

Run inside the notebook environment, e.g.
  uv run --no-project --python <py> --with jupytext,nbclient,nbformat,ipykernel python nb.py <cmd> ...

Commands
  run SRC.py [SRC.py ...] --out DIR --repo REPO [--timeout S] [--quarantine]
      Execute jupytext percent-format sources into DIR/<stem>.ipynb (CPU only).
      A notebook the user has edited since we last wrote it is never overwritten:
      the result goes to <stem>.new.ipynb instead. With --quarantine, a failing
      cell is commented out behind a "Not executed" note (also in SRC) and the
      notebook re-runs until clean. Prints a JSON report, including whether any
      file in REPO changed during the run.
  show NB.ipynb [--max-chars N]
      Print every cell with its outputs, compactly.
  check --out DIR --repo REPO
      Verify every "**Source:** `path:LINE` · `qualname`" line points at the def/class
      of that name, and that every code cell was executed. Prints a JSON report.
"""
import argparse
import copy
import hashlib
import json
import os
import re
import sys
from pathlib import Path

MANIFEST = ".build/manifest"  # one <notebook>.sha256 per notebook, so parallel runs do not collide
NOTE = "> ⚠️ **Not executed:** "
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", ".mypy_cache", ".pytest_cache", "node_modules"}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def snapshot(repo, out):
    """(size, mtime) of every file in the repo outside the output dir."""
    snap = {}
    out = out.resolve()
    for root, dirs, files in os.walk(repo):
        rp = Path(root).resolve()
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and (rp / d).resolve() != out]
        for f in files:
            p = rp / f
            try:
                st = p.stat()
            except OSError:
                continue
            snap[str(p.relative_to(Path(repo).resolve()))] = (st.st_size, st.st_mtime_ns)
    return snap


def diff_snap(a, b):
    changed = [k for k in b if k in a and a[k] != b[k]]
    added = [k for k in b if k not in a]
    removed = [k for k in a if k not in b]
    return {"changed": changed, "added": added, "removed": removed}


def first_line(s):
    return (s or "").strip().splitlines()[0][:200] if (s or "").strip() else ""


def errors_of(nb):
    errs = []
    for i, c in enumerate(nb.cells):
        if c.cell_type != "code":
            continue
        for o in c.get("outputs", []):
            if o.get("output_type") == "error":
                errs.append({"cell": i, "error": f"{o.get('ename')}: {first_line(o.get('evalue'))}",
                             "source": first_line(c.source)})
    return errs


def quarantine(nb, cell_idx, msg):
    import nbformat
    c = nb.cells[cell_idx]
    c.source = "\n".join("# " + ln if ln.strip() else "#" for ln in c.source.splitlines())
    c.outputs = []
    note = nbformat.v4.new_markdown_cell(NOTE + msg)
    nb.cells.insert(cell_idx, note)


def execute(nb, cwd, timeout):
    from nbclient import NotebookClient
    client = NotebookClient(nb, timeout=timeout, kernel_name="python3", allow_errors=True,
                            resources={"metadata": {"path": str(cwd)}})
    client.execute()
    return nb


def cmd_run(a):
    import jupytext
    import nbformat
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    out = Path(a.out).resolve()
    repo = Path(a.repo).resolve()
    out.mkdir(parents=True, exist_ok=True)
    man = out / MANIFEST
    man.mkdir(parents=True, exist_ok=True)

    def recorded(name):
        f = man / f"{name}.sha256"
        return f.read_text().strip() if f.exists() else None

    before = snapshot(repo, out)
    report = []
    for src in a.src:
        src = Path(src).resolve()
        stem = src.stem
        nb = jupytext.read(src)
        nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
        quarantined = []
        for _ in range(50):
            for c in nb.cells:
                if c.cell_type == "code":
                    c.outputs, c.execution_count = [], None
            execute(nb, out, a.timeout)
            errs = errors_of(nb)
            if not errs or not a.quarantine:
                break
            e = errs[0]
            quarantine(nb, e["cell"], e["error"])
            quarantined.append(e)
        if quarantined:
            clean = copy.deepcopy(nb)
            for c in clean.cells:
                if c.cell_type == "code":
                    c.outputs, c.execution_count = [], None
            src.write_text(jupytext.writes(clean, fmt="py:percent"))
        dest = out / f"{stem}.ipynb"
        if dest.exists() and recorded(dest.name) != sha(dest):
            dest = out / f"{stem}.new.ipynb"
        nbformat.write(nb, dest)
        (man / f"{dest.name}.sha256").write_text(sha(dest))
        report.append({"notebook": dest.name, "errors": errors_of(nb), "quarantined": quarantined,
                       "code_cells": sum(c.cell_type == "code" for c in nb.cells)})
    repo_diff = diff_snap(before, snapshot(repo, out))
    print(json.dumps({"notebooks": report,
                      "repo_unchanged": not any(repo_diff.values()), "repo_diff": repo_diff}, indent=1))


def cmd_show(a):
    import nbformat
    nb = nbformat.read(a.nb, 4)
    for i, c in enumerate(nb.cells):
        print(f"──── [{i}] {c.cell_type}" + (f" (exec {c.get('execution_count')})" if c.cell_type == "code" else ""))
        print(c.source)
        for o in c.get("outputs", []):
            t = o.get("output_type")
            if t == "stream":
                txt = o.get("text", "")
            elif t in ("execute_result", "display_data"):
                d = o.get("data", {})
                txt = d.get("text/plain", "") or ("[image]" if any(k.startswith("image/") for k in d) else str(list(d)))
            elif t == "error":
                txt = f"{o.get('ename')}: {o.get('evalue')}"
            else:
                txt = ""
            if len(txt) > a.max_chars:
                txt = txt[:a.max_chars] + f"\n… [{len(txt) - a.max_chars} more chars]"
            print(f"  ⟶ {t}:\n" + "\n".join("    " + ln for ln in txt.rstrip().splitlines()))


SOURCE_RE = re.compile(r"\*\*Source:\*\*\s*`([^`]+?\.py):(\d+)`\s*·\s*`([^`]+)`")


def cmd_check(a):
    import nbformat
    out, repo = Path(a.out).resolve(), Path(a.repo).resolve()
    res = {"bad_sources": [], "unexecuted_cells": [], "sources_ok": 0, "asserts_executed": 0}
    for p in sorted(out.glob("*.ipynb")):
        nb = nbformat.read(p, 4)
        for i, c in enumerate(nb.cells):
            if c.cell_type == "markdown":
                for path, line, qual in SOURCE_RE.findall(c.source):
                    f = repo / path
                    name = qual.split(".")[-1].rstrip("()")
                    problem = None
                    if not f.is_file():
                        problem = "file not found"
                    else:
                        lines = f.read_text(errors="replace").splitlines()
                        n = int(line)
                        k = n - 1  # the cited line may be a decorator: skip decorators to the def
                        while 0 <= k < len(lines) - 1 and lines[k].lstrip().startswith("@"):
                            k += 1
                        if n < 1 or n > len(lines):
                            problem = f"line {n} beyond end ({len(lines)} lines)"
                        elif not re.search(rf"\b(def|class)\s+{re.escape(name)}\b", lines[k]):
                            hits = [k + 1 for k, w in enumerate(lines)
                                    if re.search(rf"\b(def|class)\s+{re.escape(name)}\b", w)]
                            problem = f"no def/class {name} at line {n}; found at {hits or 'nowhere'}"
                    if problem:
                        res["bad_sources"].append({"notebook": p.name, "cell": i,
                                                   "source": f"{path}:{line} {qual}", "problem": problem})
                    else:
                        res["sources_ok"] += 1
            elif c.cell_type == "code" and c.source.strip():
                commented = all(ln.startswith("#") or not ln.strip() for ln in c.source.splitlines())
                if c.get("execution_count") is None and not commented:
                    res["unexecuted_cells"].append({"notebook": p.name, "cell": i})
                if "assert" in c.source and not any(o.get("output_type") == "error" for o in c.get("outputs", [])) \
                        and c.get("execution_count") is not None:
                    res["asserts_executed"] += 1
    print(json.dumps(res, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("src", nargs="+")
    r.add_argument("--out", required=True)
    r.add_argument("--repo", required=True)
    r.add_argument("--timeout", type=int, default=600)
    r.add_argument("--quarantine", action="store_true")
    s = sub.add_parser("show")
    s.add_argument("nb")
    s.add_argument("--max-chars", type=int, default=1500)
    c = sub.add_parser("check")
    c.add_argument("--out", required=True)
    c.add_argument("--repo", required=True)
    a = ap.parse_args()
    {"run": cmd_run, "show": cmd_show, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
