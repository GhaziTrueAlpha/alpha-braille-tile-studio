import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from braille_data import CellMetrics, LETTERS, NUMBER_SIGN, encode_cells, pattern
from geometry import Mesh, MeshError
from brailletiles import build_mesh, check_layout, main, summarize, tinkercad_steps


class BrailleEncodingTests(unittest.TestCase):
    def test_alphabet_and_pattern_errors(self):
        self.assertEqual(len(LETTERS), 26)
        self.assertEqual(pattern("A"), "1")
        self.assertEqual(pattern("7"), "1245")
        self.assertEqual(pattern("?"), "236")
        with self.assertRaises(ValueError):
            pattern("^")
        with self.assertRaises(ValueError):
            encode_cells("")
        with self.assertRaises(ValueError):
            encode_cells("a~b")

    def test_number_sign_runs_and_punctuation_reset(self):
        self.assertEqual(encode_cells("12"), [NUMBER_SIGN, "1", "12"])
        self.assertEqual(encode_cells("1,2"), [NUMBER_SIGN, "1", "2", NUMBER_SIGN, "12"])
        self.assertEqual(encode_cells("a b"), ["1", "", "12"])
        self.assertEqual(encode_cells("Hi!"), ["125", "24", "235"])

    def test_dot_positions_are_inside_one_cell(self):
        metrics = CellMetrics()
        positions = metrics.dot_positions(0)
        self.assertEqual(len(positions), 6)
        self.assertEqual(len(set(positions.values())), 6)
        for x, y in positions.values():
            self.assertTrue(0.75 <= x <= metrics.width_mm - 0.75)
            self.assertTrue(0.75 <= y <= metrics.height_mm - 0.75)


class BrailleMeshTests(unittest.TestCase):
    def test_letter_mesh_is_closed(self):
        mesh = build_mesh("a")
        report = mesh.edge_report()
        self.assertTrue(report["closed"])
        self.assertEqual(report["boundary_edges"], 0)
        self.assertEqual(report["nonmanifold_edges"], 0)
        self.assertEqual(report["orientation_conflicts"], 0)
        self.assertGreater(mesh.signed_volume(), 0.0)
        low, high = mesh.bounds()
        self.assertAlmostEqual(high[2], 3.2, places=4)

    def test_space_only_tile_has_no_cylinders(self):
        mesh = build_mesh(" ")
        self.assertEqual(len(mesh.triangles), 12)
        self.assertTrue(mesh.edge_report()["closed"])
        self.assertGreater(mesh.signed_volume(), 0.0)

    def test_multi_cell_layout_bounds(self):
        cells, dots, width = summarize("hi")["cell_patterns"], build_mesh("hi"), None
        mesh = dots
        self.assertEqual(cells, ["125", "24"])
        self.assertAlmostEqual(width if isinstance(width, float) else summarize("hi")["tile_mm"][0], 36.0)
        self.assertEqual(summarize("hi")["dots"], 5)
        low, high = mesh.bounds()
        self.assertAlmostEqual(low[0], 0.0, places=4)
        self.assertAlmostEqual(high[0], 36.0, places=4)
        self.assertAlmostEqual(low[2], 0.0, places=4)
        self.assertAlmostEqual(high[2], 3.2, places=4)

    def test_empty_mesh_guard(self):
        with self.assertRaises(MeshError):
            Mesh().to_binary_stl()
        with self.assertRaises(MeshError):
            Mesh().save_stl("unused.stl")

    def test_validation_reports_bad_metrics(self):
        issues = check_layout("a", CellMetrics(dot_diameter_mm=3.0))
        self.assertTrue(any("dot diameter" in item for item in issues))
        issues = check_layout("a", CellMetrics(segments=4))
        self.assertTrue(any("segments" in item for item in issues))
        issues = check_layout("a", CellMetrics(base_mm=float("nan")))
        self.assertTrue(any("base" in item for item in issues))
        self.assertEqual(check_layout("a"), [])
        with self.assertRaises(ValueError):
            check_layout("~")


class BrailleOutputTests(unittest.TestCase):
    def test_json_summary_is_serializable(self):
        stats = summarize("a1,2")
        self.assertTrue(stats["closed_shell"])
        self.assertEqual(stats["cells"], 6)
        self.assertEqual(stats["dots"], len("".join(stats["cell_patterns"])))
        self.assertGreater(stats["volume_cm3"], 0.0)
        json.dumps(stats)

    def test_cli_writes_stl_and_scad(self):
        with tempfile.TemporaryDirectory() as tmp:
            stl_path = Path(tmp) / "tile.stl"
            scad_path = Path(tmp) / "tile.scad"
            out = io.StringIO()
            with redirect_stdout(out):
                rc = main(["a", "--out", str(stl_path), "--scad", str(scad_path)])
            self.assertEqual(rc, 0)
            stats = summarize("a")
            self.assertEqual(stl_path.stat().st_size, 84 + 50 * stats["triangles"])
            self.assertTrue(stl_path.read_bytes()[:12].startswith(b"BrailleTile "))
            scad = scad_path.read_text(encoding="utf-8")
            self.assertIn("union() {", scad)
            self.assertEqual(scad.count("cylinder("), 1)
            self.assertEqual(scad.count("{"), scad.count("}"))
            self.assertIn("wrote STL", out.getvalue())

    def test_cli_notes_and_json(self):
        out = io.StringIO()
        with redirect_stdout(out):
            main(["ab", "--notes"])
        notes = out.getvalue()
        self.assertIn("Tinkercad sheet", notes)
        self.assertIn("dot 3:", notes)
        out = io.StringIO()
        with redirect_stdout(out):
            main(["--json", "hi"])
        stats = json.loads(out.getvalue())
        self.assertEqual(stats["cells"], 2)
        self.assertTrue(stats["closed_shell"])
        self.assertEqual(tinkercad_steps(" ").count("dot 1:"), 0)

    def test_cli_rejects_bad_requests(self):
        for argv in (["a", "--segments", "2"], ["a", "--json", "--notes"], ["~"], ["a", "--dot-diameter", "3.0"]):
            with redirect_stderr(io.StringIO()) as err:
                with self.assertRaises(SystemExit) as ctx:
                    main(argv)
            self.assertEqual(ctx.exception.code, 2)
            self.assertIn("error:", err.getvalue())
        same = str(Path(tempfile.gettempdir()) / "braille_same_file.bin")
        with redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as ctx:
                main(["a", "--out", same, "--scad", same])
        self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
