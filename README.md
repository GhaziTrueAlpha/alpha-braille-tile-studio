# BrailleTile Studio

Teachers and makers need standard six-dot braille manipulatives, but generic CAD tutorials produce dots at the wrong spacing for fingertips. BrailleTile Studio turns letters, digits and short words into closed printable STL tiles plus parametric OpenSCAD and an authentic Tinkercad build sheet.

**Stack:** CAD - Tinkercad  
**Edition:** Public  
**Maintainer:** Alpha Insiders

## Features
- Generate metric six-dot braille tiles for A-Z, digits, punctuation and multi-cell word plaques
- Export binary STL, parametric OpenSCAD and a step-by-step Tinkercad coordinate sheet
- Validate dot pitch, tile margins, shell closure and signed volume before writing files
- Run the stdlib-only unittest suite on any Python 3.11+ machine

## Quick start
```bash
python brailletiles.py a --out a.stl --scad a.scad --notes ; python brailletiles.py --json "hi 2" ; python tests/test_brailletiles.py
```

## Project layout
- `CHANGELOG.md`
- `LICENSE`
- `README.md`
- `VERSION`
- `braille_data.py`
- `brailletiles.py`
- `docs/DEVLOG.md`
- `docs/classroom-notes.md`
- `geometry.py`
- `samples/classroom_words.txt`
- `tests/test_brailletiles.py`
- `tinkercad_notes.md`

## Versioning
This repository follows a versioned commit timeline: each commit in the history records a concrete milestone, starting from 0.1.0 up to v1.0.0. See `CHANGELOG.md` for the full release timeline.

## License
MIT © 2026 Alpha Insiders
