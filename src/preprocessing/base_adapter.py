"""
Base contract for dataset adapters.

Every adapter converts a raw HF dataset (or local files, for MIDV) into a
common in-memory representation LayoutLMv3's processor expects:

    {
        "image": PIL.Image,
        "words": list[str],
        "boxes": list[list[int]],   # normalized 0-1000 [x0, y0, x1, y1]
        "ner_tags": list[int],      # indices into LABEL_LIST from schema.py
    }

Keeping this the single point of contact means src/training never imports
anything dataset-specific.
"""

from abc import ABC, abstractmethod
from typing import Any


class BaseDatasetAdapter(ABC):
    """Subclass this and implement load_and_map() for each new dataset."""

    dataset_name: str = "unset"

    @abstractmethod
    def load_and_map(self, split: str) -> Any:
        """
        Args:
            split: "train", "validation", or "test"

        Returns:
            A `datasets.Dataset` (or any list-like of the dict schema above).
        """
        raise NotImplementedError

    def normalize_bbox(self, box: list[float], width: int, height: int) -> list[int]:
        """LayoutLMv3 expects bounding boxes normalized to a 0-1000 grid."""
        return [
            int(1000 * (box[0] / width)),
            int(1000 * (box[1] / height)),
            int(1000 * (box[2] / width)),
            int(1000 * (box[3] / height)),
        ]
