"""
Unified schema definitions for Identity Document Intelligence.

Design rationale
-----------------
LayoutLMv3 is a token-classification model: it labels each OCR-detected word
with a BIO tag, it doesn't emit JSON directly. Every dataset we plug in
(FUNSD, CORD, later MIDV-500/2020) has its own label taxonomy. Rather than
writing per-dataset training code, we map every dataset's labels onto ONE
canonical field set below, and keep a per-dataset adapter (see
src/preprocessing/) that only has to do that mapping. This is what lets a
new document dataset be "added with minimal changes" — you write one small
adapter, not a new training loop.
"""

from dataclasses import dataclass, field
from enum import Enum


class DocumentType(str, Enum):
    PASSPORT = "Passport"
    FORM = "Form"          # FUNSD is generic forms, used for pretraining/warmup
    RECEIPT = "Receipt"    # CORD is receipts, used the same way
    UNKNOWN = "Unknown"


# Canonical field set the whole pipeline (model output, quality report,
# tampering report, API response) is built around. This is the CONTRACT
# every dataset adapter and every downstream module targets.
CANONICAL_FIELDS = [
    "document_type",
    "name",
    "dob",
    "document_number",
    "expiry",
    "address",
]

# BIO tagging scheme for LayoutLMv3 token classification.
# O = outside any field, B- = beginning of a field span, I- = inside a field span.
def build_label_list() -> list[str]:
    labels = ["O"]
    for f in CANONICAL_FIELDS:
        if f == "document_type":
            continue  # document_type is predicted as a separate classification head, not a span
        labels.append(f"B-{f.upper()}")
        labels.append(f"I-{f.upper()}")
    return labels


LABEL_LIST = build_label_list()
LABEL2ID = {label: i for i, label in enumerate(LABEL_LIST)}
ID2LABEL = {i: label for label, i in LABEL2ID.items()}


@dataclass
class DatasetSpec:
    """
    One entry per dataset the pipeline knows how to consume.
    `adapter_module` points to a preprocessing module exposing a single
    `load_and_map(split: str) -> datasets.Dataset` function that returns
    examples already in canonical form: {image, words, boxes, ner_tags}.
    """
    name: str
    hf_hub_id: str | None
    adapter_module: str
    document_type: DocumentType
    notes: str = ""


DATASET_REGISTRY: dict[str, DatasetSpec] = {
    "funsd": DatasetSpec(
        name="funsd",
        hf_hub_id="nielsr/funsd-layoutlmv3",
        adapter_module="src.preprocessing.funsd_adapter",
        document_type=DocumentType.FORM,
        notes="Generic form-understanding warmup set; teaches layout+text fusion before identity docs.",
    ),
    "cord": DatasetSpec(
        name="cord",
        hf_hub_id="naver-clova-ix/cord-v2",
        adapter_module="src.preprocessing.cord_adapter",
        document_type=DocumentType.RECEIPT,
        notes="Structured key-value receipt set; closer to identity-doc field extraction than FUNSD.",
    ),
    # Placeholder only — filled in once we add real identity documents.
    # Adding MIDV-500/2020 should require ONLY:
    #   1. a new DatasetSpec entry here
    #   2. a new adapter module implementing load_and_map()
    # No changes to src/training or src/models.
    "midv500": DatasetSpec(
        name="midv500",
        hf_hub_id=None,
        adapter_module="src.preprocessing.midv500_adapter",
        document_type=DocumentType.PASSPORT,
        notes="NOT YET IMPLEMENTED. Reserved slot for MIDV-500/2020 passport/ID scans.",
    ),
}
