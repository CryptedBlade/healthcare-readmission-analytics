"""Run the five trusted project notebooks in order without saving cell output."""
import os
from pathlib import Path
import subprocess
import sys
import nbformat

ROOT = Path(__file__).resolve().parents[1]
env = os.environ.copy()
env.setdefault("OMP_NUM_THREADS", "4")
env.update(MPLBACKEND="Agg", PYTHONUTF8="1")
for name in ("diabetic_data.csv", "IDS_mapping.csv"):
    if not (ROOT / "data/raw" / name).is_file():
        sys.exit(f"Missing data/raw/{name}. See data/README.md.")
for path in sorted((ROOT / "notebooks").glob("0[1-5]_*.ipynb")):
    print("Running", path.name, flush=True)
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    code = "\n\n".join(cell.source for cell in notebook.cells if cell.cell_type == "code")
    # Never print patient rows from exploratory cells into build logs.
    subprocess.run([sys.executable, "-"], input=code, text=True, encoding="utf-8",
                   cwd=path.parent, env=env, check=True, stdout=subprocess.DEVNULL)
for script in ("validate.py", "prepare_powerbi.py"):
    subprocess.run([sys.executable, str(ROOT / "scripts" / script)], cwd=ROOT, env=env, check=True)
