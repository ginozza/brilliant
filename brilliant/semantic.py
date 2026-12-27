"""CPU embeddings, local-only queries and content-addressed vector index."""

import hashlib
import json
import os
import tempfile
from functools import lru_cache
from pathlib import Path

ROOT = Path.home() / ".cache" / "brilliant" / "e5"
REV = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
FILES = {
    "model_qint8_avx512_vnni.onnx": "dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88",
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
}


def valid(path, expected):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == expected


def setup():
    import urllib.request

    ROOT.mkdir(parents=True, exist_ok=True)
    for name, expected in FILES.items():
        path = ROOT / name
        if path.exists() and valid(path, expected):
            continue
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            new = Path(tmp) / name
            urllib.request.urlretrieve(
                f"https://huggingface.co/intfloat/multilingual-e5-small/resolve/{REV}/onnx/{name}",
                new,
            )
            if not valid(new, expected):
                raise ValueError("Invalid E5 download")
            os.replace(new, path)


@lru_cache(maxsize=1)
def engine():
    for name, expected in FILES.items():
        if not valid(ROOT / name, expected):
            raise ValueError("Invalid E5 checksum")
    import onnxruntime as ort
    from tokenizers import Tokenizer

    t = Tokenizer.from_file(str(ROOT / "tokenizer.json"))
    t.enable_padding(pad_id=1, pad_token="<pad>")
    t.enable_truncation(max_length=192)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 3
    opts.inter_op_num_threads = 1
    return t, ort.InferenceSession(
        str(ROOT / next(iter(FILES))), opts, providers=["CPUExecutionProvider"]
    )


def encode(texts):
    import numpy as np

    t, model = engine()
    tokens = t.encode_batch(texts)
    ids = np.array([x.ids for x in tokens], dtype=np.int64)
    mask = np.array([x.attention_mask for x in tokens], dtype=np.int64)
    feed = {
        "input_ids": ids,
        "attention_mask": mask,
        "token_type_ids": np.zeros_like(ids),
    }
    hidden = model.run(None, {x.name: feed[x.name] for x in model.get_inputs()})[0]
    pooled = (hidden * mask[:, :, None]).sum(1) / mask.sum(1, keepdims=True)
    return (
        pooled / np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-12)
    ).astype("float32")


def index_path(rows):
    digest = hashlib.sha256(
        json.dumps([REV, rows], sort_keys=True).encode()
    ).hexdigest()
    return ROOT / (digest + ".npy")


def build(rows):
    import numpy as np

    texts = ["passage: " + v for v in rows.values()]
    vectors = np.vstack([encode(texts[i : i + 8]) for i in range(0, len(texts), 8)])
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        path = Path(tmp) / "index.npy"
        np.save(path, vectors, allow_pickle=False)
        os.replace(path, index_path(rows))
    return vectors.shape


def rank(rows, query):
    import numpy as np

    vectors = np.load(index_path(rows), allow_pickle=False)
    scores = vectors @ encode(["query: " + query[:1200]])[0]
    return sorted(zip(rows, scores.tolist()), key=lambda pair: -pair[1])


if __name__ == "__main__":
    import argparse

    from .retrieval import passages

    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true")
    options = parser.parse_args()
    if options.download:
        setup()
    print("E5", build(passages()))
