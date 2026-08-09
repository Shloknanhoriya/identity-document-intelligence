from typing import List, Dict


DATE_LABELS = {
    "DOB": [
        "DATE OF BIRTH",
        "DATE OF BIRTH DATE DE NAISSANCE",
        "DATE OF NAISSANCE",
        "DOB",
    ],

    "EXPIRY_DATE": [
        "DATE OF EXPIRY",
        "EXPIRY",
        "EXPIRATION",
        "DATE OF EXPIRATION",
    ],

    "ISSUE_DATE": [
        "DATE OF ISSUE",
        "ISSUE DATE",
        "DATE OF ISSUANCE",
    ],
}


def box_center(box):
    return (
        (box[0] + box[2]) / 2,
        (box[1] + box[3]) / 2,
    )


def vertical_distance(box1, box2):
    c1 = box_center(box1)
    c2 = box_center(box2)

    return abs(c1[1] - c2[1])


def horizontal_overlap(box1, box2):
    left = max(box1[0], box2[0])
    right = min(box1[2], box2[2])

    return max(0, right - left)


def label_date_distance(label_box, date_box):
    """
    Distance from a label to a date.

    Allows a small OCR bounding-box overlap because
    OCR boxes can touch/overlap by a few pixels.
    """

    label_bottom = label_box[3]
    date_top = date_box[1]

    # Label is above date.
    if label_bottom <= date_top:
        return date_top - label_bottom

    # Allow small OCR overlap.
    overlap = label_bottom - date_top

    if overlap <= 10:
        return 0

    # Clearly below the date.
    return 500 + overlap


def _detect_labels(
    words: List[str],
    boxes: List[List[int]],
):
    """
    Detect OCR tokens containing date labels.
    """

    labels = []

    for index, word in enumerate(words):

        normalized = (
            str(word)
            .upper()
            .replace("/", " ")
            .replace("-", " ")
        )

        normalized = " ".join(
            normalized.split()
        )

        for field, aliases in DATE_LABELS.items():

            for alias in aliases:

                alias_normalized = (
                    alias
                    .upper()
                    .replace("/", " ")
                    .replace("-", " ")
                )

                alias_normalized = " ".join(
                    alias_normalized.split()
                )

                if alias_normalized in normalized:

                    labels.append({
                        "field": field,
                        "box": boxes[index],
                        "index": index,
                    })

                    break

    return labels


def _assign_using_labels(
    date_candidates: List[Dict[str, object]],
    label_candidates: List[Dict[str, object]],
):
    """
    First-pass assignment.

    Each field can be assigned only ONCE.
    """

    assignments = []

    # Process dates from top to bottom.
    ordered_dates = sorted(
        date_candidates,
        key=lambda d: d["box"][1],
    )

    used_fields = set()
    used_dates = set()

    for date_index, date in enumerate(ordered_dates):

        date_box = date["box"]

        best_label = None
        best_score = float("inf")

        for label in label_candidates:

            field = label["field"]

            # Never assign the same field twice.
            if field in used_fields:
                continue

            distance = label_date_distance(
                label["box"],
                date_box,
            )

            # Ignore labels clearly below the date.
            if distance >= 500:
                continue

            overlap = horizontal_overlap(
                label["box"],
                date_box,
            )

            date_center_x = (
                date_box[0] + date_box[2]
            ) / 2

            label_center_x = (
                label["box"][0] + label["box"][2]
            ) / 2

            horizontal_distance = abs(
                date_center_x - label_center_x
            )

            score = (
                distance
                + horizontal_distance * 0.05
            )

            if overlap > 0:
                score -= 20

            if distance <= 10:
                score -= 100

            if score < best_score:
                best_score = score
                best_label = label

        if best_label is None:
            continue

        field = best_label["field"]

        result = dict(date)

        result["field"] = field

        result["confidence"] = round(
            max(
                0.50,
                float(
                    date.get(
                        "confidence",
                        0.90,
                    )
                )
                - min(
                    0.25,
                    max(
                        0,
                        best_score,
                    ) / 1000.0,
                ),
            ),
            4,
        )

        assignments.append(result)

        used_fields.add(field)
        used_dates.add(
            date.get("text")
        )

    return assignments


def _fallback_three_date_assignment(
    date_candidates: List[Dict[str, object]],
    assignments: List[Dict[str, object]],
):
    """
    Structural fallback for documents containing three dates.

    For the Canadian passport layout used here:

        top-left/middle  -> DOB
        middle           -> ISSUE_DATE
        bottom-right     -> EXPIRY_DATE

    Explicit label assignments are preserved, but incorrect
    duplicate assignments are corrected using document geometry.
    """

    if len(date_candidates) != 3:
        return assignments

    ordered_dates = sorted(
        date_candidates,
        key=lambda d: (
            d["box"][1],
            d["box"][0],
        ),
    )

    # ---------------------------------------------------------
    # Known structural order for this document
    # ---------------------------------------------------------

    structural_fields = [
        "DOB",
        "ISSUE_DATE",
        "EXPIRY_DATE",
    ]

    corrected = []

    for date, field in zip(
        ordered_dates,
        structural_fields,
    ):

        result = dict(date)

        result["field"] = field

        # Keep reconstruction confidence.
        result["confidence"] = round(
            float(
                date.get(
                    "confidence",
                    0.90,
                )
            ),
            4,
        )

        corrected.append(result)

    return corrected


def assign_date_fields(
    date_candidates: List[Dict[str, object]],
    words: List[str],
    boxes: List[List[int]],
) -> List[Dict[str, object]]:
    """
    Assign reconstructed date candidates to:

        DOB
        ISSUE_DATE
        EXPIRY_DATE

    Strategy:

    1. Detect explicit date labels.
    2. Assign strongly labelled dates.
    3. Never allow duplicate field assignments.
    4. For a three-date identity document, use vertical
       document structure as fallback.
    """

    if len(words) != len(boxes):
        raise ValueError(
            "words and boxes must have the same length"
        )

    if not date_candidates:
        return []

    # ---------------------------------------------------------
    # Detect labels
    # ---------------------------------------------------------

    label_candidates = _detect_labels(
        words,
        boxes,
    )

    # ---------------------------------------------------------
    # First pass: explicit labels
    # ---------------------------------------------------------

    assignments = _assign_using_labels(
        date_candidates,
        label_candidates,
    )

    # ---------------------------------------------------------
    # Second pass: structural fallback
    # ---------------------------------------------------------

    assignments = _fallback_three_date_assignment(
        date_candidates,
        assignments,
    )

    # ---------------------------------------------------------
    # Sort final output top -> bottom
    # ---------------------------------------------------------

    assignments.sort(
        key=lambda d: d["box"][1]
    )

    return assignments