"""
CORD adapter.

CORD is a receipt-understanding dataset with real key-value structure
(menu.nm, total.total_price, etc.) which is architecturally much closer to
identity-document field extraction than FUNSD's generic form tags: both are
"structured document -> named fields" problems. Eventually we'll map CORD's
menu/total groups onto our canonical B-/I- scheme purely to give the model
practice on real structured key-value extraction before we introduce actual
ID-document labels via MIDV-500/2020.

Milestone 1 scope note
-----------------------
This adapter deliberately does NOT call `Dataset.map()`. `.map()` forces
every example — including the PIL image column — through a serialize/
deserialize round trip via Arrow, which is expensive and is what made the
notebook appear to hang at "Map: 100%" for no visible reason. Milestone 1
only needs to confirm the dataset loads and that a sample looks sane; there
is no transformation to apply yet, since BIO alignment, OCR-box extraction,
and ground-truth parsing are all Milestone 2 work. So `load_and_map()` here
just loads and returns the raw HF dataset untouched — inspect a sample by
indexing into it directly (`ds[0]`), which reads that one row lazily rather
than materializing the whole set.
"""

from datasets import load_dataset, Dataset

from src.preprocessing.base_adapter import BaseDatasetAdapter


class CORDAdapter(BaseDatasetAdapter):
    dataset_name = "cord"

    def load_and_map(self, split: str) -> Dataset:
        hf_split = {"train": "train", "validation": "validation", "test": "test"}[split]
        # No .map() call here on purpose — see module docstring. Milestone 1
        # only verifies the dataset loads; Milestone 2 adds the real
        # BIO-conversion/OCR-alignment transform.
        return load_dataset("naver-clova-ix/cord-v2", split=hf_split)


def load_and_map(split: str) -> Dataset:
    return CORDAdapter().load_and_map(split)
