from __future__ import annotations
from pathlib import Path
import numpy as np

def load_xyz(path: str | Path, delimiter: str = ",", skiprows: int = 0) -> np.ndarray:
    """Load an (x,y,z) point cloud from CSV-like text.

    - Keeps only first 3 columns.
    - Drops rows with NaN/Inf.
    """
    path = Path(path)
    pts = np.genfromtxt(path, delimiter=delimiter, skip_header=skiprows)
    if pts.size == 0:
        return np.empty((0, 3), dtype=float)
    if pts.ndim == 1:
        pts = pts.reshape(1, -1)
    if pts.shape[1] < 3:
        raise ValueError(f"Expected at least 3 columns. Got shape={pts.shape}")
    pts = pts[:, :3]
    pts = pts[np.all(np.isfinite(pts), axis=1)]
    return pts

def save_xyz(path: str | Path, pts: np.ndarray, delimiter: str = ",", fmt: str = "%.6f", header: str = "x,y,z") -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savetxt(path, pts, delimiter=delimiter, fmt=fmt, header=header, comments="")
