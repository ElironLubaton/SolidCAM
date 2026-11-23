# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Python 3.13 data pipeline (PyCharm project, no packaging, no test suite, no linter config) that reads SolidCAM part exports (`*.PRT.ML.json`), reconstructs the physical holes of each part, assigns to each hole the machining jobs performed on it **in execution order**, and enriches the holes with data from the part's technical drawing (extracted by Gemini into a separate JSON). The `Hole` objects are intended to become rows of a machine-learning dataset.

## Running

```
python main.py
```

- `main.py` runs `processing_loop()` at import time and then prints stats; there is no CLI or `if __name__ == "__main__"` guard.
- Input paths are **hard-coded** in `main.py` (`jsons_dir_path`, `tech_drawing_jsons_dir_path`) to `G:/My Drive/Working_Folder/SolidCAM/CodePy/...`, not to the repo folders. To run against repo data, point them at `JSONs/` / `JSON_For_Testing/` and `Tech_Drawing_JSONs/`.
- Dependencies: `numpy` (core), plus `pandas`, `Pillow`, `matplotlib` for the side scripts. No requirements file.
- "Testing" is manual: `JSON_For_Testing/` holds edge-case parts (multiple MACs, same hole from opposite directions, staircase counterbores), and `Correct_Output_Files/` holds the expected printed output to diff against.

## Architecture

Data flow: `main.py` → `Process_Jobs.process_jobs` → `Topology.add_hole_group` (`Classes.py`) → `Utilities_and_Cosmetics.process_tech_drawing_json`.

**Object hierarchy** (`Classes.py`), held in a module-level `topologies_dict` keyed by topology mask:
`Topology` → `HoleGroup` (same `_geom_ShapePoly`) → `Hole` (keyed by transformed center tuple) → ordered list of `Job`.

**Key concepts that span files:**

- **Topology mask** (`_geomShapeMask`): an int whose digits encode the hole's segments, 1=Plane, 2=Cylinder, 3=Conic, 4=Chamfer. A mask and its **digit-reversed** mask are treated as the same topology (hole machined from the other side) — see `process_jobs`.
- **Coordinate normalization** (`MACs_Conversions.py`): each job has its own machine coordinate system (MAC / `home_matrix`, 16 values, row-major 4x4). `rotation_translation` builds R (transposed) and t; `transform_points` maps hole centers to the CAD origin as `R · (p − t)`, rounded to 3 decimals. Hole positions come in two formats: `VFrmt_P3Str_P3End_V3Dir` (9 values/point, take first 3) and `VFrmt_XY` (z = `_geom_upper_level`); anything else raises.
- **Same-group detection** (`compare_geometries`): segment-by-segment comparison of `_geom_ShapePoly` (type, depth, diameter, deltas), tried both forward and reversed, with a global `tolerance = 0.1`.
- **Same-hole detection** (`compare_coordinates`): identical transformed center, OR the job's home number is in an existing job's `parallel_home_numbers` and the center distance equals the hole depth (hole drilled from the opposite parallel MAC).
- **Drawing merge** (`process_tech_drawing_json`): reads `DRAWING_<part file name>` from the tech-drawing folder. Applies global tolerances/GD&T/material/surface finish to every hole, then matches each `holes_callout` entry to a `HoleGroup` by diameter (and depth unless depth==0, i.e. THRU) within the drawing's general tolerance (default 0.15), preferring exact quantity over larger groups; within a group, holes with the most jobs are assigned first.
- Jobs considered are filtered by type lists (`drilling_types`, `non_drilling_types`) that are **duplicated** in `main.py`, `Classes.py` and `Process_Jobs.py` — keep them in sync. Jobs without `geometry.recognized_holes_groups` (e.g. pocket pre-drilling) are skipped.

## Side scripts (not part of the main pipeline)

- `Drawings_Analysis.py`: draws Gemini-provided 4-corner boxes on drawing images and crops them.
- `IG_Excel_Processing.py`, `Filtering JSON.py`: one-off data cleanup.
- `json_validation.py`, `Unused_code.py`: fully commented out / dead.

## Conventions

- Code is heavily commented in a notebook style; much legacy code is kept commented out in place — don't delete it unless asked.
- Mixed indentation: `Classes.py` uses 2 spaces, other modules 4 spaces. Match the file you're editing.
- Debug output uses ANSI bold (`bold_s`/`bold_e`); `HoleGroup.print` controls what gets printed.
