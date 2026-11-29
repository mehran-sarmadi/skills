"""Learning prints: turned on by --explain (or EXPLAIN=1), silent otherwise.

Every other file calls these helpers to say WHY a step happens and WHAT it
produced (shapes, key numbers). With the switch off they print nothing, so the
normal output of a run is unchanged.

Output layout:

    ━━ [3] utils.py · loading CIFAR-10 ━━━━━━━━━━   stage   header(tag, title, why)
       why: the test images are what we attack
       │ sizes: train 500, val 200, test 1000          line    say(msg)
       ├─▸ gradcam.py · grad_cam                       call    sub(tag, title, why)
       │     why: where does the network look?
       │     hooks caught A (5, 256, 8, 8)             detail  detail(msg)
    ━━ done in 3.2 s ━━                                end     printed automatically

    enable(on)               turn on from the CLI flag; also hides library noise
    plan(steps)              print the run map, e.g. plan(["args", "data", "model"])
    header(tag, title, why)  numbered stage banner
    sub(tag, title, why)     a function called inside the current stage
    say(msg)                 one line of the current stage
    detail(msg)              one indented line, only while DETAIL is on (the first batch)
    once(key)                True the first time a key is seen: explain a function only once
    show_step(i, steps)      True for loop steps worth printing (all if <= 10, else every 25%)
    end_first_batch()        after this, only summary lines print
    wrote(path, what)        note an output file; all are listed at the end
    quiet()                  context manager: hide stdout of noisy library calls
    t(x)                     "shape (..), range [lo, hi]" for a tensor / array
"""

import atexit
import contextlib
import io
import os
import sys
import time
import warnings

ON = False
DETAIL = True
_seen = set()
_stage = 0
_files = []
_start = time.time()

_COLOR = sys.stdout.isatty() and "NO_COLOR" not in os.environ
_BOLD, _DIM, _CYAN, _GREEN, _RESET = (
    ("\033[1m", "\033[2m", "\033[36m", "\033[32m", "\033[0m") if _COLOR else ("",) * 5
)
_WIDTH = 78


def _out(text):
    print(text, flush=True)


def enable(on):
    """Turn the learning prints on (or keep them on if EXPLAIN=1 is set)."""
    global ON
    ON = bool(on) or ON
    if ON:
        # Library warnings (e.g. torch.load's FutureWarning) would break up the story.
        warnings.filterwarnings("ignore", category=FutureWarning)
        atexit.register(_finish)


if os.environ.get("EXPLAIN") == "1":
    enable(True)


def plan(steps):
    """Print the map of the run: the stages in the order they will come."""
    if ON:
        _out(f"   │ {_BOLD}run plan:{_RESET} " + "  →  ".join(steps))


def header(tag, title, why=None):
    """Print a numbered stage banner with the file it comes from, and its purpose."""
    global _stage
    if not ON:
        return
    _stage += 1
    text = f"━━ [{_stage}] {tag} · {title} "
    _out(f"\n{_BOLD}{_CYAN}{text}{'━' * max(_WIDTH - len(text), 3)}{_RESET}")
    if why:
        _out(f"   {_DIM}why: {why}{_RESET}")


def sub(tag, title, why=None):
    """Print the start of a function called inside the current stage."""
    if not ON:
        return
    _out(f"   ├─▸ {_BOLD}{tag} · {title}{_RESET}")
    if why:
        _out(f"   │     {_DIM}why: {why}{_RESET}")


def say(msg):
    """Print one line of the current stage."""
    if ON:
        _out(f"   │ {msg}")


def detail(msg):
    """Print one indented line, only during the first batch."""
    if ON and DETAIL:
        _out(f"   │     {msg}")


def once(key):
    """Return True the first time `key` is seen (and the prints are on)."""
    if not ON or key in _seen:
        return False
    _seen.add(key)
    return True


def show_step(i, steps):
    """Return True for the loop steps to print: all up to 10 steps, else every 25% and the last."""
    if not (ON and DETAIL):
        return False
    return steps <= 10 or i % max(steps // 4, 1) == 0 or i == steps - 1


def end_first_batch():
    """After the first batch, keep only the summary lines."""
    global DETAIL
    if ON and DETAIL:
        _out(f"   │ {_DIM}(first batch done: later batches print only a summary line){_RESET}")
    DETAIL = False


def wrote(path, what=""):
    """Remember an output file; the list is printed at the end of the run."""
    if not ON:
        return
    for i, (p, w) in enumerate(_files):
        if p == path:  # same file noted twice: keep the more specific description
            _files[i] = (p, what if len(what) > len(w) else w)
            return
    _files.append((path, what))


def quiet():
    """Hide the stdout of a noisy call (e.g. dataset download messages) when on."""
    return contextlib.redirect_stdout(io.StringIO()) if ON else contextlib.nullcontext()


def _finish():
    """End block: run time and every file written."""
    text = f"━━ done in {time.time() - _start:.1f} s "
    _out(f"\n{_BOLD}{_GREEN}{text}{'━' * (_WIDTH - len(text))}{_RESET}")
    for path, what in _files:
        _out(f"   wrote {path}" + (f"  ({what})" if what else ""))


def t(x):
    """Short description of a tensor or array: shape and value range."""
    try:
        return f"shape {tuple(x.shape)}, range [{float(x.min()):.4g}, {float(x.max()):.4g}]"
    except Exception:
        return f"{type(x).__name__} of length {len(x)}" if hasattr(x, "__len__") else repr(x)
