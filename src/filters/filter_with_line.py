from __future__ import annotations

import argparse
from src.io_utils import load_xyz, save_xyz

def main():
    ap = argparse.ArgumentParser(description="Split points by a line in XY-plane: y > m*x + b (above) else below.")
    ap.add_argument("--in", dest="inp", required=True, help="Input CSV path (x,y,z)")
    ap.add_argument("--out-above", required=True, help="Output CSV for points above the line")
    ap.add_argument("--out-below", required=True, help="Output CSV for points below/on the line")
    ap.add_argument("--slope", type=float, required=True, help="m in y = m*x + b")
    ap.add_argument("--intercept", type=float, default=0.0, help="b in y = m*x + b")
    ap.add_argument("--delimiter", default=",")
    ap.add_argument("--skiprows", type=int, default=0)
    args = ap.parse_args()

    pts = load_xyz(args.inp, delimiter=args.delimiter, skiprows=args.skiprows)
    x, y = pts[:, 0], pts[:, 1]
    line_y = args.slope * x + args.intercept

    above = pts[y > line_y]
    below = pts[y <= line_y]

    save_xyz(args.out_above, above, delimiter=args.delimiter, fmt="%.6f", header="x,y,z")
    save_xyz(args.out_below, below, delimiter=args.delimiter, fmt="%.6f", header="x,y,z")
    print(f"in={len(pts)} | above={len(above)} | below={len(below)}")

if __name__ == "__main__":
    main()
