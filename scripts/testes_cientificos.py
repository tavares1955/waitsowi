"""Run scientific regression tests; fail if no tests are discovered."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'src' / 'waitsowi'
sys.path.insert(0, str(SOURCE))
if __name__ == '__main__':
    suite = unittest.defaultTestLoader.discover(str(SOURCE), pattern='test_*.py')
    if not suite.countTestCases():
        sys.exit('ERROR: no scientific regression tests discovered')
    sys.exit(0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1)
