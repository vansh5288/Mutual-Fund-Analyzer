from __future__ import annotations

import importlib.util
import pathlib
import sys
import traceback

ROOT = pathlib.Path(__file__).resolve().parents[1]
TEST_DIR = ROOT / "tests" / "kpi"


def load_module_from_path(path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(path.stem, str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)  # type: ignore
    return module


def main() -> int:
    sys.path.insert(0, str(ROOT / "src"))
    tests = list(TEST_DIR.glob("test_*.py"))
    total = 0
    failures = 0
    import inspect
    import tempfile

    for t in tests:
        mod = load_module_from_path(t)
        for name in dir(mod):
            if name.startswith("test_"):
                total += 1
                func = getattr(mod, name)
                try:
                    sig = inspect.signature(func)
                    kwargs = {}
                    for pname in sig.parameters:
                        if pname == "tmp_path":
                            kwargs[pname] = pathlib.Path(tempfile.mkdtemp())
                        elif pname == "caplog":

                            class _CapLog:
                                def __init__(self):
                                    self.records = []

                            kwargs[pname] = _CapLog()
                    func(**kwargs)
                    print(f"PASS: {t.name}::{name}")
                except AssertionError as e:
                    failures += 1
                    print(f"FAIL: {t.name}::{name} - AssertionError: {e}")
                    traceback.print_exc()
                except Exception:
                    failures += 1
                    print(f"ERROR: {t.name}::{name} - Exception")
                    traceback.print_exc()

    print(f"\nRan {total} tests: {total - failures} passed, {failures} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
