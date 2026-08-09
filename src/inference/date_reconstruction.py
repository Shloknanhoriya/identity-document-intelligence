import re
from typing import List, Dict, Optional


MONTHS = {
    "JAN": "JAN",
    "JANUARY": "JAN",
    "JANV": "JAN",
    "JANVIER": "JAN",

    "FEB": "FEB",
    "FEBRUARY": "FEB",
    "FEV": "FEB",
    "FÉV": "FEB",

    "MAR": "MAR",
    "MARCH": "MAR",
    "MARS": "MAR",

    "APR": "APR",
    "APRIL": "APR",
    "AVR": "APR",
    "AVRIL": "APR",

    "MAY": "MAY",
    "MAI": "MAY",

    "JUN": "JUN",
    "JUNE": "JUN",
    "JUIN": "JUN",

    "JUL": "JUL",
    "JULY": "JUL",
    "JUIL": "JUL",
    "JUILLET": "JUL",

    "AUG": "AUG",
    "AUGUST": "AUG",
    "AOUT": "AUG",
    "AOÛT": "AUG",

    "SEP": "SEP",
    "SEPT": "SEP",
    "SEPTEMBER": "SEP",
    "SEPTEMBRE": "SEP",

    "OCT": "OCT",
    "OCTOBER": "OCT",
    "OCTOBRE": "OCT",

    "NOV": "NOV",
    "NOVEMBER": "NOV",
    "NOVEMBRE": "NOV",

    "DEC": "DEC",
    "DECEMBER": "DEC",
    "DECEMBRE": "DEC",
    "DÉCEMBRE": "DEC",
}


def is_day(text: str) -> bool:
    return bool(
        re.fullmatch(r"\d{1,2}", text.strip())
    )


def is_year(text: str) -> bool:
    return bool(
        re.fullmatch(r"\d{4}", text.strip())
    )


def extract_month_year(text: str) -> Optional[tuple]:
    """
    Extract month + year from OCR text.

    Handles examples such as:

        AUG/AOUT 1996
        AUG 1996
        JANIJAN
    """

    upper = text.upper()

    detected_month = None

    for raw, normalized in MONTHS.items():
        if raw in upper:
            detected_month = normalized
            break

    if detected_month is None:
        return None

    year_match = re.search(r"\b(19\d{2}|20\d{2})\b", upper)

    year = year_match.group(1) if year_match else None

    return detected_month, year


def horizontal_distance(box1, box2):
    """
    Distance between the right edge of box1 and
    left edge of box2.
    """

    if box2[0] >= box1[2]:
        return box2[0] - box1[2]

    if box1[0] >= box2[2]:
        return box1[0] - box2[2]

    return 0


def same_horizontal_row(box1, box2):
    """
    Check whether two OCR boxes occupy approximately
    the same horizontal row.
    """

    center1 = (box1[1] + box1[3]) / 2
    center2 = (box2[1] + box2[3]) / 2

    height1 = box1[3] - box1[1]
    height2 = box2[3] - box2[1]

    tolerance = max(height1, height2) * 1.5

    return abs(center1 - center2) <= tolerance


def reconstruct_dates(
    words: List[str],
    boxes: List[List[int]],
) -> List[Dict[str, object]]:
    """
    Reconstruct all obvious date candidates from OCR.

    Supports:

        DAY + MONTH YEAR

    and:

        DAY + MONTH + YEAR

    Returns every candidate instead of choosing a field.
    Field assignment is handled later using document geometry.
    """

    if len(words) != len(boxes):
        raise ValueError(
            "words and boxes must have the same length"
        )

    results = []

    for day_index, day_word in enumerate(words):

        if not is_day(day_word):
            continue

        day_box = boxes[day_index]

        for month_index, month_word in enumerate(words):

            if day_index == month_index:
                continue

            month_info = extract_month_year(month_word)

            if month_info is None:
                continue

            month, embedded_year = month_info

            month_box = boxes[month_index]

            # Day and month must be on the same row.
            if not same_horizontal_row(
                day_box,
                month_box,
            ):
                continue

            distance = horizontal_distance(
                day_box,
                month_box,
            )

            # Avoid pairing unrelated columns.
            if distance > 180:
                continue

            year = embedded_year
            year_index = month_index

            # If year wasn't embedded in the month token,
            # find a nearby standalone year.
            if year is None:

                year_candidates = []

                for year_idx, year_word in enumerate(words):

                    if year_idx in {
                        day_index,
                        month_index,
                    }:
                        continue

                    if not is_year(year_word):
                        continue

                    year_box = boxes[year_idx]

                    if not same_horizontal_row(
                        month_box,
                        year_box,
                    ):
                        continue

                    year_distance = horizontal_distance(
                        month_box,
                        year_box,
                    )

                    if year_distance > 300:
                        continue

                    year_candidates.append(
                        (
                            year_distance,
                            year_idx,
                            year_word,
                        )
                    )

                if not year_candidates:
                    continue

                year_candidates.sort(
                    key=lambda x: x[0]
                )

                _, year_index, year = year_candidates[0]

            # Build combined bounding box.
            involved_boxes = [
                day_box,
                month_box,
                boxes[year_index],
            ]

            x1 = min(box[0] for box in involved_boxes)
            y1 = min(box[1] for box in involved_boxes)
            x2 = max(box[2] for box in involved_boxes)
            y2 = max(box[3] for box in involved_boxes)

            results.append({
                "text": f"{day_word} {month} {year}",
                "confidence": 0.90,
                "box": [x1, y1, x2, y2],
                "day_index": day_index,
                "month_index": month_index,
                "year_index": year_index,
                "source": "DateReconstruction",
            })

    return results