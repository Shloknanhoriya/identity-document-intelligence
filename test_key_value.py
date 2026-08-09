from PIL import Image

from src.inference.inference import _run_ocr
from src.inference.key_value import extract_key_values


image_path = "datasets/canadian_passport.png"

image = Image.open(image_path).convert("RGB")

# Run the existing EasyOCR pipeline.
words, boxes = _run_ocr(image)

# Run the new Key-Value Engine.
results = extract_key_values(words, boxes)

print("\n===== KEY-VALUE OUTPUT =====\n")

for result in results:
    print(
        f"{result['label']:20} -> "
        f"{result['text']:30} | "
        f"confidence={result['confidence']:.4f} | "
        f"source={result['source']}"
    )

print("\n============================")
print(f"Total extracted pairs: {len(results)}")