from transformers import pipeline

class PriorityClassifier:
    LABELS = ["urgent", "important", "informational"]
    _instance = None

    def __init__(self):
        print("Loading priority classifier model...")
        self.classifier = pipeline(
            "zero-shot-classification",
            model="facebook/bart-large-mnli"
        )
        print("✅ Priority classifier loaded")

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def classify(self, subject: str, body: str) -> dict:
        text = f"{subject}. {body[:512]}"
        result = self.classifier(text, candidate_labels=self.LABELS)
        return {
            "priority": result["labels"][0],
            "scores": dict(zip(result["labels"], result["scores"]))
        }
