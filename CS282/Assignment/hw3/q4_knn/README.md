# CS282 HW3 Problem 4: kNN (30 points)

Complete the notebook and Python starter for Problem 4 of CS282 Homework 3.
Run the setup commands below from this folder (`q4_knn`).

## Setup

Use Python 3.10 or newer. In a terminal in this folder:

```text
python -m pip install -r requirements-notebook.txt
python -m jupyterlab knn.ipynb
```

`requirements.txt` lists NumPy and Matplotlib. `requirements-notebook.txt`
also installs JupyterLab and notebook export tools. Do not use a packaged kNN
classifier or SciPy distance routine to replace the requested implementations.

## Get CIFAR-10 (explicit action required)

The official Python archive is approximately 170 MB. No notebook cell or import
downloads it automatically. Either download/extract the Python archive from
https://www.cs.toronto.edu/~kriz/cifar.html and place `cifar-10-batches-py` inside
`cs282/datasets`, or explicitly run:

```text
python download_cifar10.py --download
```

Running `python download_cifar10.py` without the flag only prints instructions.
Before extraction, the helper checks the archive against the official MD5.
It retains the verified archive and preserves existing dataset files.
If all six required batch files already exist, it skips downloading and extraction.
Interrupted downloads and file extraction can be retried with the same command;
unfinished files are not treated as installed batches. If a previously saved
archive fails its checksum, follow the error message to remove that archive and retry.
The expected files are
`cs282/datasets/cifar-10-batches-py/data_batch_1` through `data_batch_5`
and `test_batch`.

## Complete the exercise

Run `knn.ipynb` from top to bottom. Complete the four TODO methods in
`cs282/classifiers/k_nearest_neighbor.py`, the CV and best-k TODOs in the notebook,
and the three Inline Questions. Preserve the first 5000 official training examples
and first 500 official test examples. CV uses the five consecutive blocks given
by `np.array_split`; do not shuffle or preprocess the pixels for the experiment.
The preprocessing Inline Question is theoretical.

Report both k=1 and k=5 test accuracies. Select the final k using only the
five-fold validation results. Each validation fold contains 1000 examples, and
each training fold combination contains the other 4000 in their original order.
Report all 50 validation accuracies, their mean and population standard deviation
(`ddof=0`) for each k, and the error-bar plot. Break exact score ties by smaller k.
Then train on all 5000 examples and report the selected model's test accuracy.
Use at least four decimal places for accuracies and report your measured timings.

## Submission

Include all written answers, requested figures/tables, numerical results, and
relevant completed code in the single HW3 solution PDF. Keep your completed
notebook and classifier source locally so that your results can be reproduced;
no separate code attachment is required. Exclude the dataset and CIFAR archive
from submission. Follow the HW3 handout's seven-part scoring map.

You may export the executed notebook to HTML with
`python -m jupyter nbconvert --to html knn.ipynb`, then print it to PDF and merge
with your other HW3 answers. The released notebook contains no prefilled answers
or execution outputs.
