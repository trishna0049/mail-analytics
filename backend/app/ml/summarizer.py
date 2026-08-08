import re
import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM


class ThreadSummarizer:
    _instance = None

    def __init__(self):
        print("Loading summarizer model...")

        self.model_name = "facebook/bart-large-cnn"

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_name
        )

        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            self.model_name
        )

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        self.model.to(self.device)
        self.model.eval()

        print("✅ Summarizer loaded")

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def summarize_text(self, text: str) -> str:
        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=1024
        )

        inputs = {
            key: value.to(self.device)
            for key, value in inputs.items()
        }

        with torch.inference_mode():
            output_ids = self.model.generate(
                **inputs,
                max_new_tokens=100,
                num_beams=4,
                no_repeat_ngram_size=3,
                early_stopping=True
            )

        return self.tokenizer.decode(
            output_ids[0],
            skip_special_tokens=True
        ).strip()

    def _clean_summary(self, summary: str) -> str:
        summary = re.sub(r"\s+", " ", summary).strip()

        sentences = re.split(r"(?<=[.!?])\s+", summary)

        cleaned = []

        for sentence in sentences:
            sentence = sentence.strip()

            if not sentence:
                continue

            if sentence not in cleaned:
                cleaned.append(sentence)

        return " ".join(cleaned)

    def summarize_thread(self, messages: list) -> str:
        full_text = "\n".join(
            m.get("body", "").strip()
            for m in messages
            if m.get("body", "").strip()
        )

        if not full_text:
            return ""

        # Short email threads do not need aggressive chunking.
        if len(full_text) <= 3000:
            summary = self.summarize_text(full_text)
            return self._clean_summary(summary)

        chunks = [
            full_text[i:i + 3000]
            for i in range(0, len(full_text), 3000)
        ]

        summaries = []

        for chunk in chunks:
            if len(chunk.strip()) > 50:
                summaries.append(
                    self.summarize_text(chunk)
                )

        combined_summary = " ".join(summaries)

        if not combined_summary:
            return ""

        return self._clean_summary(combined_summary)