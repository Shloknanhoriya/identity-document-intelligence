from PIL import Image

from src.inference.inference import _run_ocr
from src.inference.date_reconstruction import reconstruct_dates


image = Image.open(
    "datasets/canadian_passport.png"
).convert("RGB")

words, boxes = _run_ocr(image)

results = reconstruct_dates(
    words,
    boxes,
)

print("===== DATE RECONSTRUCTION =====")

for result in results:
    print(
        f"{result['text']:<20} "
        f"box={result['box']} "
        f"confidence={result['confidence']}"
    )