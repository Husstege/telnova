"""Maintainer tool: split a file into release parts of a fixed size (default 1,572,864,000 bytes, below the 2 GiB limit).
Usage: python split_parts.py <file> [part_bytes]   writes <file>.part1, .part2, ... next to it and prints their SHA-256."""
import sys, hashlib
src = sys.argv[1]; size = int(sys.argv[2]) if len(sys.argv) > 2 else 1_572_864_000
n = 0
with open(src, 'rb') as f:
    while True:
        n += 1; h = hashlib.sha256(); written = 0
        with open(f'{src}.part{n}', 'wb') as out:
            while written < size:
                b = f.read(min(8 << 20, size - written))
                if not b: break
                out.write(b); h.update(b); written += len(b)
        if written == 0:
            import os; os.remove(f'{src}.part{n}'); break
        print(f'{h.hexdigest()}  {src.split("/")[-1]}.part{n}  {written}')
        if written < size: break
