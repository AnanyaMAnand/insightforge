from pathlib import Path

root = Path("backend/app")
empty_files = [p for p in sorted(root.rglob("*.py")) if p.stat().st_size == 0]
print("EMPTY_COUNT", len(empty_files))
for p in empty_files:
    print(p)
