from __future__ import annotations

import argparse
from src.io_utils import load_xyz, save_xyz

def main():
    ap = argparse.ArgumentParser(description="Keep points OUTSIDE a circle in the XY-plane (cylindrical filter).")
    ap.add_argument("--in", dest="inp", required=True, help="Input CSV path (x,y,z)")
    ap.add_argument("--out", required=True, help="Output CSV path")
    ap.add_argument("--radius", type=float, required=True, help="Exclude points with r <= radius")
    ap.add_argument("--cx", type=float, default=0.0)
    ap.add_argument("--cy", type=float, default=0.0)
    ap.add_argument("--delimiter", default=",")
    ap.add_argument("--skiprows", type=int, default=0)
    args = ap.parse_args()

    pts = load_xyz(args.inp, delimiter=args.delimiter, skiprows=args.skiprows)
    x = pts[:, 0] - args.cx
    y = pts[:, 1] - args.cy
    r2 = x*x + y*y
    out = pts[r2 > args.radius**2]

    save_xyz(args.out, out, delimiter=args.delimiter, fmt="%.6f", header="x,y,z")
    print(f"in={len(pts)} | out={len(out)} | saved={args.out}")

if __name__ == "__main__":
    main()
