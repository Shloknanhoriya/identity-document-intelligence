from PIL import Image

from src.inference.inference import _run_ocr


image_path = "datasets/canadian_passport.png"

image = Image.open(image_path).convert("RGB")

words, boxes = _run_ocr(image)

print("\n===== OCR OUTPUT =====\n")

for i, (word, box) in enumerate(zip(words, boxes)):
    print(f"{i:03d} | {word!r:30} | bbox={box}")

print("\n======================")
print(f"Total OCR words: {len(words)}")