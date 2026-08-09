from PIL import Image

from src.inference.inference import _run_ocr
from src.inference.key_value import detect_field_label


image = Image.open(
    "datasets/canadian_passport.png"
).convert("RGB")

words, boxes = _run_ocr(image)

print("\n===== LABEL DETECTION =====\n")

for word in words:
    result = detect_field_label(word)

    print(f"{word!r:45} -> {result}")

print("\n===========================\n")