from pathlib import Path
from dataclasses import dataclass
from typing import List, Dict
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


@dataclass
class Chunk:
    chunk_id: str
    title: str
    text: str
    score_vector: float = 0.0
    score_keyword: float = 0.0
    score_final: float = 0.0


class LocalVectorStore:
    """Vector store local sin costo usando TF-IDF.

    En producción se reemplaza por pgvector, Milvus, Pinecone, Chroma o FAISS.
    """

    def __init__(self, kb_path: str = "data/kb_clinica.md") -> None:
        self.kb_path = Path(kb_path)
        self.chunks = self._load_chunks()
        self.vectorizer = TfidfVectorizer(strip_accents="unicode", lowercase=True)
        self.matrix = self.vectorizer.fit_transform([c.title + " " + c.text for c in self.chunks])

    def _load_chunks(self) -> List[Chunk]:
        text = self.kb_path.read_text(encoding="utf-8")
        sections = re.split(r"\n## ", text)
        chunks: List[Chunk] = []
        idx = 1
        for section in sections:
            section = section.strip()
            if not section or section.startswith("#"):
                continue
            lines = section.splitlines()
            title = lines[0].strip()
            body = " ".join(line.strip() for line in lines[1:] if line.strip())
            chunks.append(Chunk(chunk_id=f"chunk_{idx:03d}", title=title, text=body))
            idx += 1
        return chunks

    def semantic_search(self, query: str, top_k: int = 5) -> List[Chunk]:
        q = self.vectorizer.transform([query])
        sims = cosine_similarity(q, self.matrix).flatten()
        indices = sims.argsort()[::-1][:top_k]
        results: List[Chunk] = []
        for i in indices:
            c = self.chunks[i]
            results.append(Chunk(c.chunk_id, c.title, c.text, score_vector=float(sims[i])))
        return results

    def keyword_search(self, query: str, top_k: int = 5) -> List[Chunk]:
        terms = set(re.findall(r"[a-záéíóúñ0-9]+", query.lower()))
        scored: List[Chunk] = []
        for c in self.chunks:
            content_terms = set(re.findall(r"[a-záéíóúñ0-9]+", (c.title + " " + c.text).lower()))
            overlap = len(terms & content_terms)
            score = overlap / max(len(terms), 1)
            if score > 0:
                scored.append(Chunk(c.chunk_id, c.title, c.text, score_keyword=float(score)))
        return sorted(scored, key=lambda x: x.score_keyword, reverse=True)[:top_k]

    def hybrid_search(self, query: str, top_k: int = 6) -> List[Chunk]:
        merged: Dict[str, Chunk] = {}
        for c in self.semantic_search(query, top_k=top_k):
            merged[c.chunk_id] = c
        for c in self.keyword_search(query, top_k=top_k):
            if c.chunk_id in merged:
                merged[c.chunk_id].score_keyword = c.score_keyword
            else:
                merged[c.chunk_id] = c
        return list(merged.values())
