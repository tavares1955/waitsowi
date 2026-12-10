"""Descoberta de plugins locais confiáveis. Nenhum import depende do JSON."""
from pathlib import Path
import importlib.util
import logging
import math
import sys
from module_api import ModuleBase, Stub, Params, Dialog, Viewer

PLUGIN_DIR = Path(__file__).resolve().parent / 'plugins'
REGISTRY: dict[str, type[ModuleBase]] = {}
CATALOG: dict[str, int] = {}
DEFAULTS: dict[str, Params] = {}
ERRORS: dict[str, str] = {}


def discover(directory: Path = PLUGIN_DIR) -> None:
    found = {}
    errors = {}
    for name in list(sys.modules):
        if name.startswith("plugins.") and name.count(".") == 1:
            sys.modules.pop(name, None)
    for path in sorted(directory.glob('*.py')):
        if path.name.startswith('_'):
            continue
        name = f'plugins.{path.stem}'
        try:
            spec = importlib.util.spec_from_file_location(name, path)
            if spec is None: raise ValueError('invalid spec')
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            # Compile source directly, avoiding stale bytecode after edits.
            exec(compile(path.read_bytes(), str(path), 'exec'), module.__dict__)
            cls = module.Plugin
            if not isinstance(cls, type) or not issubclass(cls, ModuleBase) or cls.__abstractmethods__:
                raise ValueError('Plugin must implement ModuleBase')
            if not isinstance(cls.kind, str) or not cls.kind.strip() or cls.kind == Stub.kind:
                raise ValueError('invalid kind')
            if type(cls.inputs) is not int or not 0 <= cls.inputs <= 20 or type(cls.has_output) is not bool:
                raise ValueError('invalid ports')
            if not isinstance(cls.defaults, dict) or any(not isinstance(k, str) or type(v) not in (str, int, float) or (type(v) is float and not math.isfinite(v)) for k,v in cls.defaults.items()):
                raise ValueError('invalid defaults')
            if cls.kind in found:
                raise ValueError(f'duplicate kind: {cls.kind}')
            found[cls.kind] = cls
        except Exception as exc:
            sys.modules.pop(name, None)
            errors[path.name] = str(exc)
            logging.warning('Plugin %s: %s', path.name, exc)
    REGISTRY.clear(); REGISTRY.update(found)
    CATALOG.clear(); CATALOG.update((k, c.inputs) for k,c in found.items())
    DEFAULTS.clear(); DEFAULTS.update((k, c.defaults.copy()) for k,c in found.items())
    ERRORS.clear(); ERRORS.update(errors)


def signature():
    return tuple((p.name, p.stat().st_mtime_ns, p.stat().st_size) for p in sorted(PLUGIN_DIR.glob('*.py')) if not p.name.startswith('_'))


discover()
