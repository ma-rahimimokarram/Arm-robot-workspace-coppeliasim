from __future__ import annotations

import argparse
import numpy as np
from src.io_utils import load_xyz, save_xyz

def dedup_with_rounding(points: np.ndarray, decimals: int) -> np.ndarray:
    if len(points) == 0:
        return points
    rounded = np.round(points, decimals=decimals)
    _, idx = np.unique(rounded, axis=0, return_index=True)
    return points[np.sort(idx)]

def main():
    ap = argparse.ArgumentParser(description="Clean workspace point cloud CSV (x,y,z).")
    ap.add_argument("--in", dest="inp", required=True, help="Input CSV path")
    ap.add_argument("--out", required=True, help="Output CSV path")
    ap.add_argument("--delimiter", default=",")
    ap.add_argument("--skiprows", type=int, default=0, help="Skip header rows")
    ap.add_argument("--zmin", type=float, default=0.0, help="Keep points with z >= zmin")
    ap.add_argument("--dedup-decimals", type=int, default=6, help="Rounding decimals before dedup")
    args = ap.parse_args()

    pts = load_xyz(args.inp, delimiter=args.delimiter, skiprows=args.skiprows)
    n0 = len(pts)

    pts = pts[pts[:, 2] >= args.zmin]
    n1 = len(pts)

    pts = dedup_with_rounding(pts, decimals=args.dedup_decimals)
    n2 = len(pts)

    save_xyz(args.out, pts, delimiter=args.delimiter, fmt="%.6f", header="x,y,z")
    print(f"initial={n0} | z_filtered={n1} | unique={n2} | saved={args.out}")

if __name__ == "__main__":
    main()
