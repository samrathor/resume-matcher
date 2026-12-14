import pickle
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


@lru_cache(maxsize=1)
def load_matcher():
    catalog_path = ROOT / "job_catalog.pkl"
    model_path = ROOT / "resume_matcher.keras"
    if not catalog_path.is_file() or not model_path.is_file():
        raise RuntimeError("Place job_catalog.pkl and resume_matcher.keras beside app.py, then try again.")

    from sentence_transformers import SentenceTransformer
    from tensorflow import keras

    try:
        # The catalog is the local export from the training notebook.
        with catalog_path.open("rb") as file:
            bundle = pickle.load(file)
        jobs = bundle["jobs"][["job_role", "job_description_text"]].reset_index(drop=True)
        vectors = np.asarray(bundle["job_vectors"], dtype=np.float32)
        label_map = bundle["label_map"]
        network = keras.models.load_model(model_path, compile=False)
        if (vectors.ndim != 2 or len(vectors) != len(jobs) or jobs.empty
                or network.input_shape[-1] != vectors.shape[1] * 3
                or set(label_map) != {"No Fit", "Potential Fit", "Good Fit"}
                or set(label_map.values()) != {0, 1, 2} or network.output_shape[-1] != 3):
            raise ValueError("Model and catalog dimensions or labels do not agree.")
    except Exception as exc:
        raise RuntimeError("Could not load the matching files. Use both exports from the same notebook run and compatible package versions.") from exc

    try:
        encoder = SentenceTransformer(bundle["encoder_name"])
    except Exception as exc:
        raise RuntimeError("Could not load the sentence encoder. Connect to the internet for its first download, then retry.") from exc
    return jobs, vectors, label_map, network, encoder


def embed_resume(text, encoder):
    # Same chunk size, decoding and mean pooling as the Colab notebook.
    chunks = encoder.tokenizer(
        text, max_length=240, truncation=True,
        return_overflowing_tokens=True, add_special_tokens=False,
    )
    parts = encoder.tokenizer.batch_decode(chunks["input_ids"])
    return encoder.encode(parts, show_progress_bar=False).mean(axis=0)


def recommend_roles(text):
    jobs, job_vectors, label_map, network, encoder = load_matcher()
    resume = embed_resume(text.strip(), encoder)
    resumes = np.broadcast_to(resume, job_vectors.shape)
    pairs = np.concatenate([resumes, job_vectors, np.abs(resumes - job_vectors)], axis=1)
    scores = network.predict(pairs, verbose=0)

    names = np.array(sorted(label_map, key=label_map.get))
    ranked = jobs.assign(fit=names[scores.argmax(axis=1)],
                         score=scores[:, label_map["Good Fit"]])
    ranked = ranked.dropna(subset=["job_role"])
    ranked = ranked[ranked["fit"] != "No Fit"].copy()
    ranked["role_key"] = ranked["job_role"].str.strip().str.casefold()
    ranked = ranked[ranked["role_key"] != ""].sort_values("score", ascending=False)
    return ranked.drop_duplicates("role_key").head(5).to_dict("records")
