# ShanghaiTech CS282: Homework 3

Fall 2026. Lectures 12--14. Four problems, worth 20, 25, 25, and 30 points (100 total). Due: **December 1, 2026, 23:59**.

The problems cover Fisher's linear discriminant, PCA, decision trees, and k-nearest neighbors. Problem 4 is the programming exercise. Submit one `StudentID_Name_HW3.pdf` to Blackboard, including the requested code, figures, numerical results, and explanations.

## Release contents

After extracting the student ZIP, open:

- `ShanghaiTech_CS282_HW3.pdf`: the complete homework handout.
- `q4_knn/knn.ipynb`: the Problem 4 student notebook.
- `q4_knn/cs282/`: the local Python starter package and data loader.
- `q4_knn/download_cifar10.py`: the CIFAR-10 download helper.
- `q4_knn/README.md` and the two requirements files: setup, data and submission instructions.

## Problem 4 setup

Open a terminal in `q4_knn` and follow its README. For example:

```text
python -m pip install -r requirements-notebook.txt
python download_cifar10.py --download
python -m jupyterlab knn.ipynb
```

CIFAR-10 is downloaded separately and is not bundled with the release. The notebook is a student starter: implement the four classifier methods and the cross-validation/model-selection TODOs before running all cells. These unfinished sections are part of the exercise.
