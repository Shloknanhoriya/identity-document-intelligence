"""
Small generic helpers shared across the training pipeline. Nothing here is
specific to FUNSD, CORD, or LayoutLMv3 — keep it that way so it's still
reusable once the Donut comparison (Experiment 1) is added.
"""

import os
import random

import numpy as np
import torch


def set_seed(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def get_device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def save_checkpoint(model, processor, output_dir: str) -> None:
    """
    Save both the model and its processor to the same directory, so the
    checkpoint is self-contained and loadable later with just `output_dir`
    (no need to remember which base checkpoint the processor came from).
    """
    os.makedirs(output_dir, exist_ok=True)
    model.save_pretrained(output_dir)
    processor.save_pretrained(output_dir)


class AverageMeter:
    """
    Tracks a running average of a scalar (e.g. batch loss) without keeping
    every individual value in memory — used to display a smoothed loss in
    the tqdm progress bar during training.
    """

    def __init__(self):
        self.reset()

    def reset(self):
        self.sum = 0.0
        self.count = 0

    def update(self, value: float, n: int = 1):
        self.sum += value * n
        self.count += n

    @property
    def avg(self) -> float:
        return self.sum / self.count if self.count else 0.0
