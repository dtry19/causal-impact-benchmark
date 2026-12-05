from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from fetch_data import verify

class IntegrityTests(unittest.TestCase):
    def test_unexpected_source_bytes_are_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'source';path.write_bytes(b'changed')
            with self.assertRaises(ValueError):verify(path,'0'*64)
