"""Copy the verified static game to the native target's folder resource."""
from pathlib import Path
from shutil import copyfile
root = Path(__file__).resolve().parent.parent
destination = root / 'ios/DogPuzzleWorld/Web'
destination.mkdir(parents=True, exist_ok=True)
for file in (root/'dist').iterdir():
    if file.is_file() and not file.name.startswith('qa-'):
        copyfile(file, destination / file.name)
