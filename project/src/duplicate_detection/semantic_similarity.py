"""
Semantic Similarity Modeling Module
SIH26102 — Phase 3D Duplicate Detection Analytics Layer

Implements a reproducible, fully local Latent Semantic Analysis (LSA) dense embedding:
- TF-IDF Vectorization with sublinear term-frequency scaling (10,000 top n-grams)
- Truncated Singular Value Decomposition (TruncatedSVD, 50 latent semantic dimensions)
- L2-normalization for fast cosine distance computation via dot products
- Fully deterministic (random_state=42) and zero external download dependency
"""

import numpy as np
import pandas as pd
from typing import Tuple, List
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize


class SemanticLSAModel:
    """
    Reproducible Latent Semantic Analysis (LSA) embedding model for MPLADS work descriptions.
    """
    def __init__(self, n_components: int = 50, random_state: int = 42):
        self.n_components = n_components
        self.random_state = random_state
        self.vectorizer = TfidfVectorizer(
            min_df=2,
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True
        )
        self.svd = TruncatedSVD(
            n_components=n_components,
            random_state=random_state
        )
        self.embeddings: np.ndarray = None
        self.is_fitted = False
        
    def fit_transform(self, texts: List[str]) -> np.ndarray:
        """Fits TF-IDF and SVD on descriptions and returns L2-normalized dense embeddings."""
        X_tfidf = self.vectorizer.fit_transform(texts)
        X_dense = self.svd.fit_transform(X_tfidf)
        self.embeddings = normalize(X_dense, norm="l2")
        self.is_fitted = True
        return self.embeddings
        
    def get_embedding(self, idx: int) -> np.ndarray:
        """Retrieves dense embedding vector for row index."""
        if not self.is_fitted or self.embeddings is None:
            raise ValueError("Model is not fitted.")
        return self.embeddings[idx]
        
    def compute_similarity(self, idx1: int, idx2: int) -> float:
        """Computes cosine similarity between two indexed works via dot product."""
        if not self.is_fitted or self.embeddings is None:
            raise ValueError("Model is not fitted.")
        v1 = self.embeddings[idx1]
        v2 = self.embeddings[idx2]
        dot = float(np.dot(v1, v2))
        return round(max(0.0, min(1.0, dot)), 4)
