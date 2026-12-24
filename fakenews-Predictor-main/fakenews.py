import csv
import re
from functools import lru_cache
from pathlib import Path

import joblib
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "models.joblib"


def clean(text):
    text = re.sub(r"https?://\S+|www\.\S+|<[^>]*>|\breuters\b", " ", text.lower())
    return " ".join(re.findall(r"\b[a-z]{2,}\b", text))


def train():
    csv.field_size_limit(10_000_000)
    articles = {}
    for label, filename in enumerate(("Fake.csv", "True.csv")):
        with (ROOT / filename).open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                body = clean(row["text"] or "")
                if body:
                    articles[body] = label if articles.get(body, label) == label else None

    x, y = zip(*((s, n) for s, n in articles.items() if n is not None))
    train_x, test_x, train_y, test_y = train_test_split(
        x, y, stratify=y, random_state=42, test_size=0.25
    )
    vectorizer = TfidfVectorizer(min_df=5, max_features=20000)
    features = vectorizer.fit_transform(train_x)
    test = vectorizer.transform(test_x)
    models = {
        "Logistic regression": LogisticRegression(max_iter=500),
        "Decision tree": DecisionTreeClassifier(max_depth=16, random_state=42),
        "Gradient boosting": GradientBoostingClassifier(
            n_estimators=50, max_features="sqrt", random_state=42
        ),
        "Random forest": RandomForestClassifier(n_estimators=80, random_state=42, n_jobs=2),
    }
    for name, model in models.items():
        model.fit(features, train_y)
        print(f"{name} holdout accuracy: {model.score(test, test_y):.2%}", flush=True)
    temp = CACHE.with_suffix(".tmp.joblib")
    joblib.dump((vectorizer, models), temp)
    temp.replace(CACHE)
    return vectorizer, models


@lru_cache(maxsize=1)
def load_models():
    if CACHE.exists():
        return joblib.load(CACHE)
    return train()


def predict(body):
    vectorizer, models = load_models()
    features = vectorizer.transform([body])
    if not features.nnz:
        return None
    return {name: int(model.predict(features)[0]) for name, model in models.items()}


if __name__ == "__main__":
    train()
