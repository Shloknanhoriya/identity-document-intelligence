from PIL import Image

from src.inference.inference import _run_ocr
from src.inference.date_reconstruction import reconstruct_dates
from src.inference.date_assignment import assign_date_fields


IMAGE_PATH = "datasets/canadian_passport.png"


image = Image.open(
    IMAGE_PATH
).convert("RGB")


# =========================================================
# OCR
# =========================================================

words, boxes = _run_ocr(image)


# =========================================================
# Reconstruct dates
# =========================================================

date_candidates = reconstruct_dates(
    words,
    boxes,
)


print("\n===== RECONSTRUCTED DATES =====")

for candidate in date_candidates:

    print(
        f"{candidate['text']:<20} "
        f"box={candidate['box']} "
        f"confidence={candidate['confidence']}"
    )

print(
    f"Total candidates: {len(date_candidates)}"
)


# =========================================================
# Assign date fields
# =========================================================

assigned_dates = assign_date_fields(
    date_candidates,
    words,
    boxes,
)


print("\n===== DATE ASSIGNMENT =====")

for result in assigned_dates:

    print(
        f"{result['field']:<15} -> "
        f"{result['text']:<20} | "
        f"confidence={result['confidence']}"
    )

print("===========================")

print(
    f"Total assigned dates: {len(assigned_dates)}"
)