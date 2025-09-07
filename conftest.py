import sys, os

# Ensure project root is on sys.path for 'app' package import during tests
ROOT = os.path.dirname(__file__)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
