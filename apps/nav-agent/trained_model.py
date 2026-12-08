"""RutaSana trained intent model: softmax (multinomial logistic) regression.

Trained from scratch in pure Python on a versioned, developer-authored synthetic corpus
(corpus/*.jsonl). No network, no downloads, no external AI provider and no binary model
artifact in Git: training is deterministic and takes well under a second, so the model
is rebuilt from the corpus on first use.

Data roles (see docs/rutasana-trained-model.md):
- train-v1: fits the weights.
- calibration-v1: chooses the abstention threshold, never the weights.
- heldout-dev-v1: reported only. Developer-authored, so NOT an independent validation.
"""
from collections import Counter
from functools import lru_cache
import hashlib
import json
from math import exp, sqrt
from pathlib import Path
import random

from intent import normalize

VERSION = "rutasana-softmax-v1"
CORPUS = Path(__file__).resolve().parent / "corpus"
FILES = {"train": "train-v1.jsonl", "calibration": "calibration-v1.jsonl", "heldout": "heldout-dev-v1.jsonl"}
LABELS = ("coverage", "enroll", "facility", "appointment", "referral", "abstain")
INTENTS = LABELS[:-1]
FIELDS = {"case_id", "author_group", "expected", "text", "synthetic"}
STOPWORDS = frozenset("a al como con de del el en es la las le lo los me mi mis o para por que se si su sus te tu un una y ya yo".split())
EPOCHS, LEARNING_RATE, L2, SEED = 40, 0.5, 1e-4, 13
# The chosen threshold is clamped so an odd calibration set cannot disable abstention.
MIN_THRESHOLD, MAX_THRESHOLD = 0.35, 0.9
# Cost of a wrong answer relative to the value of a correct one when calibrating.
WRONG_ANSWER_COST = 2


def tokens(text):
    return [t for t in normalize(text).split() if t not in STOPWORDS]


def features(text):
    """Binary word, bigram, 5-letter prefix and character trigram features, L2-normalised."""
    words = tokens(text)
    found = set()
    for i, word in enumerate(words):
        found.add("w:" + word)
        if len(word) > 5:
            found.add("p:" + word[:5])
        if i:
            found.add("b:" + words[i - 1] + "_" + word)
        padded = "^" + word + "$"
        found.update("c:" + padded[j:j + 3] for j in range(len(padded) - 2))
    if not found:
        return {}
    weight = 1 / sqrt(len(found))
    return {name: weight for name in sorted(found)}


def softmax(scores):
    top = max(scores)
    values = [exp(s - top) for s in scores]
    total = sum(values)
    return [v / total for v in values]


