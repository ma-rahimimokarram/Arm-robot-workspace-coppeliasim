#!/usr/bin/env bash
set -e

# This script assumes you already have data/raw/workspace_points.csv
# If not, generate it first with:
# python src/sampling/sample_workspace_pyrep.py --scene /ABS/PATH/scene.ttt --out data/raw/workspace_points.csv --headless

python src/processing/clean_data.py   --in data/raw/workspace_points.csv   --out data/processed/workspace_points_cleaned.csv   --zmin 0   --dedup-decimals 6

python src/filters/filter_x_y.py   --in data/processed/workspace_points_cleaned.csv   --out data/processed/workspace_points_filtered.csv   --half 0.5

python src/filters/filter_with_line.py   --in data/processed/workspace_points_filtered.csv   --out-above data/processed/points_above_line.csv   --out-below data/processed/points_below_line.csv   --slope 0.5   --intercept 0

python src/export/csv_to_xyz.py   --in data/processed/workspace_points_filtered.csv   --out data/exports/workspace.xyz

python src/visualization/plot_3d.py   --in data/processed/workspace_points_filtered.csv   --out data/exports/workspace.png   --max-points 200000
