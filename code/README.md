# Damage-claim evidence reviewer

## Setup

From the repository root, install the runtime dependencies:

```bash
python -m pip install -r code/requirements.txt
```

`mlx-vlm` requires an Apple Silicon / MLX-compatible environment. The model is
loaded on the first run.

## Generate predictions

Run the program from the repository root:

```bash
python code/main.py
```

It reads the CSVs in `dataset/` and writes the submission file to `output.csv`
in the repository root. This does not depend on the shell's current directory.

To choose another location, set `OUTPUT_PATH`:

```bash
OUTPUT_PATH=artifacts/output.csv python code/main.py
```

The runner always writes one schema-valid prediction for every input claim. If
model initialization, image inspection, or JSON parsing fails, it writes a
conservative `not_enough_information` fallback marked for manual review.
