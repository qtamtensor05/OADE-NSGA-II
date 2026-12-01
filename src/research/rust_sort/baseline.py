"""Load the fixed Python solver used as the pre-0.2.0 experimental control."""
import importlib.util
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

REVISION = "7bd7f46682be1cf870ff4eacaa8f7d663cc07270"
_directory = TemporaryDirectory()
root = Path(_directory.name)
repo = Path(__file__).resolve().parents[3]
for filename in ("__init__.py", "core.py", "algorithm.py", "operators.py",
                 "selection.py", "configuration.py"):
    data = subprocess.check_output(["git", "show", f"{REVISION}:src/oade_nsga2/{filename}"], cwd=repo)
    (root / filename).write_bytes(data)
spec = importlib.util.spec_from_file_location("oade_control", root / "__init__.py",
                                              submodule_search_locations=[str(root)])
control = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = control
spec.loader.exec_module(control)
