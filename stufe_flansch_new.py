#!/usr/bin/env python3

from cad_lib import STLWriter

# Erstelle STL-Writer
stl = STLWriter('/mnt/c/tmp/stufe_flansch.stl')

# Erstelle Grundplatte: x in [0, 120], y in [0, 80], z in [0, 20] mm
stl.add_triangle((0.0, 0.0, 0.0), (120.0, 0.0, 0.0), (0.0, 80.0, 0.0))
stl.add_triangle((120.0, 0.0, 0.0), (120.0, 80.0, 0.0), (0.0, 80.0, 0.0))

# Erstelle Aufgesetzter Block: x in [20, 100], y in [15, 65], z in [20, 45] mm
# Unterseite (z=20)
stl.add_triangle((20.0, 15.0, 20.0), (100.0, 15.0, 20.0), (20.0, 65.0, 20.0))
stl.add_triangle((100.0, 15.0, 20.0), (100.0, 65.0, 20.0), (20.0, 65.0, 20.0))

# Oberseite (z=45)
stl.add_triangle((20.0, 15.0, 45.0), (100.0, 15.0, 45.0), (20.0, 65.0, 45.0))
stl.add_triangle((100.0, 15.0, 45.0), (100.0, 65.0, 45.0), (20.0, 65.0, 45.0))

# Seitenflächen
stl.add_triangle((20.0, 15.0, 20.0), (20.0, 15.0, 45.0), (100.0, 15.0, 20.0))
stl.add_triangle((100.0, 15.0, 45.0), (100.0, 15.0, 20.0), (100.0, 65.0, 45.0))

# Bohrungen mit Durchmesser 16 mm (Radius 8 mm)
stl.add_cylinder(40.0, 40.0, 8.0, 45.0, segments=12)
stl.add_cylinder(85.0, 40.0, 8.0, 45.0, segments=12)

# Schreibe STL-Datei
stl.write_stl()
print("STL-Datei erstellt: /mnt/c/tmp/stufe_flansch.stl")
