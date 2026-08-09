"""
Spatial key-value extraction from OCR words and bounding boxes.

The engine detects document field labels from OCR text and associates
each label with the most likely nearby value using spatial relationships
and lightweight value-type validation.

This module is intentionally independent of LayoutLMv3.
"""

import re
from difflib import SequenceMatcher
from typing import Dict, List, Optional, Tuple





# ---------------------------------------------------------------------
# 1. Canonical field labels
# ---------------------------------------------------------------------

FIELD_LABELS = {
    "NAME": [
        "name",
        "full name",
        "given name",
        "first name",
        "first names",
    ],
    "SURNAME": [
        "surname",
        "last name",
        "family name",
    ],
    "DOB": [
        "dob",
        "date of birth",
        "birth date",
    ],
    "GENDER": [
        "gender",
        "sex",
    ],
    "NATIONALITY": [
        "nationality",
    ],
    "PASSPORT_NUMBER": [
        "passport no",
        "passport number",
        "passport no.",
        "document number",
        "document no",
        "id number",
    ],
    "ISSUE_DATE": [
        "date of issue",
        "issue date",
        "date issued",
    ],
    "EXPIRY_DATE": [
        "date of expiry",
        "expiry date",
        "expiration date",
    ],
    "BIRTH_PLACE": [
        "place of birth",
        "birth place",
    ],
    "PLACE_OF_ISSUE": [
        "place of issue",
        "issuing place",
    ],
    "ISSUING_AUTHORITY": [
        "issuing authority",
        "issuing office",
        "authority",
    ],
    "ADDRESS": [
        "address",
    ],
}


# ---------------------------------------------------------------------
# 2. Text normalization
# ---------------------------------------------------------------------

