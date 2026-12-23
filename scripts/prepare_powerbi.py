"""Materialize a local editable PBIP without changing tracked source files."""
import json
from pathlib import Path
from shutil import copytree

root = Path(__file__).resolve().parents[1]
exports = root / "powerbi_data"
target = root / "build" / "powerbi"
if target.exists():
    raise SystemExit("build/powerbi exists. Preserve your edits by renaming it before rebuilding.")
model_path = Path("Care.SemanticModel/model.bim")
model = json.loads((root / "powerbi" / model_path).read_text(encoding="utf-8"))
sources = []
for table in model["model"]["tables"]:
    source = table["partitions"][0]["source"]
    if "__EXPORT_DIR__" in source["expression"]:
        csv = exports / (table["name"] + ".csv")
        if not csv.is_file():
            raise FileNotFoundError(csv)
        sources.append(csv)
        source["expression"] = source["expression"].replace("__EXPORT_DIR__/", str(exports) + "/")
if len(sources) != 18:
    raise ValueError("Expected 18 local CSV sources")
copytree(root / "powerbi", target)
(target / model_path).write_text(json.dumps(model, indent=2), encoding="utf-8")
print("Open build/powerbi/Care.pbip in Power BI Desktop and select Refresh.")
