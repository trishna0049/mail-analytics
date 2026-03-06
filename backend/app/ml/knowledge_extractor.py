import re
import spacy

nlp = spacy.load("en_core_web_lg")

DECISION_PATTERNS = [
    r"we (?:have )?decided",
    r"it was agreed",
    r"we will go with",
    r"the decision is",
    r"agreed to",
    r"confirmed that",
    r"resolved to",
]

MEETING_KEYWORDS = {
    "meeting", "call", "sync", "standup", "zoom",
    "teams", "google meet", "schedule", "calendar invite", "conference"
}

class KnowledgeExtractor:
    def extract(self, text: str) -> dict:
        doc = nlp(text)
        sentences = [sent.text.strip() for sent in doc.sents]
        decisions, questions = [], []
        for s in sentences:
            s_lower = s.lower().strip()
            if any(re.search(p, s_lower) for p in DECISION_PATTERNS):
                decisions.append(s)
            elif s.strip().endswith("?"):
                questions.append(s)
        meeting = self._detect_meeting(text)
        return {"decisions": decisions, "questions": questions, "meeting": meeting}

    def _detect_meeting(self, text: str):
        text_lower = text.lower()
        if not any(kw in text_lower for kw in MEETING_KEYWORDS):
            return None
        doc = nlp(text)
        times, people = [], []
        for ent in doc.ents:
            if ent.label_ in ("TIME", "DATE"):
                times.append(ent.text)
            if ent.label_ == "PERSON":
                people.append(ent.text)
        return {"is_meeting": True, "times": times, "participants": people}
