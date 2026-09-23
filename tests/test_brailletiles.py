import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from braille_data import CellMetrics, encode_cells
from geometry import MeshError
from brailletiles import build_mesh, check_layout, summarize


class BrailleCoreTests(unittest.TestCase):
    def test_letter_mesh_is_closed(self):
        mesh = build_mesh("a")
        report = mesh.edge_report()
        self.assertTrue(report["closed"])
        self.assertEqual(report["boundary_edges"], 0)
        self.assertGreater(mesh.signed_volume(), 0.0)
        low, high = mesh.bounds()
        self.assertAlmostEqual(high[2], 3.2, places=4)

    def test_digit_mesh_summary(self):
        stats = summarize("12")
        self.assertEqual(stats["dots"], 3)
        self.assertTrue(stats["closed_shell"])
        self.assertEqual(stats["cells"], 3)

    def test_invalid_metrics_are_reported(self):
        issues = check_layout("a", CellMetrics(dot_diameter_mm=3.0))
        self.assertTrue(any("dot diameter" in item for item in issues))
        issues = check_layout("a", CellMetrics(segments=4))
        self.assertTrue(any("segments" in item for item in issues))


if __name__ == "__main__":
    unittest.main()
