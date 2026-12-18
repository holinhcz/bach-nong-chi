"""Use the common exporter with this folder's build.py and catalogue."""
from pathlib import Path
exporter = Path(__file__).resolve().parent.parent / 'ngoi-bac' / 'parts.py'
exec(compile(exporter.read_text(), str(exporter), 'exec'))
