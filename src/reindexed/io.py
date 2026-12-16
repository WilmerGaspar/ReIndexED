"""Reading serial ED frames."""

from __future__ import annotations

from pathlib import Path

import numpy as np

EXTENSIONS = (".tif", ".tiff")


def list_frames(folder) -> list[Path]:
    folder = Path(folder)
    if folder.is_file():
        return [folder]
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in EXTENSIONS)


def frame_id(path) -> str:
    """Frame identifier: the file name up to the first underscore."""
    return Path(path).name.split("_")[0].split(".")[0]


def read_frame(path) -> np.ndarray:
    import tifffile

    im = tifffile.imread(str(path))
    if im.ndim == 3:            # multi-page or channel axis: sum to one image
        im = im.sum(axis=0)
    return np.asarray(im)
