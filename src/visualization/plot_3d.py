from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from src.io_utils import load_xyz

def main():
    ap = argparse.ArgumentParser(description="Plot 3D scatter of workspace points (x,y,z).")
    ap.add_argument("--in", dest="inp", required=True, help="Input CSV path")
    ap.add_argument("--out", default=None, help="Output image path (png). If omitted, shows window.")
    ap.add_argument("--delimiter", default=",")
    ap.add_argument("--skiprows", type=int, default=0)
    ap.add_argument("--max-points", type=int, default=0, help="Random downsample to this many points (0=all)")
    ap.add_argument("--alpha", type=float, default=0.15)
    ap.add_argument("--size", type=float, default=1.0)
    args = ap.parse_args()

    pts = load_xyz(args.inp, delimiter=args.delimiter, skiprows=args.skiprows)
    if len(pts) == 0:
        raise ValueError("No points loaded.")

    if args.max_points and len(pts) > args.max_points:
        idx = np.random.choice(len(pts), args.max_points, replace=False)
        pts = pts[idx]

    x, y, z = pts[:, 0], pts[:, 1], pts[:, 2]

    fig = plt.figure(figsize=(8, 6))
    ax = fig.add_subplot(111, projection="3d")
    ax.scatter(x, y, z, s=args.size, alpha=args.alpha, rasterized=True)

    ax.set_xlabel("X")
    ax.set_ylabel("Y")
    ax.set_zlabel("Z")
    ax.set_title("Robot Workspace Points")

    rx, ry, rz = (x.max() - x.min()), (y.max() - y.min()), (z.max() - z.min())
    try:
        ax.set_box_aspect([rx, ry, rz])
    except Exception:
        pass

    plt.tight_layout()

    if args.out:
        outp = Path(args.out)
        outp.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(outp, dpi=300, bbox_inches="tight")
        print(f"Saved plot: {outp}")
    else:
        plt.show()

if __name__ == "__main__":
    main()
