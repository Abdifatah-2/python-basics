"""Retrieve verbatim manual passages with sparse TF-IDF cosine ranking."""
from sklearn.feature_extraction.text import TfidfVectorizer
from common import require
import re

sample = """Training manual / Fleet 07

Trip history
Open the Trips tab to review recently completed journeys. Select a trip to see its mileage.

Service records
The service history is under Vehicle > Records. Choose Export to download the maintenance log.

Instrument panel
The display brightness slider is located under Settings > Display."""
hint = "Ask a question about the pasted text. Separate sections with blank lines."
parameter = "Where can I export service history?"


def run(data, option, **_):
    require(option.strip() and len(data) <= 500000, "Enter a question and up to 500,000 characters")
    chunks = [s[i:i+900] for s in re.split(r"\n\s*\n", data.strip()) for i in range(0, len(s), 900)]
    require(chunks, "Paste a manual first")
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    index = vectorizer.fit_transform(chunks)
    scores = (index @ vectorizer.transform([option]).T).toarray().ravel()
    hits = [[int(i)+1, round(float(scores[i]), 3), chunks[i]]
            for i in scores.argsort()[::-1][:5] if scores[i] > 0]
    return dict(metrics={"Passages": len(chunks), "Matches": int((scores > 0).sum())},
                columns=["Passage", "Similarity", "Source text"], table=hits,
                note="Verify passages in the original manual." if hits else "No matching terms. Try words from the manual.")
