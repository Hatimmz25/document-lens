from io import BytesIO
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer

SAMPLE = """The city library opens at 9 am on weekdays. The reading room closes at 7 pm. On Saturdays the building closes at noon.

Library members can borrow up to six books for 21 days. A single renewal adds 14 days if nobody has reserved the book.

Students can reserve a study room for two hours per day. Reservations open one week in advance and require a library card."""


def extract(data, pdf):
    if len(data) > 10 * 1024**2:
        raise ValueError
    if pdf:
        pages = PdfReader(BytesIO(data)).pages
        if len(pages) > 150:
            raise ValueError
        texts = (page.extract_text() or "" for page in pages)
    else:
        texts = [data.decode("utf-8-sig")]
    chunks = []
    for page, text in enumerate(texts, 1):
        for paragraph in text.split("\n\n"):
            words = paragraph.split()
            for i in range(0, len(words), 120):
                chunks.append((page, " ".join(words[i:i+140])))
                if len(chunks) > 3000:
                    raise ValueError
                if i + 140 >= len(words):
                    break
    return chunks


def rank(chunks, question):
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=60000)
    try:
        matrix = vectorizer.fit_transform(text for _, text in chunks)
    except ValueError:
        return []
    scores = (matrix @ vectorizer.transform([question]).T).toarray().ravel()
    return [(i+1, *chunks[i], scores[i]) for i in scores.argsort()[::-1][:5] if scores[i] > 0]
