"""Create a deterministic Python zip application with embedded license."""
import hashlib
from pathlib import Path
from zipfile import ZipFile, ZipInfo

base=Path(__file__).resolve().parent
out=base/'dist'/'edgescope.pyz'
out.parent.mkdir(exist_ok=True)
with ZipFile(out,'w') as z:
    z.writestr(ZipInfo('__main__.py'),b'from edgescope.__main__ import main\nraise SystemExit(main())\n')
    for path in [base/'LICENSE',*sorted((base/'edgescope').glob('*.py'))]:
        z.writestr(ZipInfo(path.relative_to(base).as_posix()),path.read_bytes())
print(hashlib.sha256(out.read_bytes()).hexdigest(),out.name)
