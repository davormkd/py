#!/usr/bin/env python3

from cad_lib import STLWriter

# Erstelle STL-Writer
stl = STLWriter('/mnt/c/tmp/stufe_flansch.stl')

# Grundplatte: [0, 120] x [0, 80] x [0, 20] mm mit zwei Bohrungen D=16 mm bei (40, 40) und (85, 40)
# Erstelle die Außenfläche der Grundplatte als Ring
# Außenrechteck: (0,0) bis (120,80), Innenrechteck: (20,15) bis (100,65)

# Außenrechteck - Unterseite (z=0)
stl.add_triangle((0.0, 0.0, 0.0), (120.0, 0.0, 0.0), (0.0, 80.0, 0.0))
stl.add_triangle((120.0, 0.0, 0.0), (120.0, 80.0, 0.0), (0.0, 80.0, 0.0))

# Innenrechteck - Unterseite (z=0)
stl.add_triangle((20.0, 15.0, 0.0), (100.0, 15.0, 0.0), (20.0, 65.0, 0.0))
stl.add_triangle((100.0, 15.0, 0.0), (100.0, 65.0, 0.0), (20.0, 65.0, 0.0))

# Seitenflächen der Grundplatte
# Außenrechteck nach oben
stl.add_triangle((0.0, 0.0, 0.0), (0.0, 0.0, 20.0), (120.0, 0.0, 0.0))
stl.add_triangle((120.0, 0.0, 20.0), (120.0, 0.0, 0.0), (120.0, 80.0, 0.0))
stl.add_triangle((120.0, 80.0, 20.0), (120.0, 80.0, 0.0), (0.0, 80.0, 0.0))
stl.add_triangle((0.0, 80.0, 20.0), (0.0, 80.0, 0.0), (0.0, 0.0, 0.0))

# Innenrechteck nach oben
stl.add_triangle((20.0, 15.0, 0.0), (20.0, 15.0, 20.0), (100.0, 15.0, 0.0))
stl.add_triangle((100.0, 15.0, 20.0), (100.0, 15.0, 0.0), (100.0, 65.0, 0.0))
stl.add_triangle((100.0, 65.0, 20.0), (100.0, 65.0, 0.0), (20.0, 65.0, 0.0))
stl.add_triangle((20.0, 65.0, 20.0), (20.0, 65.0, 0.0), (20.0, 15.0, 0.0))

# Oberseite der Grundplatte (mit Loch)
stl.add_triangle((0.0, 0.0, 20.0), (120.0, 0.0, 20.0), (0.0, 80.0, 20.0))
stl.add_triangle((120.0, 0.0, 20.0), (120.0, 80.0, 20.0), (0.0, 80.0, 20.0))

# Aufsatz: [20, 100] x [15, 65] x [20, 45] mm mit denselben zwei Bohrungen D=16 mm
# Oberseite des Aufsatzes (z=45)
stl.add_triangle((20.0, 15.0, 45.0), (100.0, 15.0, 45.0), (20.0, 65.0, 45.0))
stl.add_triangle((100.0, 15.0, 45.0), (100.0, 65.0, 45.0), (20.0, 65.0, 45.0))

# Seitenflächen des Aufsatzes
stl.add_triangle((20.0, 15.0, 20.0), (20.0, 15.0, 45.0), (100.0, 15.0, 20.0))
stl.add_triangle((100.0, 15.0, 45.0), (100.0, 15.0, 20.0), (100.0, 65.0, 45.0))

# Bohrungen mit Durchmesser 16 mm (Radius 8 mm)
stl.add_cylinder(40.0, 40.0, 8.0, 20.0, 45.0, segments=12)  # Bohrung bei (40, 40)
stl.add_cylinder(85.0, 40.0, 8.0, 20.0, 45.0, segments=12)  # Bohrung bei (85, 40)

# Verbindungsflächen zwischen Grundplatte und Aufsatz
# Die Fläche bei z=20 ist komplett durch den Aufsatz abgedeckt
# Daher keine gemeinsame Fläche bei z=20

stl.write_stl()
print("STL-Datei erstellt: /mnt/c/tmp/stufe_flansch.stl")
