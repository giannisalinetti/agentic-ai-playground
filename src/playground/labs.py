"""Import lab files. Lab folders start with a number, so `import` can't reach them."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

from playground.config import ROOT


def load_lab(number: str) -> ModuleType:
    """Import agent.py of one lab, for example load_lab("01")."""
    matches = sorted((ROOT / "labs").glob(f"{number}_*/agent.py"))
    if not matches:
        raise ValueError(f"No lab {number!r} with an agent.py. Use two digits, such as 01.")
    return load_file(matches[0])


def load_file(path: Path) -> ModuleType:
    name = f"{path.parent.name}_{path.stem}"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
