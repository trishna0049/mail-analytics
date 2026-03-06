import spacy
import re
from datetime import datetime, timedelta

nlp = spacy.load("en_core_web_lg")

ACTION_VERBS = {
    "send", "submit", "review", "complete", "schedule",
    "prepare", "finalize", "approve", "update", "call",
    "write", "create", "fix", "check", "follow", "confirm",
    "share", "provide", "arrange", "coordinate", "deliver"
}

RELATIVE_DEADLINES = {
    r"by tomorrow": lambda m: (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"),
    r"end of (?:the )?week": lambda m: (datetime.now() + timedelta(days=(4 - datetime.now().weekday()))).strftime("%Y-%m-%d"),
    r"by friday": lambda m: (datetime.now() + timedelta(days=(4 - datetime.now().weekday()))).strftime("%Y-%m-%d"),
    r"by monday": lambda m: (datetime.now() + timedelta(days=(7 - datetime.now().weekday()))).strftime("%Y-%m-%d"),
    r"by eod": lambda m: datetime.now().strftime("%Y-%m-%d"),
    r"by end of day": lambda m: datetime.now().strftime("%Y-%m-%d"),
    r"in (\d+) days?": lambda m: (datetime.now() + timedelta(days=int(m.group(1)))).strftime("%Y-%m-%d"),
    r"next week": lambda m: (datetime.now() + timedelta(weeks=1)).strftime("%Y-%m-%d"),
}

class TaskExtractor:
    def extract_tasks(self, text: str) -> list:
        doc = nlp(text)
        tasks = []
        seen = set()
        for sent in doc.sents:
            for token in sent:
                if token.lemma_.lower() in ACTION_VERBS and token.pos_ == "VERB":
                    desc = sent.text.strip()
                    if desc not in seen:
                        seen.add(desc)
                        tasks.append({
                            "description": desc,
                            "owner": self._extract_owner(sent.text),
                            "deadline": self._extract_deadline(sent.text),
                            "priority": self._estimate_priority(sent.text),
                        })
                    break
        return tasks

    def _extract_owner(self, text: str):
        doc = nlp(text)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                return ent.text
        return None

    def _extract_deadline(self, text: str):
        text_lower = text.lower()
        for pattern, resolver in RELATIVE_DEADLINES.items():
            match = re.search(pattern, text_lower)
            if match:
                try:
                    return resolver(match)
                except:
                    pass
        doc = nlp(text)
        for ent in doc.ents:
            if ent.label_ in ("DATE", "TIME"):
                return ent.text
        return None

    def _estimate_priority(self, text: str) -> str:
        text_lower = text.lower()
        if any(w in text_lower for w in ["urgent", "asap", "immediately", "critical", "today"]):
            return "high"
        elif any(w in text_lower for w in ["important", "priority", "soon", "tomorrow"]):
            return "medium"
        return "low"
