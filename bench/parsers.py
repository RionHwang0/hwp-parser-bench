"""The parsers under test, loaded from ``bench/adapters``.

Every adapter takes an input path and an empty scratch directory and returns
``(output_text, output_format)`` where the format is ``"markdown"`` or
``"html"``. Adapters call each tool the way its README documents, with
default options. The runner executes every adapter in a separate process with
a timeout, so a crash or hang only fails that one document.
"""

from __future__ import annotations

import importlib
import json
import pkgutil
import shutil
from importlib import metadata
from pathlib import Path
from types import ModuleType
from typing import Dict, Tuple

from . import adapters

Output = Tuple[str, str]


def _load() -> Dict[str, ModuleType]:
    found: Dict[str, ModuleType] = {}
    for info in sorted(pkgutil.iter_modules(adapters.__path__), key=lambda i: i.name):
        if info.name.startswith("_"):
            continue
        module = importlib.import_module(f"{adapters.__name__}.{info.name}")
        if module.NAME in found:
            raise RuntimeError(f"two adapters are named {module.NAME!r}")
        found[module.NAME] = module
    return found


ADAPTERS = _load()

# name -> (function, formats it claims to read)
PARSERS = {name: (module.convert, tuple(module.FORMATS)) for name, module in ADAPTERS.items()}


def parser_version(name: str) -> str:
    module = ADAPTERS[name]
    if hasattr(module, "version"):
        return module.version()
    package = module.PACKAGE.split("[")[0].split("=")[0].split("<")[0].split(">")[0].strip()
    try:
        return metadata.version(package)
    except metadata.PackageNotFoundError:
        return "?"


def run_one(name: str, path: str, work: str) -> Output:
    func, _ = PARSERS[name]
    work_dir = Path(work)
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True)
    return func(Path(path), work_dir)