def load(name):
    """Load and validate one corpus file. Synthetic rows only."""
    rows = []
    for lineno, line in enumerate((CORPUS / FILES[name]).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if set(row) != FIELDS or row["synthetic"] is not True or row["expected"] not in LABELS:
            raise ValueError(f"Invalid corpus row {FILES[name]}:{lineno}")
        rows.append((row["text"], row["expected"]))
    return rows


def corpus_sha256():
    digest = hashlib.sha256()
    for name in sorted(FILES.values()):
        # Normalise line endings so Windows checkouts and Linux deployments report the same hash.
        digest.update(name.encode() + b"\0" + (CORPUS / name).read_bytes().replace(b"\r\n", b"\n"))
    return digest.hexdigest()


class SoftmaxModel:
    def __init__(self, rows, epochs=EPOCHS, learning_rate=LEARNING_RATE, l2=L2, seed=SEED):
        self.vocab = {}
        data = []
        for text, label in rows:
            encoded = [(self.vocab.setdefault(name, len(self.vocab)), value) for name, value in features(text).items()]
            data.append((encoded, LABELS.index(label)))
        size = len(self.vocab)
        self.weights = [[0.0] * size for _ in LABELS]
        self.bias = [0.0] * len(LABELS)
        order = list(range(len(data)))
        rng = random.Random(seed)
        for epoch in range(epochs):
            rng.shuffle(order)
            step = learning_rate / (1 + 0.1 * epoch)
            for i in order:
                encoded, target = data[i]
                probs = softmax(self._scores(encoded))
                for c, row in enumerate(self.weights):
                    gradient = probs[c] - (c == target)
                    self.bias[c] -= step * gradient
                    for j, value in encoded:
                        row[j] -= step * (gradient * value + l2 * row[j])
        self.threshold = None
        self.examples = len(data)

    def _scores(self, encoded):
        return [self.bias[c] + sum(row[j] * v for j, v in encoded) for c, row in enumerate(self.weights)]

    def probabilities(self, text):
        found = features(text)
        known = [(self.vocab[name], value) for name, value in found.items() if name in self.vocab]
        # Unknown features stay in the normalisation, so out-of-domain text scores lower.
        lexical = any(name[0] in "wp" for name, _ in found.items() if name in self.vocab)
        return softmax(self._scores(known)), known, lexical

    def predict(self, text, threshold=None):
        threshold = self.threshold if threshold is None else threshold
        probs, known, lexical = self.probabilities(text)
        best = max(range(len(LABELS)), key=lambda c: (probs[c], -c))
        label, confidence = LABELS[best], probs[best]
        answered = lexical and label != "abstain" and (threshold is None or confidence >= threshold)
        return {
            "intent": label if answered else "abstain",
            "candidate": label,
            "confidence": round(confidence, 4),
            "threshold": None if threshold is None else round(threshold, 4),
            "top_terms": self.explain(known, best) if answered else [],
        }

    def explain(self, known, label, limit=3):
        """Words that pushed the decision towards the label most, relative to the other labels."""
        contributions = []
        for j, value in known:
            name = self.names[j]
            if name[0] != "w":
                continue
            others = sum(row[j] for c, row in enumerate(self.weights) if c != label) / (len(LABELS) - 1)
            gain = (self.weights[label][j] - others) * value
            if gain > 0:
                contributions.append((gain, name[2:]))
        return [word for _, word in sorted(contributions, reverse=True)[:limit]]

    @property
    def names(self):
        if not hasattr(self, "_names"):
            self._names = {index: name for name, index in self.vocab.items()}
        return self._names

    def calibrate(self, rows):
        """Pick the confidence threshold that maximises correct answers minus weighted wrong answers."""
        scored = []
        for text, expected in rows:
            result = self.predict(text, threshold=0.0)
            scored.append((result["confidence"], result["intent"], expected))
        confidences = sorted({c for c, _, _ in scored})
        cuts = [0.0] + [(a + b) / 2 for a, b in zip(confidences, confidences[1:])] + [1.0]
        best_value, best_cuts = None, []
        for cut in cuts:
            value = 0
            for confidence, intent, expected in scored:
                if intent == "abstain" or confidence < cut:
                    continue
                value += 1 if intent == expected else -WRONG_ANSWER_COST
            if best_value is None or value > best_value:
                best_value, best_cuts = value, [cut]
            elif value == best_value:
                best_cuts.append(cut)
        chosen = best_cuts[len(best_cuts) // 2]
        self.threshold = min(MAX_THRESHOLD, max(MIN_THRESHOLD, chosen))
        return self.threshold


@lru_cache(maxsize=1)
def get_model():
    model = SoftmaxModel(load("train"))
    model.calibrate(load("calibration"))
    return model


def predict(text):
    return get_model().predict(text)["intent"]


def evaluate(predict_fn, rows, labels=INTENTS):
    results = [{"expected": expected, "predicted": predict_fn(text)} for text, expected in rows]
    inside = [r for r in results if r["expected"] != "abstain"]
    outside = [r for r in results if r["expected"] == "abstain"]
    answered = [r for r in inside if r["predicted"] != "abstain"]
    correct = sum(r["expected"] == r["predicted"] for r in inside)
    rejected = sum(r["predicted"] == "abstain" for r in outside)
    wrong_answers = sum(r["predicted"] not in ("abstain", r["expected"]) for r in results)
    total_answered = sum(r["predicted"] != "abstain" for r in results)
    return {
        "n": len(results), "in_scope": len(inside), "outside": len(outside),
        "correct_in_scope": correct, "answered_in_scope": len(answered), "rejected_outside": rejected,
        "intent_accuracy": correct / len(inside) if inside else None,
        "coverage": len(answered) / len(inside) if inside else None,
        "selective_accuracy": correct / len(answered) if answered else None,
        "global_selective_accuracy": (total_answered - wrong_answers) / total_answered if total_answered else None,
        "outside_abstention": rejected / len(outside) if outside else None,
        "outside_false_acceptance": (len(outside) - rejected) / len(outside) if outside else None,
        "per_intent": {label: {"correct": sum(r["predicted"] == label for r in inside if r["expected"] == label),
                               "n": sum(r["expected"] == label for r in inside)} for label in labels},
        "confusion": [{"expected": a, "predicted": b, "n": n}
                      for (a, b), n in sorted(Counter((r["expected"], r["predicted"]) for r in results).items())],
    }


@lru_cache(maxsize=1)
def report():
    """Computed metrics. The retrieval v1 and keyword baselines have no 'enroll' intent."""
    from intent import MODEL as RETRIEVAL_V1, keyword_baseline
    from assistant import pipeline_predict
    model = get_model()
    heldout = load("heldout")
    calibration = load("calibration")
    return {
        "version": VERSION,
        "independent_validation": False,
        "data_note": "Developer-authored synthetic corpus. Held-out set written separately from training, by the same developer.",
        "corpus": {"train": model.examples, "calibration": len(calibration), "heldout": len(heldout), "sha256": corpus_sha256()},
        "training": {"algorithm": "softmax regression (SGD, L2)", "epochs": EPOCHS, "learning_rate": LEARNING_RATE,
                     "l2": L2, "seed": SEED, "features": len(model.vocab), "labels": list(LABELS)},
        "threshold": round(model.threshold, 4),
        "heldout": evaluate(lambda t: model.predict(t)["intent"], heldout),
        "pipeline_on_heldout": evaluate(pipeline_predict, heldout),
        "calibration": evaluate(lambda t: model.predict(t)["intent"], calibration),
        "baselines_on_heldout": {
            "retrieval_v1": evaluate(lambda t: RETRIEVAL_V1.predict(t)["intent"], heldout),
            "keywords": evaluate(keyword_baseline, heldout),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), ensure_ascii=False, indent=1, sort_keys=True))
