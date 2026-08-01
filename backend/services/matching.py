from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Global model cache to avoid re-loading model per request
_st_model = None

def get_sentence_transformer_model():
    global _st_model
    if _st_model is None:
        try:
            from sentence_transformers import SentenceTransformer
            print("Loading SentenceTransformers model: all-MiniLM-L6-v2 ...")
            _st_model = SentenceTransformer("all-MiniLM-L6-v2")
            print("SentenceTransformers model loaded successfully.")
        except Exception as e:
            print(f"SentenceTransformers model load notice: {e}. Utilizing TF-IDF cosine similarity fallback.")
            _st_model = "FALLBACK"
    return _st_model

def compute_similarity(jd_text: str, resume_text: str) -> float:
    """
    Computes semantic similarity percentage (0.0 to 100.0) between JD text and Resume text.
    Uses SentenceTransformers all-MiniLM-L6-v2 embeddings if available,
    falling back to TF-IDF Cosine Similarity.
    """
    if not jd_text or not resume_text:
        return 0.0

    model = get_sentence_transformer_model()

    if model != "FALLBACK" and model is not None:
        try:
            embeddings = model.encode([jd_text, resume_text])
            jd_vec = embeddings[0].reshape(1, -1)
            res_vec = embeddings[1].reshape(1, -1)
            sim = cosine_similarity(jd_vec, res_vec)[0][0]
            # Convert cosine similarity (-1 to 1) to percentage (0 to 100)
            percentage = float(np.clip(sim, 0.0, 1.0) * 100.0)
            return round(percentage, 2)
        except Exception as e:
            print(f"Error during SentenceTransformer encoding: {e}, using TF-IDF fallback.")

    # Fallback to TF-IDF Cosine Similarity
    try:
        vectorizer = TfidfVectorizer(stop_words='english')
        tfidf_matrix = vectorizer.fit_transform([jd_text, resume_text])
        sim = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        percentage = float(np.clip(sim, 0.0, 1.0) * 100.0)
        return round(percentage, 2)
    except Exception as e:
        print(f"TF-IDF similarity error: {e}")
        return 50.0
