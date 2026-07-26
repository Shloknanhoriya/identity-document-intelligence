"""
Fine-tuning loop for LayoutLMv3 token classification on FUNSD.

Kept as one straight-line function: load data -> build DataLoaders ->
optimizer/scheduler -> loop over epochs -> evaluate -> save best checkpoint.
No Trainer abstraction, no callback system — for a single dataset / single
model milestone, a plain loop is easier to read, debug, and explain in an
interview than a wrapped framework, and nothing here needs the extra
flexibility a framework buys you.
"""

import torch
from torch.optim import AdamW
from torch.utils.data import DataLoader
from transformers import (
    LayoutLMv3Processor,
    LayoutLMv3ForTokenClassification,
    get_linear_schedule_with_warmup,
)
from tqdm.auto import tqdm

from src.preprocessing import funsd_adapter
from src.utils.schema import LABEL_LIST, LABEL2ID, ID2LABEL
from src.training.dataset import FUNSDLayoutDataset
from src.training.evaluate import evaluate
from src.training.utils import set_seed, get_device, save_checkpoint, AverageMeter

MODEL_CHECKPOINT = "microsoft/layoutlmv3-base"


def build_dataloaders(processor, batch_size: int = 2, max_length: int = 512):
    train_raw = funsd_adapter.load_and_map("train")
    val_raw = funsd_adapter.load_and_map("validation")

    train_dataset = FUNSDLayoutDataset(train_raw, processor, max_length=max_length)
    val_dataset = FUNSDLayoutDataset(val_raw, processor, max_length=max_length)

    # Shuffle only for training — validation order must stay fixed so runs
    # are comparable across epochs.
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    return train_loader, val_loader


def train_one_epoch(model, dataloader, optimizer, scheduler, scaler, device, max_grad_norm: float = 1.0) -> float:
    model.train()
    loss_meter = AverageMeter()

    progress = tqdm(dataloader, desc="train", leave=False)
    for batch in progress:
        batch = {k: v.to(device) for k, v in batch.items()}
        optimizer.zero_grad()

        if scaler is not None:
            # Mixed precision path (CUDA only) — autocast runs the forward
            # pass in fp16 where safe, GradScaler prevents fp16 gradient
            # underflow, and we unscale before clipping so the clip norm is
            # computed on real gradient magnitudes, not scaled ones.
            with torch.cuda.amp.autocast():
                outputs = model(**batch)
                loss = outputs.loss
            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_grad_norm)
            scaler.step(optimizer)
            scaler.update()
        else:
            outputs = model(**batch)
            loss = outputs.loss
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_grad_norm)
            optimizer.step()

        scheduler.step()
        loss_meter.update(loss.item())
        progress.set_postfix(loss=f"{loss_meter.avg:.4f}")

    return loss_meter.avg


def train(
    epochs: int = 3,
    batch_size: int = 2,
    learning_rate: float = 5e-5,
    max_length: int = 512,
    output_dir: str = "checkpoints/layoutlmv3-funsd",
    seed: int = 42,
) -> dict:
    set_seed(seed)
    device = get_device()
    print("Training on:", device)

    processor = LayoutLMv3Processor.from_pretrained(MODEL_CHECKPOINT, apply_ocr=False)
    model = LayoutLMv3ForTokenClassification.from_pretrained(
        MODEL_CHECKPOINT,
        num_labels=len(LABEL_LIST),
        id2label=ID2LABEL,
        label2id=LABEL2ID,
    ).to(device)

    train_loader, val_loader = build_dataloaders(processor, batch_size=batch_size, max_length=max_length)

    optimizer = AdamW(model.parameters(), lr=learning_rate)
    total_steps = len(train_loader) * epochs
    scheduler = get_linear_schedule_with_warmup(
        optimizer,
        num_warmup_steps=int(0.1 * total_steps),
        num_training_steps=total_steps,
    )
    scaler = torch.cuda.amp.GradScaler() if device.type == "cuda" else None

    best_f1 = -1.0
    history = []

    for epoch in range(1, epochs + 1):
        train_loss = train_one_epoch(model, train_loader, optimizer, scheduler, scaler, device)
        metrics = evaluate(model, val_loader, device, ID2LABEL)
        metrics["train_loss"] = train_loss
        history.append(metrics)

        print(
            f"Epoch {epoch}/{epochs} | train_loss={train_loss:.4f} | "
            f"val_loss={metrics['val_loss']:.4f} | "
            f"precision={metrics['precision']:.4f} | "
            f"recall={metrics['recall']:.4f} | "
            f"f1={metrics['f1']:.4f}"
        )

        if metrics["f1"] > best_f1:
            best_f1 = metrics["f1"]
            save_checkpoint(model, processor, output_dir)
            print(f"  -> new best F1 ({best_f1:.4f}), checkpoint saved to {output_dir}")

    return {"best_f1": best_f1, "history": history}


if __name__ == "__main__":
    train()
