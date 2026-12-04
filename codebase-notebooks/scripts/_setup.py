"""Shared setup for every notebook in this folder: `from _setup import *`.

Puts the repo on sys.path, hides CUDA so code falls back to CPU, seeds every RNG,
and makes printed tensors short. Workarounds that several notebooks need may be
added at the end, each marked `# workaround: <why>`.
"""
import os
import random
import sys
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""
sys.dont_write_bytecode = True

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SCRATCH = HERE / ".scratch"   # anything the original code saves goes here, never into the repo
SCRATCH.mkdir(exist_ok=True)
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))


def seed(n=0):
    random.seed(n)
    try:
        import numpy as np
        np.random.seed(n)
        np.set_printoptions(precision=3, suppress=True)
    except ImportError:
        pass
    try:
        import torch
        torch.manual_seed(n)
        torch.set_printoptions(precision=3, sci_mode=False)
    except ImportError:
        pass


seed(0)

__all__ = ["REPO", "SCRATCH", "seed"]
