#!/usr/bin/env python3

import sys
import struct
import math

def verify_stl(filename):
    try:
        with open(filename, 'rb') as f:
            data = f.read()
        
        # Check STL header (80 bytes)
        if len(data) < 84:  # 80 + 4 bytes for face count
            print("FAIL: File too small")
            return False
        
        # Read face count (4 bytes at offset 80)
        face_count = struct.unpack('<I', data[80:84])[0]
        
        # Each face is 50 bytes (12*4 + 4 + 3*4 + 3*4 + 1) = 50
        expected_size = 84 + face_count * 50
        
        if len(data) != expected_size:
            print(f"FAIL: Size mismatch. Expected {expected_size}, got {len(data)}")
            return False
        
        # Basic validation passed
        print("PASS: STL file structure is valid")
        return True
        
    except Exception as e:
        print(f"FAIL: Error reading file - {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python verify_stl.py <stl_file>")
        sys.exit(1)
    
    filename = sys.argv[1]
    if verify_stl(filename):
        sys.exit(0)
    else:
        sys.exit(1)
