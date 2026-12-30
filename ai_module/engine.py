"""Knowledge-based AI engine (a simple expert system).

Idea: a human expert wrote rules (the knowledge base). The engine reads the
user's text, compares it with the keywords of every rule, scores each rule and
returns the best matches. No internet or API key is needed.
"""
import difflib
import json
import os
import re

KB_PATH = os.path.join(os.path.dirname(__file__), "knowledge_base.json")


def load_kb(path=KB_PATH):
    with open(path, encoding="utf-8") as f:   # JSON file -> list of dictionaries
        return json.load(f)


def stem(word):
    """Very small stemmer: 'crashes' -> 'crash', 'freezing' -> 'freez'."""
    for suffix in ("ing", "es", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def tokenize(text):
    """Lower-case the text and split into stemmed words."""
    words = re.findall(r"[a-z0-9']+", text.lower())
    return [stem(w) for w in words]


def diagnose(text, kb=None, top_n=3):
    """Return up to top_n matching problems, best first.

    Scoring: a single-word keyword found in the text = 1 point,
    a multi-word phrase found in the text = 3 points (phrases are more specific).
    Confidence is a heuristic percentage, NOT a statistical probability.
    """
    kb = kb or load_kb()
    # fix small spelling mistakes, e.g. "intrnet" -> "internet" (words of 5+ letters only)
    vocab = {w for e in kb for kw in e["keywords"] for w in tokenize(kw)}
    words = []
    for w in tokenize(text):
        close = difflib.get_close_matches(w, vocab, 1, 0.85) if len(w) >= 5 and w not in vocab else []
        words.append(close[0] if close else w)
    tokens = set(words)
    normalized = " ".join(words)
    results = []
    for entry in kb:
        score, matched, total = 0, [], 0
        for kw in entry["keywords"]:
            kw_stems = tokenize(kw)
            weight = 3 if len(kw_stems) > 1 else 1
            total += weight
            found = (" ".join(kw_stems) in normalized) if len(kw_stems) > 1 else (kw_stems[0] in tokens)
            if found:
                score += weight
                matched.append(kw)
        if score > 0:
            confidence = min(100, round(100 * score / total * 4))  # x4: one strong hit is already informative
            results.append({"id": entry["id"], "title": entry["title"], "category": entry["category"],
                            "component": entry["component"], "severity": entry["severity"],
                            "steps": entry["steps"], "matched": matched,
                            "score": score, "confidence": confidence})
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:top_n]


if __name__ == "__main__":
    for r in diagnose("my laptop is very slow and keeps freezing"):
        print(r["confidence"], r["title"], r["matched"])