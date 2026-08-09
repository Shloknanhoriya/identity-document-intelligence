from PIL import Image

from src.inference.inference import _run_ocr
from src.inference.key_value import extract_key_values


IMAGE_PATH = "datasets/canadian_passport.png"


image = Image.open(
    IMAGE_PATH
).convert("RGB")


words, boxes = _run_ocr(image)


print("\n===== KEY-VALUE EXTRACTION =====\n")


results = extract_key_values(
    words,
    boxes,
)


for result in results:

    print(
        f"{result['label']:<20} "
        f"-> {result['text']:<40} "
        f"| confidence={result['confidence']}"
    )


print(
    f"\nTotal KeyValue entities: {len(results)}"
)


print("\n===== RAW OCR WORDS =====\n")


for index, (word, box) in enumerate(
    zip(words, boxes)
):

    print(
        f"[{index:02d}] "
        f"{word!r:<40} "
        f"box={box}"
    )