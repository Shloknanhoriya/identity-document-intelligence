"""
Inference pipeline for the fine-tuned LayoutLMv3 identity-document model.

At training time, words and boxes came directly from the FUNSD dataset
(apply_ocr=False in the processor). At inference time, an arbitrary new
document image has no ground-truth words/boxes — an OCR engine (EasyOCR)
is what actually produces them here, which is the one new dependency this
module adds beyond training. Everything downstream (normalizing boxes,
running the model, decoding BIO labels into entities) mirrors the training
pipeline's conventions so predictions stay consistent with how the model
was supervised.
"""

from typing import Dict, List, Tuple, Union

import numpy as np
import torch
from PIL import Image
import easyocr
from transformers import LayoutLMv3Processor, LayoutLMv3ForTokenClassification

from src.inference.postprocess import (
    merge_entities,
    deduplicate_entities,
    entities_to_json,
)

# EasyOCR's Reader loads detection + recognition models on construction,
# which is expensive — build it once at import time and reuse it across
# every predict() call rather than reconstructing it per image.
_OCR_READER = easyocr.Reader(["en"], gpu=torch.cuda.is_available())


def load_model(
    checkpoint_dir: str,
) -> Tuple[LayoutLMv3ForTokenClassification, LayoutLMv3Processor, torch.device]:
    """Load the fine-tuned model and its processor from a checkpoint directory.

    Args:
        checkpoint_dir: path produced by `save_checkpoint()` in
            `src/training/utils.py`, where the model and processor were
            saved together to the same directory.

    Returns:
        (model, processor, device). `model` is already moved to `device`
        and set to eval mode; `device` is "cuda" if available, else "cpu".
    """
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    processor = LayoutLMv3Processor.from_pretrained(checkpoint_dir, apply_ocr=False)
    model = LayoutLMv3ForTokenClassification.from_pretrained(checkpoint_dir)
    model.to(device)
    model.eval()

    return model, processor, device


def filter_ocr_results(ocr_results: list, min_confidence: float = 0.55) -> list:
    """
    Drop low-confidence OCR detections before they're fed to LayoutLMv3.
    Garbage tokens (logo fragments, noise) don't just produce bad text —
    they also occupy a layout position that pollutes the model's spatial
    attention over real fields. Better to drop them than pass them through.

    `ocr_results` is EasyOCR's native output: a list of
    (polygon, text, confidence) tuples — NOT dicts. Filter accordingly.
    """
    return [r for r in ocr_results if r[2] >= min_confidence]


def _run_ocr(image: Image.Image) -> Tuple[List[str], List[List[int]]]:
    """Run EasyOCR on a PIL image and return words with pixel-space boxes.

    Args:
        image: a PIL image in RGB mode.

    Returns:
        (words, boxes) — `words` are the recognized text strings in the
        order EasyOCR returns them; `boxes` are axis-aligned
        [x0, y0, x1, y1] pixel boxes, one per word. EasyOCR natively
        returns each detection as a 4-point polygon; we collapse that to
        an axis-aligned rectangle since LayoutLMv3 expects rectangular
        boxes, not rotated polygons.
    """
    image_np = np.array(image)
    ocr_results = _OCR_READER.readtext(image_np)
    ocr_results = filter_ocr_results(ocr_results)  # drop low-confidence noise before parsing

    words: List[str] = []
    boxes: List[List[int]] = []

    for polygon, text, _confidence in ocr_results:
        text = text.strip()
        if not text:
            continue
        xs = [point[0] for point in polygon]
        ys = [point[1] for point in polygon]
        boxes.append([int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys))])
        words.append(text)

    return words, boxes


