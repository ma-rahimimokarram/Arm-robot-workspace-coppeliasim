from __future__ import annotations

import argparse
import numpy as np
from src.io_utils import load_xyz, save_xyz

def main():
    ap = argparse.ArgumentParser(description="Exclude points inside a square in the XY-plane: |x|<=half AND |y|<=half.")
    ap.add_argument("--in", dest="inp", required=True, help="Input CSV path (x,y,z)")
    ap.add_argument("--out", required=True, help="Output CSV path")
    ap.add_argument("--half", type=float, required=True, help="Half-size of square (centered at 0,0)")
    ap.add_argument("--delimiter", default=",")
    ap.add_argument("--skiprows", type=int, default=0)
    args = ap.parse_args()

    pts = load_xyz(args.inp, delimiter=args.delimiter, skiprows=args.skiprows)
    x, y = pts[:, 0], pts[:, 1]
    inside = (np.abs(x) <= args.half) & (np.abs(y) <= args.half)
    out = pts[~inside]

    save_xyz(args.out, out, delimiter=args.delimiter, fmt="%.6f", header="x,y,z")
    print(f"in={len(pts)} | out={len(out)} | saved={args.out}")

if __name__ == "__main__":
    main()
