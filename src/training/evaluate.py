"""
Evaluation for LayoutLMv3 token classification.

seqeval is used instead of plain per-token accuracy because it scores at
the entity/span level: a predicted field only counts as correct if its
full extent AND its label match. That's the metric that actually reflects
"did we extract the right field," not "did we guess the right tag for one
token" — the latter can look artificially high even when whole fields are
mislabeled.
"""

from typing import Dict, List, Tuple

import torch
from seqeval.metrics import precision_score, recall_score, f1_score
from torch.utils.data import DataLoader


def align_predictions(
    logits: torch.Tensor,
    label_ids: torch.Tensor,
    id2label: Dict[int, str],
) -> Tuple[List[List[str]], List[List[str]]]:
    """
    Convert model logits + raw label ids into the list-of-lists-of-strings
    format seqeval expects, dropping every position labeled -100 (special
    tokens, padding, and non-first subwords — see dataset.py).
    """
    preds = torch.argmax(logits, dim=-1)

    true_predictions: List[List[str]] = []
    true_labels: List[List[str]] = []

    for pred_seq, label_seq in zip(preds.tolist(), label_ids.tolist()):
        seq_preds, seq_labels = [], []
        for p, l in zip(pred_seq, label_seq):
            if l == -100:
                continue
            seq_preds.append(id2label[p])
            seq_labels.append(id2label[l])
        true_predictions.append(seq_preds)
        true_labels.append(seq_labels)

    return true_predictions, true_labels


@torch.no_grad()
def evaluate(
    model,
    dataloader: DataLoader,
    device: torch.device,
    id2label: Dict[int, str],
) -> Dict[str, float]:
    model.eval()

    total_loss = 0.0
    num_batches = 0
    all_predictions: List[List[str]] = []
    all_labels: List[List[str]] = []

    for batch in dataloader:
        batch = {k: v.to(device) for k, v in batch.items()}
        outputs = model(**batch)

        total_loss += outputs.loss.item()
        num_batches += 1

        preds, labels = align_predictions(outputs.logits.cpu(), batch["labels"].cpu(), id2label)
        all_predictions.extend(preds)
        all_labels.extend(labels)

    # A sequence can end up all -100 after truncation (rare, but seqeval
    # raises on empty label lists) — filter those out defensively rather
    # than letting one degenerate batch crash the whole eval pass.
    filtered_preds = [p for p, l in zip(all_predictions, all_labels) if len(l) > 0]
    filtered_labels = [l for l in all_labels if len(l) > 0]

    return {
        "val_loss": total_loss / max(num_batches, 1),
        "precision": precision_score(filtered_labels, filtered_preds) if filtered_labels else 0.0,
        "recall": recall_score(filtered_labels, filtered_preds) if filtered_labels else 0.0,
        "f1": f1_score(filtered_labels, filtered_preds) if filtered_labels else 0.0,
    }
