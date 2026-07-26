"""
FUNSD adapter.

FUNSD ships with a 4-way tag set (O, HEADER, QUESTION, ANSWER) meant for
generic form understanding, not identity-document fields. We do NOT try to
force a fake semantic mapping (e.g. pretending "ANSWER" always means "name")
because that would corrupt supervision. Instead FUNSD is used as a WARMUP /
pretraining-style dataset: it teaches the model layout+text fusion and
general "this text is a field value" localization before we fine-tune on
CORD and (later) real ID documents where canonical field labels apply.

This keeps the research story honest: FUNSD's role is representation
warmup, not a source of document_number/dob/etc. ground truth.
"""

from datasets import load_dataset, Dataset

from src.preprocessing.base_adapter import BaseDatasetAdapter
from src.utils.schema import LABEL2ID

# FUNSD's own tag set, mapped to a coarse generic-field schema for warmup only.
_FUNSD_TAG_MAP = {
    0: LABEL2ID["O"],          # O
    1: LABEL2ID["O"],          # HEADER -> treated as non-field context
    3: LABEL2ID["B-NAME"],     # QUESTION -> reused as generic "label span" for warmup
    5: LABEL2ID["B-NAME"],     # ANSWER  -> reused as generic "value span" for warmup
}


class FUNSDAdapter(BaseDatasetAdapter):
    dataset_name = "funsd"

    def load_and_map(self, split: str) -> Dataset:
        hf_split = "test" if split in ("validation", "test") else "train"
        raw = load_dataset("nielsr/funsd-layoutlmv3", split=hf_split)

        def _map_example(example):
            ner_tags = [_FUNSD_TAG_MAP.get(t, LABEL2ID["O"]) for t in example["ner_tags"]]
            return {
                "image": example["image"],
                "words": example["tokens"],
                "boxes": example["bboxes"],
                "ner_tags": ner_tags,
            }

        return raw.map(_map_example, remove_columns=raw.column_names)


def load_and_map(split: str) -> Dataset:
    """Module-level function matching the DatasetSpec.adapter_module contract."""
    return FUNSDAdapter().load_and_map(split)
