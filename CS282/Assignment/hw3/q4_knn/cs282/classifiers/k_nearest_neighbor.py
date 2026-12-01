"""CS282 Homework 3, Problem 4: k-nearest-neighbor starter.

Complete the four methods below. Do not change the public function signatures.
Use NumPy for the classifier. Setup and task instructions are in q4_knn/README.md.
"""
import numpy as np


class KNearestNeighbor:
    """Store training examples and predict by Euclidean nearest-neighbor voting."""

    def train(self, X, y):
        """Store X of shape (n_train, d) and integer labels y of shape (n_train,)."""
        self.X_train = np.asarray(X, dtype=np.float64)
        self.y_train = np.asarray(y, dtype=np.int64)
        if self.X_train.ndim != 2 or self.y_train.shape != (len(X),):
            raise ValueError("Expected X with shape (n,d) and y with shape (n,).")

    def predict(self, X, k=1, num_loops=0):
        """Predict integer labels of shape (n_test,) for X of shape (n_test, d).

        num_loops=0, 1, or 2 selects the corresponding distance method.
        """
        methods = {0: self.compute_distances_no_loops,
                   1: self.compute_distances_one_loop,
                   2: self.compute_distances_two_loops}
        if num_loops not in methods:
            raise ValueError("num_loops must be 0, 1, or 2.")
        X = np.asarray(X, dtype=np.float64)
        return self.predict_labels(methods[num_loops](X), k=k)

    def compute_distances_two_loops(self, X):
        """Return Euclidean distances of shape (n_test, n_train) for X (n_test, d).

        Use one loop over test examples and one over training examples.
        Vectorize over features. Do not use np.linalg.norm or SciPy distances.
        """
        X = np.asarray(X, dtype=np.float64)
        num_test = X.shape[0]
        num_train = self.X_train.shape[0]
        dists = np.zeros((num_test, num_train), dtype=np.float64)
        for i in range(num_test):
            for j in range(num_train):
                diff = X[i] - self.X_train[j]
                dists[i, j] = np.sqrt(np.sum(diff * diff))
        return dists

    def compute_distances_one_loop(self, X):
        """Return Euclidean distances of shape (n_test, n_train) for X (n_test, d).

        Use one loop over test examples; vectorize over training examples and
        features. Do not use np.linalg.norm or SciPy distances.
        """
        X = np.asarray(X, dtype=np.float64)
        num_test = X.shape[0]
        num_train = self.X_train.shape[0]
        dists = np.zeros((num_test, num_train), dtype=np.float64)
        for i in range(num_test):
            diff = self.X_train - X[i]
            dists[i] = np.sqrt(np.sum(diff * diff, axis=1))
        return dists

    def compute_distances_no_loops(self, X):
        """Return Euclidean distances of shape (n_test, n_train) for X (n_test, d).

        Use matrix multiplication and broadcasting, without Python loops or
        comprehensions. Do not use np.linalg.norm or SciPy distances.
        Clip tiny negative squared distances caused by rounding before sqrt.
        """
        X = np.asarray(X, dtype=np.float64)
        test_sq = np.sum(X * X, axis=1, keepdims=True)
        train_sq = np.sum(self.X_train * self.X_train, axis=1)
        sq_dists = test_sq + train_sq - 2.0 * (X @ self.X_train.T)
        return np.sqrt(np.maximum(sq_dists, 0.0))

    def predict_labels(self, dists, k=1):
        """Map dists of shape (n_test, n_train) to integer labels (n_test,).

        A tie in vote count goes to the smaller class label.
        For equal distances use increasing training index, using a stable sort.
        Keep the original example order when constructing each fold's training
        matrix. Labels are nonnegative integers; k must be from 1 to n_train.
        """
        dists = np.asarray(dists)
        if not isinstance(k, (int, np.integer)) or not 1 <= k <= len(self.y_train):
            raise ValueError("k must be an integer from 1 to n_train.")
        num_test = dists.shape[0]
        nearest_idx = np.argsort(dists, axis=1, kind="stable")[:, :k]
        closest_y = self.y_train[nearest_idx]
        y_pred = np.zeros(num_test, dtype=np.int64)
        for i in range(num_test):
            y_pred[i] = np.argmax(np.bincount(closest_y[i]))
        return y_pred
