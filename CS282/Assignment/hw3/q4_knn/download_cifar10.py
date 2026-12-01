"""Explicitly download/install the official CIFAR-10 Python archive.

Without --download this script only prints instructions; imports never download.
"""
import argparse
import hashlib
import os
from pathlib import Path, PurePosixPath
import shutil
import tarfile
import tempfile
from urllib.request import urlretrieve

URL = "https://www.cs.toronto.edu/~kriz/cifar-10-python.tar.gz"
MD5 = "c58f30108f718f92721af3b95e74349a"


def _checksum(path):
    digest = hashlib.md5()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _temporary_path(destination):
    # A unique name lets exception cleanup remove only this run's temporary file.
    with tempfile.NamedTemporaryFile(
            dir=destination.parent, prefix=destination.name + ".",
            suffix=".part", delete=False) as stream:
        return Path(stream.name)


def _publish_if_absent(temporary, destination):
    """Publish a completed file atomically without replacing an existing file."""
    if destination.exists():
        return
    try:
        if os.name == "nt":
            # Windows rename fails rather than replacing an existing file.
            temporary.rename(destination)
        else:
            # A same-directory hard link gives no-replacement publication on
            # platforms where rename would replace an existing destination.
            os.link(temporary, destination)
    except FileExistsError:
        # Another run may have installed the file while this run was writing.
        if not destination.exists():
            raise


def _download_archive(archive):
    temporary = _temporary_path(archive)
    try:
        print("Downloading CIFAR-10...")
        urlretrieve(URL, temporary)
        if _checksum(temporary) != MD5:
            raise ValueError(
                "The downloaded CIFAR-10 archive failed checksum verification. "
                "It was not installed. Rerun python download_cifar10.py --download.")
        _publish_if_absent(temporary, archive)
    finally:
        temporary.unlink(missing_ok=True)


def _extract_file(bundle, member, destination):
    if destination.exists():
        return
    temporary = _temporary_path(destination)
    try:
        source = bundle.extractfile(member)
        if source is None:
            raise ValueError("Could not read file from CIFAR archive: " + member.name)
        with source, temporary.open("wb") as stream:
            shutil.copyfileobj(source, stream)
        if temporary.stat().st_size != member.size:
            raise ValueError("Incomplete file in CIFAR archive: " + member.name)
        _publish_if_absent(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    target = Path(__file__).resolve().parent / "cs282" / "datasets"
    print("Official archive:", URL)
    print("Install directory:", target / "cifar-10-batches-py")
    if not args.download:
        print("No download performed. To fetch approximately 170 MB, rerun with --download.")
        return
    installed = target / "cifar-10-batches-py"
    required_batches = [installed / f"data_batch_{i}" for i in range(1, 6)]
    required_batches.append(installed / "test_batch")
    if all(path.is_file() for path in required_batches):
        print("All six required batch files already exist; leaving them unchanged. "
              "Their contents were not checked.")
        return
    target.mkdir(parents=True, exist_ok=True)
    archive = target / "cifar-10-python.tar.gz"
    if not archive.is_file():
        _download_archive(archive)
    if _checksum(archive) != MD5:
        raise ValueError(
            "CIFAR-10 archive checksum mismatch: " + str(archive.resolve())
            + ". Delete this archive, then rerun "
              "python download_cifar10.py --download from the q4_knn folder. "
              "The existing archive has not been changed.")
    # Extract only ordinary files beneath the expected top-level directory.
    # Reject links and traversal, and never overwrite an existing file.
    with tarfile.open(archive, "r:gz") as bundle:
        for member in bundle.getmembers():
            rel = PurePosixPath(member.name)
            if (rel.is_absolute() or ".." in rel.parts or not rel.parts
                    or rel.parts[0] != "cifar-10-batches-py"
                    or "\\" in member.name):
                raise ValueError("Unexpected path in CIFAR archive.")
            path = target.joinpath(*rel.parts)
            if member.isdir():
                path.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                path.parent.mkdir(parents=True, exist_ok=True)
                _extract_file(bundle, member, path)
            else:
                raise ValueError("Unexpected link or special file in CIFAR archive.")
    print("Installed CIFAR-10. The verified archive has been retained.")


if __name__ == "__main__":
    main()
