"""
PyTorch Dataset wrapping the FUNSD data yielded by the Milestone 1 adapter
into tensors LayoutLMv3ForTokenClassification expects.

Design note
-----------
LayoutLMv3Processor already performs correct label alignment when given
`word_labels`: each word is tokenized into 1+ subword tokens, and by default
(`only_label_first_subword=True`) only the FIRST subword of each word keeps
its label — every other token (continuation subwords, [CLS]/[SEP], and
padding) is assigned -100, which PyTorch's CrossEntropyLoss ignores by
default (see evaluate.py / train.py). We rely on this rather than
reimplementing subword alignment ourselves — a hand-rolled version would
just be a worse, more bug-prone copy of logic the processor already gets
right.
"""

from torch.utils.data import Dataset


class FUNSDLayoutDataset(Dataset):
    def __init__(self, hf_dataset, processor, max_length: int = 512):
        self.dataset = hf_dataset
        self.processor = processor
        self.max_length = max_length

    def __len__(self):
        return len(self.dataset)

    def __getitem__(self, idx):
        example = self.dataset[idx]

        encoding = self.processor(
            example["image"],
            example["words"],
            boxes=example["boxes"],
            word_labels=example["ner_tags"],
            truncation=True,
            padding="max_length",
            max_length=self.max_length,
            return_tensors="pt",
        )

        # The processor returns a batch dim of 1 (we passed a single example)
        # — squeeze it so the DataLoader's default collate_fn can stack
        # multiple examples into a real batch dim.
        return {k: v.squeeze(0) for k, v in encoding.items()}
