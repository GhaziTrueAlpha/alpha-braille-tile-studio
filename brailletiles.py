"""BrailleTile Studio: tile layout and printable raised-dot mesh builder."""
from braille_data import CellMetrics, encode_cells
from geometry import Mesh


def layout(text, metrics=None):
    metrics = metrics or CellMetrics()
    cells = encode_cells(text)
    dots = []
    for index, cell in enumerate(cells):
        positions = metrics.dot_positions(index)
        dots.extend(positions[dot] for dot in cell)
    width = len(cells) * metrics.width_mm + (len(cells) - 1) * metrics.gap_mm
    return cells, dots, width


def build_mesh(text, metrics=None):
    metrics = metrics or CellMetrics()
    _cells, dots, width = layout(text, metrics)
    mesh = Mesh()
    mesh.add_box(0.0, 0.0, 0.0, width, metrics.height_mm, metrics.base_mm)
    radius = metrics.dot_diameter_mm / 2.0
    for x, y in dots:
        mesh.add_cylinder(x, y, metrics.base_mm, radius, metrics.dot_height_mm, metrics.segments)
    return mesh
