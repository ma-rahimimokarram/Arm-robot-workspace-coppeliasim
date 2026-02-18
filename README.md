````markdown
# Robot Workspace Extraction (CoppeliaSim + PyRep)

A practical, reproducible pipeline to **sample**, **clean**, **filter**, and **visualize** the reachable workspace of a **6-DOF robotic arm** simulated in **CoppeliaSim**, using **PyRep** from Python.

This repository is designed to help you:
- generate a dense point cloud of end-effector positions via joint-space sampling,
- clean and deduplicate the resulting data,
- define an **operational workspace** using geometric constraints (circle/square/half-plane),
- export results to common point-cloud formats (XYZ),
- and visualize the workspace in 3D.

---

## What this project does

### Pipeline overview
1. **Sample workspace (CoppeliaSim + PyRep)**  
   Sweep joint targets on a grid (joints 0..4), keep one joint fixed (joint 5 by default), and record end-effector positions.
2. **Clean the point cloud**  
   Remove invalid points, optional `z` threshold filtering, and deduplicate with float-safe rounding.
3. **Apply operational workspace filters**  
   Clip/exclude regions in the XY-plane (cylindrical along Z), or split the workspace by a line to separate regions.
4. **Export & visualize**  
   Export point clouds to `.xyz` and plot a 3D scatter image.

---

## Repository structure

```text
robot-workspace-coppeliasim/
├─ src/
│  ├─ sampling/        # workspace sampling from CoppeliaSim via PyRep
│  ├─ processing/      # cleaning, z-filtering, deduplication
│  ├─ filters/         # circle/square/line filters in XY-plane
│  ├─ export/          # export tools (CSV -> XYZ)
│  └─ visualization/   # plotting tools
├─ data/
│  ├─ raw/             # raw sampling outputs (ignored by git)
│  ├─ processed/       # cleaned/filtered outputs (ignored by git)
│  └─ exports/         # xyz / figures (ignored by git)
├─ assets/             # optional: store your .ttt scene here (or keep external)
└─ scripts/            # pipeline scripts
````

**Note:** The `data/` directory is ignored by git (except `.gitkeep`) to avoid committing large outputs.

---

## Requirements

### Python dependencies

Install the pure-Python dependencies:

```bash
pip install -r requirements.txt
```

### CoppeliaSim + PyRep (for sampling only)

To run sampling (`src/sampling/sample_workspace_pyrep.py`), you need:

* **CoppeliaSim** installed
* **PyRep** installed/compiled for your CoppeliaSim version (PyRep is a compiled binding and must match your CoppeliaSim build)

If you only want to clean/filter/plot existing CSV data, you do **not** need PyRep.

---

## Data format

Unless you enable `--save-joints`, most scripts assume **3 columns**:

```text
x,y,z
```

If sampling with `--save-joints`, the output becomes:

```text
a0,a1,a2,a3,a4,x,y,z
```

All processing/filter/plot tools in this repository operate on `(x,y,z)` and will ignore extra columns if they exist.

---

## Quick start (processing an existing CSV)

If you already have a workspace CSV in `data/raw/workspace_points.csv`:

```bash
# 1) Clean: z-filter + dedup
python src/processing/clean_data.py \
  --in data/raw/workspace_points.csv \
  --out data/processed/workspace_points_cleaned.csv \
  --zmin 0 \
  --dedup-decimals 6

# 2) Exclude a central square region in XY (operational constraint)
python src/filters/filter_x_y.py \
  --in data/processed/workspace_points_cleaned.csv \
  --out data/processed/workspace_points_filtered.csv \
  --half 0.5

# 3) Split the cloud by a line (separate two regions)
python src/filters/filter_with_line.py \
  --in data/processed/workspace_points_filtered.csv \
  --out-above data/processed/points_above_line.csv \
  --out-below data/processed/points_below_line.csv \
  --slope 0.5 \
  --intercept 0

# 4) Export to XYZ
python src/export/csv_to_xyz.py \
  --in data/processed/workspace_points_filtered.csv \
  --out data/exports/workspace.xyz

# 5) Plot 3D
python src/visualization/plot_3d.py \
  --in data/processed/workspace_points_filtered.csv \
  --out data/exports/workspace.png \
  --max-points 200000
```

---

## Sampling from CoppeliaSim (PyRep)

### What sampling does

* Loads a `.ttt` scene in CoppeliaSim
* Finds the robot joints by object name
* Sets joints to **FORCE mode** and uses **target position control**
* Sweeps joints `0..4` on a grid
* Sets joint `5` to a fixed value (default: `27.5°`)
* Steps the simulation to let joints settle (fixed steps or tolerance mode)
* Records end-effector dummy position

### Minimal example

```bash
python src/sampling/sample_workspace_pyrep.py \
  --scene /ABS/PATH/Arm_Robot_31_Dec_2024.ttt \
  --out data/raw/workspace_points.csv \
  --headless
