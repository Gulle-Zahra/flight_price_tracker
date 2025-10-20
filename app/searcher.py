import asyncio
from .db import flights_col
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import re

class HybridSearcher:
    def __init__(self):
        self.docs = []         
        self.texts = []          
        self.tokenized = []      
        self.bm25 = None
        self.tfidf = None
        self.tfidf_matrix = None

    def _normalize_text(self, s: str):
        s = s.lower()
        s = re.sub(r"[^a-z0-9\s→-]", " ", s)
        return s

    async def rebuild(self):
        cursor = flights_col.find({})
        docs = []
        async for d in cursor:
            docs.append(d)
        self.docs = docs
        self.texts = []
        self.tokenized = []
        for d in docs:
            txt = " ".join(filter(None, [d.get("route",""), d.get("airline",""), d.get("description","")]))
            norm = self._normalize_text(txt)
            self.texts.append(norm)
            tokens = norm.split()
            self.tokenized.append(tokens)
        if self.tokenized:
            self.bm25 = BM25Okapi(self.tokenized)
        if self.texts:
            self.tfidf = TfidfVectorizer()
            self.tfidf_matrix = self.tfidf.fit_transform(self.texts)

    def search(self, query: str, top_k=10, alpha=0.7):
       
        if not self.docs:
            return []

        qnorm = self._normalize_text(query)
        qtokens = qnorm.split()

       
        bm25_scores = self.bm25.get_scores(qtokens) if self.bm25 else np.zeros(len(self.docs))
       
        qvec = self.tfidf.transform([qnorm])
        cos_sims = cosine_similarity(qvec, self.tfidf_matrix).flatten() if self.tfidf_matrix is not None else np.zeros(len(self.docs))

        # normalize 
        def norm(arr):
            arr = np.array(arr, dtype=float)
            if arr.max() == arr.min():
                return np.zeros_like(arr)
            return (arr - arr.min()) / (arr.max() - arr.min())

        bm25_norm = norm(bm25_scores)
        cos_norm = norm(cos_sims)

        
        combined = alpha * bm25_norm + (1 - alpha) * cos_norm

        
        idxs = np.argsort(-combined)[:top_k]
        results = []
        for idx in idxs:
            doc = self.docs[int(idx)]
            results.append({
                "score": float(combined[int(idx)]),
                "bm25": float(bm25_scores[int(idx)]),
                "cosine": float(cos_sims[int(idx)]),
                "doc": {
                    "id": str(doc["_id"]),
                    "route": doc["route"],
                    "airline": doc["airline"],
                    "flight_date": doc["flight_date"],
                    "description": doc.get("description","")
                }
            })
        return results


searcher = HybridSearcher()
