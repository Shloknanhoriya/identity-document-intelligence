from PIL import Image

from src.inference.inference import _run_ocr
from src.inference.key_value import (
    box_center,
    detect_field_label,
    candidate_score,
    same_row,
)


image = Image.open(
    "datasets/canadian_passport.png"
).convert("RGB")

words, boxes = _run_ocr(image)

print("\n===== CANDIDATE SCORES =====\n")

for label_index, label_word in enumerate(words):

    detected = detect_field_label(label_word)

    if detected is None:
        continue

    field, label_confidence = detected
    label_box = boxes[label_index]

    print(
        f"\nLABEL: {label_word!r}"
        f" -> {field}"
    )
    print(f"BOX: {label_box}")

    candidates = []

    for value_index, value_word in enumerate(words):

        if value_index == label_index:
            continue

        # Don't use another recognized label as a value.
        if detect_field_label(value_word) is not None:
            continue

        value_box = boxes[value_index]

        horizontal_overlap = not (
            value_box[2] < label_box[0]
            or value_box[0] > label_box[2]
        )

        same_row_candidate = (
            same_row(label_box, value_box)
            and value_box[0] >= label_box[2]
        )

        label_center_y = box_center(label_box)[1]
        value_center_y = box_center(value_box)[1]

        vertical_gap = value_box[1] - label_box[3]

        below_candidate = (
            value_center_y > label_center_y
            and horizontal_overlap
            and vertical_gap >= -5
            and vertical_gap <= (
                max(
                    1,
                    label_box[3] - label_box[1],
                ) * 3
            )
        )

        if not same_row_candidate and not below_candidate:
            continue

        score = candidate_score(
            field,
            label_box,
            value_box,
            value_word,
        )

        candidates.append(
            (
                score,
                value_word,
                value_box,
            )
        )

    candidates.sort(reverse=True)

    for score, value_word, value_box in candidates[:8]:
        print(
            f"  {score:.4f} | "
            f"{value_word!r:35} | "
            f"{value_box}"
        )

print("\n============================\n")