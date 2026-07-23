import pandas as pd

from sklearn.pipeline import Pipeline

from sklearn.feature_extraction.text import TfidfVectorizer

from sklearn.linear_model import LogisticRegression

import joblib

df = pd.read_csv(
    "dataset.csv"
)

model = Pipeline([
(
"tfidf",
TfidfVectorizer()
),
(
"clf",
LogisticRegression()
)
])

model.fit(
df["description"],
df["label"]
)

joblib.dump(
model,
"job_classifier.pkl"
)

print("trained")