# Classroom use notes

- Print one word plaque per student or a full A-Z set for matching exercises.
- Standard braille cell pitch is 2.5 mm on both axes; do not scale the tile in the slicer after export.
- The raised dot diameter is 1.5 mm and height is 0.8 mm. A 0.4 mm nozzle with 0.12 mm layers gives crisp tops.
- Use a contrasting filament color for low-vision learners and keep the base 2.4 mm thick so the tile survives desks and bins.
- Run the CLI on a word: python brailletiles.py "sun" --out sun.stl --scad sun.scad --notes
