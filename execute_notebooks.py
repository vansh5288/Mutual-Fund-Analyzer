#!/usr/bin/env python3
"""Execute all notebooks for Sprint 3 validation"""

import nbformat
from nbconvert.preprocessors import ExecutePreprocessor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"

notebooks = [
    ROOT / "Performance_Analytics.ipynb",
    ROOT / "Advanced_Analytics.ipynb"
]

for notebook_path in notebooks:
    if not notebook_path.exists():
        print(f"Notebook not found: {notebook_path}")
        continue
    
    print(f"Executing {notebook_path.name}...")
    try:
        with open(notebook_path, 'r', encoding='utf-8') as f:
            nb = nbformat.read(f, as_version=4)
        
        ep = ExecutePreprocessor(timeout=900, kernel_name="python3")
        ep.preprocess(nb, {"metadata": {"path": str(ROOT)}})
        
        out_path = OUTPUT / f"executed_{notebook_path.name}"
        with open(out_path, 'w', encoding='utf-8') as f:
            nbformat.write(nb, f)
        
        print(f"✓ {notebook_path.name} executed successfully")
        print(f"  Output: {out_path}")
    except Exception as e:
        print(f"✗ {notebook_path.name} failed: {e}")

print("\nNotebook execution complete")
