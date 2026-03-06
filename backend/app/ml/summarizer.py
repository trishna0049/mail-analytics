from transformers import pipeline

class ThreadSummarizer:
    _instance = None

    def __init__(self):
        print("Loading summarizer model...")
        self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
        print("✅ Summarizer loaded")

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def summarize_thread(self, messages: list) -> str:
        full_text = "\n".join([
            f"{m.get('sender', 'Unknown')}: {m.get('body', '')}" for m in messages
        ])
        chunks = [full_text[i:i+3000] for i in range(0, len(full_text), 3000)]
        summaries = []
        for chunk in chunks:
            if len(chunk.strip()) > 50:
                result = self.summarizer(chunk, max_length=150, min_length=40, do_sample=False)
                summaries.append(result[0]["summary_text"])
        return " ".join(summaries)