def _normalize_boxes(boxes: List[List[int]], width: int, height: int) -> List[List[int]]:
    """Scale pixel-space boxes to LayoutLMv3's fixed 0-1000 coordinate grid.

    Args:
        boxes: axis-aligned [x0, y0, x1, y1] pixel boxes.
        width: original image width in pixels.
        height: original image height in pixels.

    Returns:
        The same boxes rescaled to a 0-1000 grid, matching the
        `normalize_bbox` convention used by the training-time dataset
        adapters (resolution-independent, since the model was trained on
        this normalized scale, not raw pixels).
    """
    normalized: List[List[int]] = []
    for x0, y0, x1, y1 in boxes:
        normalized.append([
            int(1000 * x0 / width),
            int(1000 * y0 / height),
            int(1000 * x1 / width),
            int(1000 * y1 / height),
        ])
    return normalized


def _predict_word_labels(
    model: LayoutLMv3ForTokenClassification,
    processor: LayoutLMv3Processor,
    device: torch.device,
    image: Image.Image,
    words: List[str],
    boxes: List[List[int]],
) -> Tuple[List[str], List[str], List[float]]:
    """Run the model and reduce token-level predictions to one label per word.

    Args:
        model, processor, device: as returned by `load_model()`.
        image: the document image (already RGB).
        words: OCR'd words in reading order.
        boxes: matching boxes, already normalized to the 0-1000 grid.

    Returns:
        (kept_words, word_labels, word_scores) — `kept_words` mirrors
        `words` but drops any word the tokenizer produced no tokens for
        (rare — e.g. an empty string), so all three lists stay aligned.
        Only the FIRST subword token of each word is used for that word's
        label and confidence, matching how the model was supervised during
        training (only_label_first_subword=True — see
        src/training/dataset.py).
    """
    encoding = processor(
        image,
        words,
        boxes=boxes,
        truncation=True,
        padding="max_length",
        max_length=512,
        return_tensors="pt",
    )
    word_ids = encoding.word_ids(batch_index=0)

    model_inputs = {k: v.to(device) for k, v in encoding.items()}
    with torch.no_grad():
        outputs = model(**model_inputs)

    probs = torch.softmax(outputs.logits, dim=-1)[0]  # (seq_len, num_labels)
    pred_ids = torch.argmax(probs, dim=-1)
    id2label = model.config.id2label

    kept_words: List[str] = []
    word_labels: List[str] = []
    word_scores: List[float] = []

    seen_word_ids = set()
    for token_idx, word_id in enumerate(word_ids):
        if word_id is None or word_id in seen_word_ids:
            # word_id is None for special/padding tokens; already-seen
            # word_ids are later subwords of a word we already recorded.
            continue
        seen_word_ids.add(word_id)

        label_id = int(pred_ids[token_idx])
        score = float(probs[token_idx, label_id])

        kept_words.append(words[word_id])
        word_labels.append(id2label[label_id])
        word_scores.append(score)

    return kept_words, word_labels, word_scores


def predict(
    model: LayoutLMv3ForTokenClassification,
    processor: LayoutLMv3Processor,
    device: torch.device,
    image: Union[str, Image.Image],
) -> Dict[str, object]:
    """Run the full inference pipeline on one document image.

    Args:
        model, processor, device: as returned by `load_model()`.
        image: either a `PIL.Image.Image` already loaded in memory, or a
            file path (str) to an image on disk — both are accepted so
            callers can pass whichever they already have.

    Returns:
        Structured dict, e.g. {"name": "...", "date_of_birth": "...",
        "document_number": "...", "address": "...", "other_entities": [...]}.
        A field with no extracted value is omitted rather than set to null.
    """
    if isinstance(image, str):
        image = Image.open(image).convert("RGB")
    else:
        image = image.convert("RGB")

    width, height = image.size

    words, pixel_boxes = _run_ocr(image)
    normalized_boxes = _normalize_boxes(pixel_boxes, width, height)

    kept_words, word_labels, word_scores = _predict_word_labels(
        model, processor, device, image, words, normalized_boxes
    )

    entities = merge_entities(kept_words, word_labels, word_scores)
    entities = deduplicate_entities(entities)

    structured = entities_to_json(entities)

    return {
        "entities": entities,
        "structured": structured,
    }
