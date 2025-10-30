import importlib
import sys
import os

# Ensure project root is on sys.path so `import app` works
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

modules = [
    'app.models.document',
    'app.api.documents',
    'app.models.application',
]
for m in modules:
    importlib.import_module(m)
print('OK')
