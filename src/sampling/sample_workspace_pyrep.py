from __future__ import annotations

import argparse
from pathlib import Path
from itertools import product
import numpy as np

def _import_pyrep():
    from pyrep import PyRep
    from pyrep.objects.joint import Joint
    from pyrep.objects.dummy import Dummy
    from pyrep.const import JointMode
    return PyRep, Joint, Dummy, JointMode

DEFAULT_JOINT_NAMES = [
    "Base_Yaw_Angel",
    "Shoulder_Pitch_Angel",
    "Elbow_Pitch_Angel",
    "Wrist_Pitch_Angel",
    "Wrist_Roll_Angel",
    "Gripper_OC",
]
DEFAULT_EE_DUMMY = "Robot_Pose"

def parse_range_deg(s: str) -> tuple[float, float]:
    a, b = s.strip().split()
    return float(a), float(b)

def main():
    ap = argparse.ArgumentParser(description="Sample robot workspace in CoppeliaSim using PyRep.")
    ap.add_argument("--scene", required=True, help="Path to .ttt scene file")
    ap.add_argument("--out", default="data/raw/workspace_points.csv", help="Output CSV path (x,y,z)")
    ap.add_argument("--headless", action="store_true", help="Run CoppeliaSim headless")

    ap.add_argument("--joint-names", nargs=6, default=DEFAULT_JOINT_NAMES, help="6 joint object names in scene")
    ap.add_argument("--ee-dummy", default=DEFAULT_EE_DUMMY, help="Dummy name for end-effector pose")
    ap.add_argument("--base-dummy", default=None, help="If set, save EE position relative to this object")

    ap.add_argument("--n", nargs=5, type=int, default=[10, 10, 10, 10, 10],
                    help="Sample count for joints 0..4 (joint 5 is fixed by --gripper-fixed-deg)")
    ap.add_argument("--ranges-deg", nargs=5, default=["-160 160", "-70 90", "-90 0", "-120 120", "-60 60"],
                    help='Angle ranges for joints 0..4 in degrees, each like: "-160 160"')

    ap.add_argument("--gripper-fixed-deg", type=float, default=27.5, help="Fixed value for joint 5 (degrees)")

    ap.add_argument("--settle-steps", type=int, default=20, help="Steps after each target update (if not using tolerance)")
    ap.add_argument("--use-tolerance", action="store_true",
                    help="Wait until joints reach target within tolerance instead of fixed settle steps")
    ap.add_argument("--tol-rad", type=float, default=1e-3, help="Tolerance in radians (used with --use-tolerance)")
    ap.add_argument("--max-settle-steps", type=int, default=200, help="Max steps per set when using tolerance")

    ap.add_argument("--save-interval", type=int, default=1000, help="Flush to disk every N points")
    ap.add_argument("--save-joints", action="store_true", help="Also store joint targets a0..a4 in the CSV")

    args = ap.parse_args()

    PyRep, Joint, Dummy, JointMode = _import_pyrep()

    scene_path = Path(args.scene)
    if not scene_path.exists():
        raise FileNotFoundError(f"Scene not found: {scene_path}")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    pr = PyRep()
    pr.launch(str(scene_path), headless=args.headless)
    pr.start()

    joints = [Joint(name) for name in args.joint_names]
    ee = Dummy(args.ee_dummy)
    base_obj = Dummy(args.base_dummy) if args.base_dummy else None

    for j in joints:
        j.set_joint_mode(JointMode.FORCE)
        j.set_control_loop_enabled(True)
        j.set_motor_enabled(True)

    ns = args.n
    ranges = [parse_range_deg(r) for r in args.ranges_deg]
    grids = [np.deg2rad(np.linspace(a, b, n)) for (a, b), n in zip(ranges, ns)]
    gripper_fixed = np.deg2rad(args.gripper_fixed_deg)

    # Fix joint 5 first
    joints[5].set_joint_target_position(float(gripper_fixed))
    for _ in range(args.settle_steps):
        pr.step()

    header = "x,y,z" if not args.save_joints else "a0,a1,a2,a3,a4,x,y,z"
    out_path.write_text(header + "\n", encoding="utf-8")

    buffer: list[list[float]] = []
    count = 0

    def step_until_reached(targets_rad: np.ndarray) -> None:
        for _ in range(args.max_settle_steps):
            pr.step()
            cur = np.array([joints[i].get_joint_position() for i in range(5)], dtype=float)
            if np.all(np.abs(cur - targets_rad) <= args.tol_rad):
                return

    try:
        for a0, a1, a2, a3, a4 in product(*grids):
            targets = np.array([a0, a1, a2, a3, a4], dtype=float)
            for i, a in enumerate(targets):
                joints[i].set_joint_target_position(float(a))

            if args.use_tolerance:
                step_until_reached(targets)
            else:
                for _ in range(args.settle_steps):
                    pr.step()

            pos = ee.get_position(relative_to=base_obj) if base_obj else ee.get_position()

            if args.save_joints:
                row = [a0, a1, a2, a3, a4, pos[0], pos[1], pos[2]]
            else:
                row = [pos[0], pos[1], pos[2]]

            buffer.append(row)
            count += 1

            if count % args.save_interval == 0:
                arr = np.asarray(buffer, dtype=float)
                with open(out_path, "a", encoding="utf-8") as f:
                    np.savetxt(f, arr, delimiter=",", fmt="%.6f")
                buffer.clear()
                print(f"Saved {count} points...")

    except KeyboardInterrupt:
        print("Interrupted. Flushing remaining buffer...")

    finally:
        if buffer:
            arr = np.asarray(buffer, dtype=float)
            with open(out_path, "a", encoding="utf-8") as f:
                np.savetxt(f, arr, delimiter=",", fmt="%.6f")

        pr.stop()
        pr.shutdown()
        print(f"Done. Total points: {count}. Output: {out_path}")

if __name__ == "__main__":
    main()