```

### Full example (custom ranges and resolution)

```bash
python src/sampling/sample_workspace_pyrep.py \
  --scene /ABS/PATH/Arm_Robot_31_Dec_2024.ttt \
  --out data/raw/workspace_points.csv \
  --headless \
  --n 10 10 10 10 10 \
  --ranges-deg "-160 160" "-70 90" "-90 0" "-120 120" "-60 60" \
  --gripper-fixed-deg 27.5
```

### Recommended flags for better physical settling

If your robot dynamics are slow or you observe “blurred” positions (not reaching target quickly):

* increase settle steps:

```bash
--settle-steps 50
```

* or use tolerance-based settling:

```bash
--use-tolerance --tol-rad 0.001 --max-settle-steps 300
```

### Coordinate frame note (World vs Base)

By default, `x,y,z` are recorded in the **World frame**.
If you want the end-effector position relative to a base object/dummy, use:

```bash
--base-dummy YOUR_BASE_OBJECT_NAME
```

---

## Geometric filters (operational workspace)

All filters in `src/filters/` operate in the **XY-plane** (and affect Z cylindrically).

### 1) Exclude points inside a circle (remove central region)

Use when you want to remove a cylindrical region around `(cx,cy)`:

```bash
python src/filters/filter_circle.py \
  --in data/processed/workspace_points_cleaned.csv \
  --out data/processed/points_outside_circle.csv \
  --radius 0.5 --cx 0 --cy 0
```

### 2) Keep points inside a circle (clip maximum radius)

Use when you want to limit the outer XY radius:

```bash
python src/filters/filter_inside_circle.py \
  --in data/processed/workspace_points_cleaned.csv \
  --out data/processed/points_inside_circle.csv \
  --radius 1.1 --cx 0 --cy 0
```

### 3) Exclude points inside a square centered at (0,0)

```bash
python src/filters/filter_x_y.py \
  --in data/processed/workspace_points_cleaned.csv \
  --out data/processed/workspace_points_filtered.csv \
  --half 0.5
```

### 4) Split by a line y = m x + b

This is useful to separate “left/right” or “front/back” regions:

```bash
python src/filters/filter_with_line.py \
  --in data/processed/workspace_points_filtered.csv \
  --out-above data/processed/points_above_line.csv \
  --out-below data/processed/points_below_line.csv \
  --slope 0.5 --intercept 0
```

`filter_with_line2.py` is a compatibility wrapper with the same CLI as `filter_with_line.py`.

---

## Export

### CSV → XYZ

XYZ format is space-delimited point cloud:

```bash
python src/export/csv_to_xyz.py \
  --in data/processed/workspace_points_filtered.csv \
  --out data/exports/workspace.xyz
```

---

## Visualization

### 3D scatter plot

```bash
python src/visualization/plot_3d.py \
  --in data/processed/workspace_points_filtered.csv \
  --out data/exports/workspace.png \
  --max-points 200000 \
  --alpha 0.15 \
  --size 1.0
```

---

## Run the default pipeline

If you already generated `data/raw/workspace_points.csv`, you can run:

```bash
bash scripts/run_pipeline.sh
```

---

## Tips for high-quality workspace results

### Sampling resolution

The grid size grows exponentially:

* `--n 10 10 10 10 10` → 100,000 joint configurations (before filtering)
  If runtime is too high, reduce the resolution (e.g., `7 7 7 7 7`).

### Joint limits

Ensure your sampling ranges match the **actual joint limits** in your `.ttt` scene.
If ranges exceed limits, the robot may saturate at joint bounds and bias the point cloud.

### Collisions and constraints

This repo currently samples reachability without explicit collision filtering.
If you need collision-free workspace, add collision checks in CoppeliaSim or filter points by collision flags.

---

## Troubleshooting

### “PyRep import error”

PyRep must match your CoppeliaSim version and must be installed correctly.

### “Empty output / very few points”

* Confirm your dummy name matches `--ee-dummy`
* Check `--zmin` isn’t filtering everything
* Verify the robot is actually moving in the simulation (dynamics enabled, motors on)

### “Workspace looks shifted”

You are likely saving positions in the **World** frame.
Use `--base-dummy` to record coordinates relative to the robot base.

---

## License

MIT License (see `LICENSE`).

```
::contentReference[oaicite:0]{index=0}
```
