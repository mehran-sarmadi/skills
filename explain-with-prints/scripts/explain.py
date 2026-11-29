"""Learning prints: turned on by --explain (or EXPLAIN=1), silent otherwise.

Every other file calls these helpers to say WHY a step happens and WHAT it
produced (shapes, key numbers). With the switch off they print nothing, so the
normal output of a run is unchanged.

    enable(on)               turn on from the CLI flag (EXPLAIN=1 also works, e.g. in notebooks)
    header(tag, title, why)  section banner, e.g. "=== [masks.py] Grad-CAM mask ==="
    say(msg)                 one indented line
    detail(msg)              one line, only while DETAIL is on (the first batch / epoch)
    once(key)                True the first time a key is seen: explain a function only once
    show_step(i, steps)      True for loop steps worth printing (all if <= 10, else every 25%)
    end_first_batch()        after this, only summary lines print
    t(x)                     "shape (..), range [lo, hi]" for a tensor / array
"""

import os

ON = os.environ.get("EXPLAIN") == "1"
DETAIL = True
_seen = set()


def enable(on):
    """Turn the learning prints on (or keep them on if EXPLAIN=1 is set)."""
    global ON
    ON = bool(on) or ON


def header(tag, title, why=None):
    """Print a section banner with the file it comes from, and its purpose."""
    if not ON:
        return
    print(f"\n=== [{tag}] {title} ===", flush=True)
    if why:
        print(f"    why: {why}", flush=True)


def say(msg):
    """Print one indented line."""
    if ON:
        print(f"    {msg}", flush=True)


def detail(msg):
    """Print one indented line, only during the first batch."""
    if ON and DETAIL:
        print(f"      {msg}", flush=True)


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
        print("    (first batch done: later batches print only a summary line)", flush=True)
    DETAIL = False


def t(x):
    """Short description of a tensor or array: shape and value range."""
    try:
        return f"shape {tuple(x.shape)}, range [{float(x.min()):.4g}, {float(x.max()):.4g}]"
    except Exception:
        return f"{type(x).__name__} of length {len(x)}" if hasattr(x, "__len__") else repr(x)
