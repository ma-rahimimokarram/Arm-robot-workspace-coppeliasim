from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
from src.io_utils import load_xyz

def main():
    ap = argparse.ArgumentParser(description="Convert CSV (x,y,z) to XYZ point cloud (space-delimited).")
    ap.add_argument("--in", dest="inp", required=True, help="Input CSV path")
    ap.add_argument("--out", required=True, help="Output XYZ path")
    ap.add_argument("--delimiter", default=",")
    ap.add_argument("--skiprows", type=int, default=0)
    ap.add_argument("--fmt", default="%.6f")
    args = ap.parse_args()

    pts = load_xyz(args.inp, delimiter=args.delimiter, skiprows=args.skiprows)

    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    np.savetxt(outp, pts, fmt=args.fmt, delimiter=" ")
    print(f"Saved XYZ: {outp} | points={len(pts)}")

if __name__ == "__main__":
    main()
