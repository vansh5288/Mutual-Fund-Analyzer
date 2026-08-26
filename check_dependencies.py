print('=== DEPENDENCY CHECK ===')
print()

try:
    import fastapi
    print(f'FastAPI: {fastapi.__version__}')
except ImportError:
    print('FastAPI: NOT INSTALLED')

try:
    import uvicorn
    print(f'Uvicorn: {uvicorn.__version__}')
except ImportError:
    print('Uvicorn: NOT INSTALLED')

try:
    import sklearn
    print(f'Scikit-learn: {sklearn.__version__}')
except ImportError:
    print('Scikit-learn: NOT INSTALLED')

try:
    import pytest
    print(f'Pytest: {pytest.__version__}')
except ImportError:
    print('Pytest: NOT INSTALLED')

try:
    import black
    print(f'Black: {black.__version__}')
except ImportError:
    print('Black: NOT INSTALLED')

try:
    import ruff
    print(f'Ruff: {ruff.__version__}')
except ImportError:
    print('Ruff: NOT INSTALLED')

try:
    import reportlab
    print(f'ReportLab: {reportlab.__version__}')
except ImportError:
    print('ReportLab: NOT INSTALLED')

try:
    import httpx
    print(f'HTTPX: {httpx.__version__}')
except ImportError:
    print('HTTPX: NOT INSTALLED')
