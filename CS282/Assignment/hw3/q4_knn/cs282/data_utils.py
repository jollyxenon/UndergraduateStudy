"""Load the official CIFAR-10 Python batches.

Only load trusted batches obtained from the official CIFAR-10 website.
Images stay uint8 until the notebook selects the required examples, saving RAM.
"""
from pathlib import Path
import pickle
import numpy as np


def load_CIFAR_batch(filename):
    """Return uint8 images (N, 32, 32, 3) and int64 labels (N,) from one batch."""
    with Path(filename).open("rb") as stream:
        batch = pickle.load(stream, encoding="latin1")
    pixels = batch["data"]
    images = pixels.reshape(-1, 3, 32, 32).transpose(0, 2, 3, 1)
    return images, np.asarray(batch["labels"], dtype=np.int64)


def load_CIFAR10(ROOT):
    """Return X_train, y_train, X_test, y_test in official batch order.

    Images have shape (N, 32, 32, 3) and dtype uint8; labels are int64 vectors.
    """
    root = Path(ROOT)
    required = [root / ("data_batch_%d" % i) for i in range(1, 6)]
    required.append(root / "test_batch")
    missing = [str(p) for p in required if not p.is_file()]
    if missing:
        raise FileNotFoundError(
            "CIFAR-10 batch files are missing. From q4_knn, run "
            "python download_cifar10.py --download, or follow q4_knn/README.md. "
            "Missing file: " + missing[0])
    batches = [load_CIFAR_batch(p) for p in required[:5]]
    X_train = np.concatenate([pair[0] for pair in batches], axis=0)
    y_train = np.concatenate([pair[1] for pair in batches], axis=0)
    X_test, y_test = load_CIFAR_batch(required[-1])
    return X_train, y_train, X_test, y_test
