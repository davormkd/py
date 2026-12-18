#!/usr/bin/env python3

import struct
import math
from collections import defaultdict

def create_stl_file(filename, triangles):
    """
    Erstellt eine binäre STL-Datei mit den gegebenen Dreiecken.
    
    Args:
        filename (str): Name der Ausgabedatei
        triangles (list): Liste von Dreiecken, jedes Dreieck ist ein Tuple aus:
                          ((x1, y1, z1), (x2, y2, z2), (x3, y3, z3))
    """
    # Header: 80 Bytes
    header = b'\x00' * 80
    
    # Anzahl der Dreiecke als uint32
    num_triangles = len(triangles)
    
    with open(filename, 'wb') as f:
        f.write(header)
        f.write(struct.pack('<I', num_triangles))
        
        for triangle in triangles:
            # Normalvektor (3 floats) - für einfache Triangulation einfach nach außen
            normal = (0.0, 0.0, 1.0)  # Beispiel: senkrecht nach oben
            
            # Eckpunkte
            v1, v2, v3 = triangle
            
            # Schreibe Dreieck
            f.write(struct.pack('<fff', *normal))
            f.write(struct.pack('<fff', *v1))
            f.write(struct.pack('<fff', *v2))
            f.write(struct.pack('<fff', *v3))
            
            # Attribute (uint16)
            f.write(struct.pack('<H', 0))

    # Selbstcheck: Dateigröße überprüfen
    with open(filename, 'rb') as f:
        data = f.read()
        expected_size = 84 + 50 * num_triangles
        actual_size = len(data)
        
        if actual_size == expected_size:
            print(f"Dateigröße OK: {actual_size} Bytes (erwartet: {expected_size})")
        else:
            print(f"Warnung: Dateigröße stimmt nicht überein! Erwartet: {expected_size}, Tatsächlich: {actual_size}")

    # Bounding Box berechnen
    if triangles:
        all_points = [point for triangle in triangles for point in triangle]
        min_x = min(p[0] for p in all_points)
        max_x = max(p[0] for p in all_points)
        min_y = min(p[1] for p in all_points)
        max_y = max(p[1] for p in all_points)
        min_z = min(p[2] for p in all_points)
        max_z = max(p[2] for p in all_points)
        
        print(f"Bounding Box: X[{min_x:.1f}, {max_x:.1f}], Y[{min_y:.1f}, {max_y:.1f}], Z[{min_z:.1f}, {max_z:.1f}]")

# Erstelle Grundplatte: x in [0, 120], y in [0, 80], z in [0, 20] mm
base_triangles = [
    ((0.0, 0.0, 0.0), (120.0, 0.0, 0.0), (0.0, 80.0, 0.0)),
    ((120.0, 0.0, 0.0), (120.0, 80.0, 0.0), (0.0, 80.0, 0.0))
]

# Erstelle Aufgesetzter Block (Stufe): x in [20, 100], y in [15, 65], z in [20, 45] mm
stufe_triangles = [
    # Unterseite (z=20)
    ((20.0, 15.0, 20.0), (100.0, 15.0, 20.0), (20.0, 65.0, 20.0)),
    ((100.0, 15.0, 20.0), (100.0, 65.0, 20.0), (20.0, 65.0, 20.0)),
    
    # Oberseite (z=45)
    ((20.0, 15.0, 45.0), (100.0, 15.0, 45.0), (20.0, 65.0, 45.0)),
    ((100.0, 15.0, 45.0), (100.0, 65.0, 45.0), (20.0, 65.0, 45.0)),
    
    # Seitenflächen
    ((20.0, 15.0, 20.0), (20.0, 15.0, 45.0), (100.0, 15.0, 20.0)),
    ((100.0, 15.0, 45.0), (100.0, 15.0, 20.0), (100.0, 65.0, 45.0)),
]

# Bohrungen als zylindrische Flächen (vereinfacht als viele kleine Dreiecke)
def create_cylinder_triangles(center_x, center_y, radius, height, segments=16):
    triangles = []
    
    # Erstelle die Seitenflächen des Zylinders
    for i in range(segments):
        angle1 = 2 * math.pi * i / segments
        angle2 = 2 * math.pi * (i + 1) / segments
        
        x1 = center_x + radius * math.cos(angle1)
        y1 = center_y + radius * math.sin(angle1)
        z1 = 0.0
        
        x2 = center_x + radius * math.cos(angle2)
        y2 = center_y + radius * math.sin(angle2)
        z2 = 0.0
        
        x3 = center_x + radius * math.cos(angle2)
        y3 = center_y + radius * math.sin(angle2)
        z3 = height
        
        x4 = center_x + radius * math.cos(angle1)
        y4 = center_y + radius * math.sin(angle1)
        z4 = height
        
        # Zwei Dreiecke pro Segment (Seitenfläche)
        triangles.append(((x1, y1, z1), (x2, y2, z2), (x3, y3, z3)))
        triangles.append(((x1, y1, z1), (x3, y3, z3), (x4, y4, z4)))
    
    return triangles

# Bohrungen mit Durchmesser 16 mm (Radius 8 mm)
cylinder1 = create_cylinder_triangles(40.0, 40.0, 8.0, 45.0, segments=12)
cylinder2 = create_cylinder_triangles(85.0, 40.0, 8.0, 45.0, segments=12)

# Alle Dreiecke kombinieren
all_triangles = base_triangles + stufe_triangles + cylinder1 + cylinder2

# Kantenpaar-Zählung für Manifold-Check
edge_count = defaultdict(int)
for triangle in all_triangles:
    v1, v2, v3 = triangle
    # Kanten als Tupel von Punkten (sortiert, um Richtungsunabhängigkeit zu gewährleisten)
    edges = [
        tuple(sorted([v1, v2])),
        tuple(sorted([v2, v3])),
        tuple(sorted([v3, v1]))
    ]
    
    for edge in edges:
        edge_count[edge] += 1

# Überprüfe, ob alle Kanten genau zweimal vorkommen (manifold)
manifold_ok = all(count == 2 for count in edge_count.values())
if manifold_ok:
    print("Manifold-Check OK: Alle Kanten treten genau zweimal auf")
else:
    print("Warnung: Nicht-manifold Geometrie gefunden!")
    non_manifold_edges = [edge for edge, count in edge_count.items() if count != 2]
    print(f"Nicht-manifold Kanten: {len(non_manifold_edges)}")

create_stl_file('/mnt/c/tmp/stufe_flansch.stl', all_triangles)
print("STL-Datei erstellt: /mnt/c/tmp/stufe_flansch.stl")
