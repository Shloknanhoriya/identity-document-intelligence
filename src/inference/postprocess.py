"""
Reusable post-processing helpers for the inference pipeline.

Every function here is a pure function of plain Python values (lists,
strings, floats) with no dependency on torch, the model, or the processor —
that's deliberate: it means each step (BIO decoding, entity merging,
confidence scoring, de-duplication, JSON conversion) can be tested on its
own with hand-written label lists, independent of any real model or image.
"""
from collections import defaultdict
import re
from typing import Dict, List, Tuple



def parse_bio_spans(labels: List[str]) -> List[Tuple[int, int, str]]:
    """Decode a sequence of BIO labels into entity span boundaries.

    Args:
        labels: BIO labels in sequence order, e.g. ["O", "B-NAME", "I-NAME", "O"].
            "O" (and empty/None entries) mean "outside any entity".

    Returns:
        A list of (start_index, end_index_exclusive, field_type) tuples,
        one per contiguous entity span, where indices refer to positions in
        `labels`. `field_type` has its "B-"/"I-" prefix stripped (e.g. "NAME").
    """
    spans: List[Tuple[int, int, str]] = []
    start = -1
    current_type = ""

    def close_span(end_index: int) -> None:
        nonlocal start, current_type
        if start != -1:
            spans.append((start, end_index, current_type))
        start = -1
        current_type = ""

    for i, label in enumerate(labels):
        if not label or label == "O":
            close_span(i)
            continue

        prefix, _, field_type = label.partition("-")

        # A "B-" always starts a fresh span. An "I-" tag whose type doesn't
        # match the currently open span (e.g. an orphan "I-" with no
        # preceding "B-", or a type change without a new "B-") is handled
        # defensively the same way — as the start of a new span — rather
        # than silently merging mismatched types or dropping the label.
        if prefix == "B" or field_type != current_type:
            close_span(i)
            start = i
            current_type = field_type
        # else: prefix == "I" and field_type == current_type -> extend current span, no action needed

    close_span(len(labels))
    return spans


def compute_confidence(scores: List[float]) -> float:
    """Aggregate per-word confidence scores for one entity into a single score.

    Args:
        scores: model confidence (softmax probability of the predicted
            label) for each word inside one entity span.

    Returns:
        The mean of `scores`, or 0.0 if `scores` is empty. Mean rewards an
        entity where every word was predicted confidently over one with a
        single confident word and uncertain neighbors — a simple,
        explainable choice; min() is a reasonable, more conservative
        alternative if a worst-case score is preferred instead.
    """
    if not scores:
        return 0.0
    return sum(scores) / len(scores)


def merge_entities(
    words: List[str],
    labels: List[str],
    scores: List[float],
) -> List[Dict[str, object]]:
    """Merge word-level BIO labels and confidence scores into entity dicts.

    Args:
        words: words in reading order.
        labels: predicted BIO label per word, same length/order as `words`.
        scores: model confidence per word, same length/order as `words`.

    Returns:
        A list of {"type": str, "text": str, "confidence": float} dicts,
        one per contiguous span found by `parse_bio_spans`.
    """
    spans = parse_bio_spans(labels)
    entities: List[Dict[str, object]] = []

    for start, end, field_type in spans:
        span_words = words[start:end]
        span_scores = scores[start:end]
        entities.append({
            "type": field_type,
            "text": " ".join(span_words),
            "confidence": compute_confidence(span_scores),
        })

    return entities


def deduplicate_entities(entities: List[Dict[str, object]]) -> List[Dict[str, object]]:
    """Remove duplicate entities, keeping the highest-confidence copy.

    Args:
        entities: entity dicts as returned by `merge_entities`.

    Returns:
        Entities with duplicates removed. Two entities are considered
        duplicates if they share the same `type` and the same `text`
        (case-insensitive, whitespace-trimmed). Order of first occurrence
        is preserved for the surviving entities.
    """
    best_by_key: Dict[Tuple[str, str], Dict[str, object]] = {}
    order: List[Tuple[str, str]] = []

    for entity in entities:
        if not is_valid_entity(entity):
            continue
        key = (entity["type"], str(entity["text"]).strip().lower())
        if key not in best_by_key:
            best_by_key[key] = entity
            order.append(key)
        elif entity["confidence"] > best_by_key[key]["confidence"]:
            best_by_key[key] = entity

    return [best_by_key[key] for key in order]


# Canonical schema field -> output JSON key. Only fields the model was
# actually trained to predict as BIO spans (see src/utils/schema.py) are
# listed here; "document_type" is intentionally excluded since the schema
# treats it as a separate classification head, not a span, and that head
# isn't implemented yet.
FIELD_TO_OUTPUT_KEY: Dict[str, str] = {
    "NAME": "name",
    "SURNAME": "surname",

    "PASSPORT_NUMBER": "passport_number",
    "PERSONAL_NUMBER": "passport_number",
    "DOCUMENT_NUMBER": "document_number",

    "DOB": "date_of_birth",

    "ISSUE_DATE": "issue_date",

    "EXPIRY_DATE": "expiry_date",
    "EXPIRY": "expiry_date",

    "NATIONALITY": "nationality",

    "GENDER": "gender",

    "BIRTH_PLACE": "birth_place",

    "PLACE_OF_ISSUE": "place_of_issue",
    "ISSUING_AUTHORITY": "issuing_authority",

    "ADDRESS": "address",
}
HEADER_WORDS = {
    "passport",
    "passeport",
    "surname",
    "name",
    "first",
    "given",
    "nationality",
    "sex",
    "gender",
    "birth",
    "date",
    "issue",
    "authority",
    "type",
    "document",
    "holder",
}
def is_valid_entity(entity):
    text = entity["text"].strip()

    if len(text) <= 1:
        return False

    lower = text.lower()

    # Remove obvious headers
    for word in HEADER_WORDS:
        if lower == word:
            return False

    # Remove labels like "Surname/Nom"
    if "/" in lower and len(lower) < 30:
        return False

    return True

def entities_to_json(entities):
    """
    Keep only the highest-confidence prediction for each field.
    """

    result = {}

    for entity in entities:

        field = FIELD_TO_OUTPUT_KEY.get(
            str(entity["type"]),
            str(entity["type"]).lower()
        )

        confidence = float(entity["confidence"])

        if (
            field not in result
            or confidence > result[field]["confidence"]
        ):
            result[field] = {
                "text": entity["text"],
                "confidence": round(confidence, 4),
            }

    return result