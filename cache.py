import sqlite3
import json
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import Optional, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SemanticCache:
    """
    Semantic Cache layer using SQLite and Sentence Transformers.
    """
    def __init__(self, db_path: str = "cache.db", threshold: float = 0.85):
        self.db_path = db_path
        self.threshold = threshold
        # Using a small, fast embedding model
        self.encoder = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
        self._init_db()
        self.total_queries = 0
        self.cache_hits = 0

    def _init_db(self):
        """Initialize the SQLite database for caching."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS cache (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    query TEXT,
                    embedding BLOB,
                    response TEXT
                )
            ''')
            conn.commit()

    def _cosine_similarity(self, v1: np.ndarray, v2: np.ndarray) -> float:
        """Compute cosine similarity between two vectors."""
        if np.linalg.norm(v1) == 0 or np.linalg.norm(v2) == 0:
            return 0.0
        return float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2)))

    def get(self, query: str) -> Optional[str]:
        """
        Check if a semantically similar query exists in the cache.
        Returns the cached response if found, else None.
        """
        self.total_queries += 1
        query_embedding = self.encoder.encode(query)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT embedding, response FROM cache")
            rows = cursor.fetchall()

            best_match_response = None
            highest_similarity = -1.0

            for db_embedding_blob, response in rows:
                db_embedding = np.frombuffer(db_embedding_blob, dtype=np.float32)
                similarity = self._cosine_similarity(query_embedding, db_embedding)

                if similarity > highest_similarity:
                    highest_similarity = similarity
                    if similarity >= self.threshold:
                        best_match_response = response

            if best_match_response:
                self.cache_hits += 1
                logger.info(f"Cache hit! Similarity: {highest_similarity:.4f}")
                return best_match_response

        logger.info("Cache miss.")
        return None

    def set(self, query: str, response: str):
        """
        Store a new query and its response in the cache.
        """
        query_embedding = self.encoder.encode(query).astype(np.float32)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO cache (query, embedding, response) VALUES (?, ?, ?)",
                (query, query_embedding.tobytes(), response)
            )
            conn.commit()
            logger.info("Saved to cache.")

    def get_metrics(self) -> dict:
        """Return cache performance metrics."""
        hit_rate = self.cache_hits / self.total_queries if self.total_queries > 0 else 0.0
        return {
            "total_queries": self.total_queries,
            "cache_hits": self.cache_hits,
            "hit_rate": hit_rate
        }

    def clear(self):
        """Clear the cache. Useful for testing."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM cache")
            conn.commit()
            self.total_queries = 0
            self.cache_hits = 0
