import numpy as np


DOCS = [
    "Automated agents can fetch external data for monitoring.",
    "RAG retrieves relevant documents by comparing text similarity to the query.",
    "Multi-agent workflows let each role specialize in a specific step of the pipeline.",
]


def embed(text: str):
    v = [float(ord(c)) for c in text[:64]]
    v += [0.0] * (64 - len(v))
    return np.array(v)


def cosine(a, b):
    return float((a @ b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-8))


def retreive_rag(query: str):
    qv = embed(query)
    scored = [(cosine(qv, embed(doc)), doc) for doc in DOCS]
    scored.sort(reverse=True)
    return [doc for _, doc in scored[:2]]
