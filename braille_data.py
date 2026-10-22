"""Six-dot braille patterns and tile metrics for BrailleTile Studio."""
from dataclasses import dataclass

LETTERS = {
    "a": "1", "b": "12", "c": "14", "d": "145", "e": "15", "f": "124",
    "g": "1245", "h": "125", "i": "24", "j": "245", "k": "13", "l": "123",
    "m": "134", "n": "1345", "o": "135", "p": "1234", "q": "12345", "r": "1235",
    "s": "234", "t": "2345", "u": "136", "v": "1236", "w": "2456", "x": "1346",
    "y": "13456", "z": "1356",
}
DIGITS = {"1": "a", "2": "b", "3": "c", "4": "d", "5": "e", "6": "f", "7": "g", "8": "h", "9": "i", "0": "j"}
PUNCTUATION = {",": "2", ";": "23", ":": "25", ".": "256", "!": "235", "?": "236", "-": "36", "/": "34", "'": "3"}
NUMBER_SIGN = "3456"


@dataclass(frozen=True)
class CellMetrics:
    width_mm: float = 16.0
    height_mm: float = 24.0
    base_mm: float = 2.4
    dot_diameter_mm: float = 1.5
    dot_height_mm: float = 0.8
    pitch_mm: float = 2.5
    gap_mm: float = 4.0
    segments: int = 24

    def dot_positions(self, cell_index):
        cx = cell_index * (self.width_mm + self.gap_mm) + self.width_mm / 2.0
        cy = self.height_mm / 2.0
        half = self.pitch_mm / 2.0
        return {
            "1": (cx - half, cy + half), "2": (cx - half, cy), "3": (cx - half, cy - half),
            "4": (cx + half, cy + half), "5": (cx + half, cy), "6": (cx + half, cy - half),
        }


def pattern(symbol):
    key = symbol.lower()
    if key in LETTERS:
        return LETTERS[key]
    if key in DIGITS:
        return LETTERS[DIGITS[key]]
    if key in PUNCTUATION:
        return PUNCTUATION[key]
    raise ValueError("unsupported braille symbol: " + repr(symbol))


def encode_cells(text):
    cells = []
    in_number = False
    for ch in text:
        if ch.isspace():
            cells.append("")
            in_number = False
        elif ch.isdigit():
            if not in_number:
                cells.append(NUMBER_SIGN)
            cells.append(pattern(ch))
            in_number = True
        else:
            cells.append(pattern(ch))
            in_number = False
    if not cells:
        raise ValueError("text must contain at least one symbol")
    return cells
