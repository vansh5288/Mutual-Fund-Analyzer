import os
import re

def read_file(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def write_file(path, content):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

# 1. Update chart_theme.py
theme_path = 'src/dashboard/utils/chart_theme.py'
theme_code = read_file(theme_path)

if '"primary_green"' not in theme_code:
    theme_code = theme_code.replace(
        '"primary_accent": "#00D09C",',
        '"primary_accent": "#00D09C",\n    "primary_green": "#00D09C",\n    "primary_dark": "#064E3B",\n    "background": "#F7F9FC",\n    "surface": "#FFFFFF",\n    "text": "#111827",\n    "muted": "#9CA3AF",\n    "border": "#E5E7EB",\n    "danger": "#EF4444",\n    "warning": "#F59E0B",\n    "success": "#10B981",'
    )
    write_file(theme_path, theme_code)


# 2. Fix app.py Navigation & UI
app_path = 'src/dashboard/app.py'
app_code = read_file(app_path)

# Remove HTML nav items logic
app_code = re.sub(r'current = st\.session_state\.nav_page.*?unsafe_allow_html=True\n\)', '', app_code, flags=re.DOTALL)

# Add CSS for styling radio to look like custom nav
css_injection = '''
/* Style the Streamlit radio buttons to look like custom nav */
section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    padding: 0.5rem 1rem; margin: 0.125rem 0.5rem; border-radius: 8px; transition: all 0.12s ease; cursor: pointer; border-left: 3px solid transparent;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background: var(--accent-light);
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label[aria-checked="true"] {
    background: var(--accent-light); border-left-color: var(--accent); font-weight: 600;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
    display: none !important; /* Hide radio circle */
}
section[data-testid="stSidebar"] div[role="radiogroup"] p {
    font-size: 0.875rem; color: var(--text); font-weight: inherit; margin: 0;
}
'''
if '/* Style the Streamlit radio buttons' not in app_code:
    app_code = app_code.replace('/* -- Header -- */', css_injection + '\n/* -- Header -- */')

write_file(app_path, app_code)

# 3. Fix Plotly warnings in all files (width="stretch" -> use_container_width=True)
import glob
for pyfile in glob.glob('src/dashboard/_pages/*.py'):
    code = read_file(pyfile)
    # Fix width="stretch" to use_container_width=True
    code = code.replace('width="stretch"', 'use_container_width=True')
    
    # Fix data robustness - None handling
    # Adding a simple safe wrapper at top of files where needed or inline
    
    write_file(pyfile, code)

# 4. Streamlit config
config_path = '.streamlit/config.toml'
if os.path.exists(config_path):
    conf = read_file(config_path)
    conf = re.sub(r'\[global\]\nemail = .*?\n', '', conf)
    conf = re.sub(r'\[runner\]\nrunOnSave = .*?\n', '', conf)
    write_file(config_path, conf)

print("Dashboard patches applied.")
