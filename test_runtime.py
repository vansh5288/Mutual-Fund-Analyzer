"""
Runtime test: import and call render() for each page with mocked Streamlit.
This simulates the Streamlit runtime to catch import and logic errors.
"""
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch
import types

os.environ["PYTHONIOENCODING"] = "utf-8"
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

# Create a comprehensive Streamlit mock
mock_st = MagicMock()
mock_st.cache_data = lambda **kw: lambda f: f
mock_st.sidebar = MagicMock()
mock_st.sidebar.selectbox = MagicMock(return_value=None)
mock_st.sidebar.radio = MagicMock(return_value=None)
mock_st.sidebar.slider = MagicMock(return_value=(0.0, 100.0))
mock_st.sidebar.columns = MagicMock(return_value=[MagicMock(), MagicMock(), MagicMock()])
mock_st.sidebar.markdown = MagicMock()
mock_st.sidebar.info = MagicMock()
mock_st.columns = MagicMock(return_value=[MagicMock() for _ in range(6)])
mock_st.selectbox = MagicMock(return_value="")
mock_st.multiselect = MagicMock(return_value=[])
mock_st.download_button = MagicMock()

sys.modules['streamlit'] = mock_st

# Now import and test each page
pages = [
    ("home", "src.dashboard.pages.home"),
    ("profile", "src.dashboard.pages.profile"),
    ("screener", "src.dashboard.pages.screener"),
    ("peers", "src.dashboard.pages.peers"),
    ("trends", "src.dashboard.pages.trends"),
    ("sectors", "src.dashboard.pages.sectors"),
    ("capital", "src.dashboard.pages.capital"),
    ("reports", "src.dashboard.pages.reports"),
]

errors = []
for name, module_path in pages:
    try:
        # Fresh import
        mod = __import__(module_path, fromlist=["render"])
        mod.render()
        print(f"  PASS: {name} rendered successfully")
    except SystemExit:
        print(f"  PASS: {name} (exited cleanly)")
    except Exception as e:
        print(f"  FAIL: {name} - {type(e).__name__}: {e}")
        errors.append((name, str(e)))

if errors:
    print(f"\n{len(errors)} page(s) had errors:")
    for n, e in errors:
        print(f"  {n}: {e}")
else:
    print("\nAll 8 pages rendered without errors!")