def normalize_label(text: str) -> str:
    """
    Normalize OCR text before comparing it with known field labels.
    """

    text = text.lower()

    # Common OCR substitutions.
    replacements = {
        "0": "o",
        "1": "i",
        "5": "s",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    # Remove punctuation.
    text = re.sub(r"[^a-z\s]", " ", text)

    # Collapse whitespace.
    text = re.sub(r"\s+", " ", text).strip()

    return text


def similarity(a: str, b: str) -> float:
    """
    Return normalized string similarity in [0, 1].
    """

    return SequenceMatcher(
        None,
        normalize_label(a),
        normalize_label(b),
    ).ratio()


# ---------------------------------------------------------------------
# 3. Label detection
# ---------------------------------------------------------------------

def detect_field_label(
    text: str,
    threshold: float = 0.60,
) -> Optional[Tuple[str, float]]:
    """
    Detect a document field label from noisy OCR text.

    OCR labels can contain:
    - spelling mistakes
    - bilingual text
    - slash-separated labels
    - extra words
    """

    normalized = normalize_label(text)

    if not normalized:
        return None
    # Very short OCR tokens such as "F", "P", "14", "2023"
    # are values or document metadata, not field labels.
    alpha_chars = re.sub(r"[^a-z]", "", normalized)

    if len(alpha_chars) < 2:
        return None

    # Split compound/bilingual labels.
    parts = [
        part.strip()
        for part in re.split(r"[/|]", normalized)
        if part.strip()
    ]

    candidates = [normalized] + parts

    best_field = None
    best_score = 0.0

    for field, labels in FIELD_LABELS.items():

        for known_label in labels:

            known_normalized = normalize_label(known_label)

            for candidate in candidates:

                # A standalone "passport" is a document header,
                # not the passport-number field.
                if (
                    field == "PASSPORT_NUMBER"
                    and candidate in {"passport", "passeport"}
                ):
                    continue

                # Full-string similarity.
                score = similarity(candidate, known_normalized)

                # Also compare individual words. This helps with
                # noisy OCR such as "Surame" -> "Surname".
                candidate_words = candidate.split()
                known_words = known_normalized.split()

                if candidate_words and known_words:
                    word_scores = []

                    for cw in candidate_words:
                        best_word_score = max(
                            similarity(cw, kw)
                            for kw in known_words
                        )
                        word_scores.append(best_word_score)

                    token_score = sum(word_scores) / len(word_scores)

                    score = max(score, token_score)

                if score > best_score:
                    best_score = score
                    best_field = field

    if best_score >= threshold:
        return best_field, round(best_score, 4)

    return None


# ---------------------------------------------------------------------
# 4. Bounding-box helpers
# ---------------------------------------------------------------------

def box_center(box: List[int]) -> Tuple[float, float]:
    x0, y0, x1, y1 = box

    return (
        (x0 + x1) / 2,
        (y0 + y1) / 2,
    )


def box_width(box: List[int]) -> float:
    return max(1, box[2] - box[0])


def box_height(box: List[int]) -> float:
    return max(1, box[3] - box[1])


def vertical_gap(
    label_box: List[int],
    value_box: List[int],
) -> float:
    """
    Vertical distance between two boxes.

    Returns 0 when their vertical ranges overlap.
    """

    if value_box[1] >= label_box[3]:
        return value_box[1] - label_box[3]

    if label_box[1] >= value_box[3]:
        return label_box[1] - value_box[3]

    return 0.0


def horizontal_gap(
    label_box: List[int],
    value_box: List[int],
) -> float:
    """
    Horizontal distance between two boxes.

    Returns 0 when their horizontal ranges overlap.
    """

    if value_box[0] >= label_box[2]:
        return value_box[0] - label_box[2]

    if label_box[0] >= value_box[2]:
        return label_box[0] - value_box[2]

    return 0.0


def same_row(
    label_box: List[int],
    value_box: List[int],
) -> bool:
    """
    Determine whether two boxes occupy approximately the same row.
    """

    label_center_y = box_center(label_box)[1]
    value_center_y = box_center(value_box)[1]

    tolerance = max(
        box_height(label_box),
        box_height(value_box),
    ) * 0.75

    return abs(label_center_y - value_center_y) <= tolerance


# ---------------------------------------------------------------------
# 5. Value validation
# ---------------------------------------------------------------------

def looks_like_date(text: str) -> bool:
    """
    Lightweight date detection.
    """

    text = text.upper()

    patterns = [
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
        r"\b\d{1,2}\s+[A-Z]{3,9}\s+\d{4}\b",
        r"\b[A-Z]{3,9}\s+\d{4}\b",
        r"\b\d{4}\b",
    ]

    return any(re.search(pattern, text) for pattern in patterns)


def looks_like_document_number(text: str) -> bool:
    """
    Lightweight document-number validation.

    Identity document numbers normally contain letters and/or digits.
    """

    cleaned = re.sub(r"[^A-Za-z0-9]", "", text)

    if len(cleaned) < 5:
        return False

    return any(c.isalpha() for c in cleaned) and any(
        c.isdigit() for c in cleaned
    )


def value_type_score(field: str, text: str) -> float:
    """
    Estimate whether an OCR value is compatible with the expected field.

    The score is intentionally simple and explainable.
    """

    text = text.strip()

    if not text:
        return 0.0

    upper = text.upper()

    # ---------------------------------------------------------
    # Date fields
    # ---------------------------------------------------------
    if field in {"DOB", "ISSUE_DATE", "EXPIRY_DATE"}:
        return 1.0 if looks_like_date(text) else 0.2

    # ---------------------------------------------------------
    # Passport / document number
    # ---------------------------------------------------------
    if field == "PASSPORT_NUMBER":
        return 1.0 if looks_like_document_number(text) else 0.2

    # ---------------------------------------------------------
    # Gender
    # ---------------------------------------------------------
    if field == "GENDER":
        return (
            1.0
            if upper in {"M", "F", "X", "MALE", "FEMALE"}
            else 0.0
        )

    # ---------------------------------------------------------
    # Text-based identity fields
    # ---------------------------------------------------------
    if field in {
        "NAME",
        "SURNAME",
        "NATIONALITY",
        "BIRTH_PLACE",
        "PLACE_OF_ISSUE",
        "ISSUING_AUTHORITY",
        "ADDRESS",
    }:
        # Reject values containing no alphabetic characters.
        if not re.search(r"[A-Za-z]", text):
            return 0.0

        # Strongly prefer alphabetic text.
        return 1.0

    # Default.
    return 0.5


# ---------------------------------------------------------------------
# 6. Candidate scoring
# ---------------------------------------------------------------------

def candidate_score(
    field: str,
    label_box: List[int],
    value_box: List[int],
    value_text: str,
) -> float:
    """
    Score a possible label -> value relationship.

    The score prioritizes:
      1. spatial alignment
      2. proximity to the label
      3. expected value type

    A value directly below a label is strongly preferred over a
    more distant candidate.
    """

    label_cx, label_cy = box_center(label_box)
    value_cx, value_cy = box_center(value_box)

    label_height = box_height(label_box)
    label_width = box_width(label_box)

    # ---------------------------------------------------------
    # Horizontal overlap
    # ---------------------------------------------------------

    overlap_width = max(
        0,
        min(label_box[2], value_box[2])
        - max(label_box[0], value_box[0]),
    )

    min_width = max(
        1,
        min(label_width, box_width(value_box)),
    )

    overlap_score = min(
        1.0,
        overlap_width / min_width,
    )

    # ---------------------------------------------------------
    # Vertical distance
    # ---------------------------------------------------------

    if value_box[1] >= label_box[3]:
        vertical_gap_value = value_box[1] - label_box[3]
    elif label_box[1] >= value_box[3]:
        vertical_gap_value = label_box[1] - value_box[3]
    else:
        vertical_gap_value = 0

    vertical_score = max(
        0.0,
        1.0 - (
            vertical_gap_value
            / (label_height * 4.0)
        ),
    )

    # ---------------------------------------------------------
    # Same-row relationship
    # ---------------------------------------------------------

    row_score = 1.0 if same_row(
        label_box,
        value_box,
    ) else 0.0

    # ---------------------------------------------------------
    # Value-type compatibility
    # ---------------------------------------------------------

    type_score = value_type_score(
        field,
        value_text,
    )

    # ---------------------------------------------------------
    # Directly-below relationship
    # ---------------------------------------------------------

    directly_below = (
        value_box[1] >= label_box[3]
        and overlap_width > 0
    )

    below_score = 1.0 if directly_below else 0.0

    # ---------------------------------------------------------
    # Final explainable score
    # ---------------------------------------------------------

    score = (
        0.35 * below_score
        + 0.25 * overlap_score
        + 0.20 * vertical_score
        + 0.10 * row_score
        + 0.10 * type_score
    )

    return score

# ---------------------------------------------------------------------

def merge_date_tokens(
    words: List[str],
    boxes: List[List[int]],
    selected_index: int,
    label_box: List[int],
) -> Tuple[str, List[int]]:
    """
    Merge OCR tokens belonging to the same date value.

    EasyOCR may split a date such as:

        14          2023

    into separate OCR words. For date fields we collect nearby
    numeric/month-like tokens on the same value row.
    """

    selected_box = boxes[selected_index]

    selected_cy = box_center(selected_box)[1]

    candidates = []

    for index, word in enumerate(words):

        if index == selected_index:
            continue

        box = boxes[index]

        # Must be on approximately the same row as the selected
        # date token.
        center_y = box_center(box)[1]

        if abs(center_y - selected_cy) > max(
            box_height(selected_box),
            box_height(box),
        ):
            continue

        # Only consider tokens reasonably close horizontally.
        if abs(box[0] - selected_box[2]) > 300:
            continue

        # Don't merge obvious field labels.
        detected = detect_field_label(word)

        if detected is not None:
            continue

        # Date-like token.
        if not (
            looks_like_date(word)
            or re.fullmatch(r"\d{1,4}", word.strip())
            or re.fullmatch(
                r"[A-Za-z]{3,9}",
                word.strip(),
            )
        ):
            continue

        candidates.append(
            (
                box[0],
                index,
                word,
                box,
            )
        )

    # Include the selected token.
    candidates.append(
        (
            selected_box[0],
            selected_index,
            words[selected_index],
            selected_box,
        )
    )

    # Left-to-right reading order.
    candidates.sort(key=lambda item: item[0])

    merged_words = [item[2] for item in candidates]

    x0 = min(item[3][0] for item in candidates)
    y0 = min(item[3][1] for item in candidates)
    x1 = max(item[3][2] for item in candidates)
    y1 = max(item[3][3] for item in candidates)

    return " ".join(merged_words), [x0, y0, x1, y1]
# 7. Main key-value extraction
# ---------------------------------------------------------------------

def extract_key_values(
    words: List[str],
    boxes: List[List[int]],
) -> List[Dict[str, object]]:
    """
    Extract field -> value relationships from OCR words and boxes.

    Returns a list such as:

        [
            {
                "label": "SURNAME",
                "text": "MARTIN",
                "confidence": 0.91,
                "source": "KeyValue",
            }
        ]
    """

    if len(words) != len(boxes):
        raise ValueError(
            "words and boxes must have the same length"
        )

    labels = []

    # -------------------------------------------------------------
    # Detect field labels
    # -------------------------------------------------------------

    for index, word in enumerate(words):
        detected = detect_field_label(word)

        if detected is not None:
            field, label_confidence = detected

            labels.append({
                "index": index,
                "field": field,
                "text": word,
                "box": boxes[index],
                "label_confidence": label_confidence,
            })

    results = []
    DATE_FIELDS = {
        "DOB",
        "ISSUE_DATE",
        "EXPIRY_DATE",
    }
    # -------------------------------------------------------------
    # Find the best value for every detected label
    # -------------------------------------------------------------

    for label in labels:
        if label["field"] in DATE_FIELDS:
            continue

        best_candidate = None
        best_score = 0.0
        best_below_gap = float("inf")

        for value_index, value_word in enumerate(words):

        # Never use the label itself as its own value.
            if value_index == label["index"]:
                continue

        # Never use another recognizable document label as a value.
            detected_value_label = detect_field_label(value_word)

            if (
                detected_value_label is not None
                and detected_value_label[1] >= 0.80
            ):
                continue

            value_box = boxes[value_index]

            if label["field"] == "NATIONALITY":

            # Nationality should be alphabetic text.
            # Never allow dates, standalone numbers, or month/year
            # tokens to compete with the actual nationality value.
                if looks_like_date(value_word):
                    continue

                if re.fullmatch(
                    r"\d+",
                    value_word.strip(),
                ):
                    continue

                if not re.search(
                    r"[A-Za-z]",
                    value_word,
                ):
                    continue


            elif label["field"] == "GENDER":

            # Gender is normally a short categorical value.
            # Do not allow long text or dates.
                normalized_gender = (
                    value_word.strip().upper()
                )

                if normalized_gender not in {
                    "M",
                    "F",
                    "X",
                    "MALE",
                    "FEMALE",
                    "01",
                    "02",
                }:
                    continue


            elif label["field"] == "ADDRESS":

            # An address should contain alphabetic text.
                if looks_like_date(value_word):
                    continue

                if not re.search(
                    r"[A-Za-z]",
                    value_word,
                ):
                    continue

            horizontal_overlap = not (
                value_box[2] < label["box"][0]
                or value_box[0] > label["box"][2]
            )

            same_row_candidate = (
                same_row(label["box"], value_box)
                and value_box[0] >= label["box"][2]
            )

            # The OCR boxes of a label and its value can overlap by a few
# pixels because EasyOCR's bounding boxes are not perfectly
# separated. We therefore allow a small vertical overlap, but
# still require the value center to be below the label center.

            label_center_y = box_center(label["box"])[1]
            value_center_y = box_center(value_box)[1]

            vertical_gap = value_box[1] - label["box"][3]

            below_candidate = (
                value_center_y > label_center_y
                and horizontal_overlap
                and vertical_gap >= -5
                and vertical_gap <= box_height(label["box"]) * 3
            )

            if not same_row_candidate and not below_candidate:
                continue

            score = candidate_score(
                label["field"],
                label["box"],
                value_box,
                value_word,
            )

            # Prefer values to the right of the label on the same row.
            # Strongly prefer a value directly below the label when the
# horizontal regions overlap. This is common in passport layouts.
            horizontal_overlap = not (
                value_box[2] < label["box"][0]
                or value_box[0] > label["box"][2]
            )

            directly_below = value_box[1] >= label["box"][3]

            if directly_below and horizontal_overlap:
                score += 0.35

# Prefer values to the right of the label when they are on the
# same row.
            if same_row(label["box"], value_box):

                if value_box[0] >= label["box"][2]:
                    score += 0.20

# Penalize candidates that are far away vertically.
            if value_box[1] > label["box"][3]:
                gap = value_box[1] - label["box"][3]

                if gap > box_height(label["box"]) * 4:
                    score -= 0.30

           # ---------------------------------------------------------
# Prefer a value that is immediately below the label.
#
# OCR boxes can overlap by a few pixels, so a small negative
# gap still represents a value directly underneath the label.
# ---------------------------------------------------------

            candidate_gap = value_box[1] - label["box"][3]

            is_directly_below = (
                horizontal_overlap
                and -5 <= candidate_gap <= box_height(label["box"]) * 3
                and box_center(value_box)[1] > box_center(label["box"])[1]
            )

            if is_directly_below:

    # A directly-below candidate wins over a candidate that is
    # farther down, regardless of small score differences.
                if (
                    not best_candidate
                    or best_below_gap > candidate_gap
                ):
                    best_score = score
                    best_below_gap = candidate_gap

                    best_candidate = {
                        "index": value_index,
                        "text": value_word,
                        "box": value_box,
                    }

            elif not best_candidate:

    # Fall back to the normal score for same-row candidates.
                if score > best_score:
                    best_score = score

                    best_candidate = {
                        "index": value_index,
                        "text": value_word,
                        "box": value_box,
                    }

        if best_candidate is None:
            continue

# Avoid very weak associations.
        if best_score < 0.35:
            continue

        final_text = best_candidate["text"]

# ---------------------------------------------------------
# Merge multi-token date values.
#
# EasyOCR can split a date such as:
#
#     14        2023
#
# into separate OCR tokens. For date fields, merge compatible
# tokens that belong to the same value row.
# ---------------------------------------------------------

        if label["field"] in {
            "DOB",
            "ISSUE_DATE",
            "EXPIRY_DATE",
        }:
            final_text, _ = merge_date_tokens(
                words,
                boxes,
                best_candidate["index"],
                label["box"],
            )

        results.append({
            "label": label["field"],
            "text": final_text,
            "confidence": round(
                min(0.99, best_score * label["label_confidence"]),
                4,
            ),
            "source": "KeyValue",
        })

    return results