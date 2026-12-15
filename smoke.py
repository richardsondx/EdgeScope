"""Run the built verifier without the checkout or installed Python packages."""
from pathlib import Path
import json, subprocess, tempfile, sys, shutil

root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
    path=Path(td)
    shutil.copy(root/'dist'/'edgescope.pyz',path)
    for name,mode,extra in [('moments','moments',[]),('bins','bins',[]),('cells','band',['--width','1/2'])]:
        shutil.copy(root/'examples'/f'{name}.json',path/'in.json')
        cmd=[sys.executable,'-IS','edgescope.pyz',mode,'in.json',*extra]
        res=subprocess.run(cmd,cwd=td,capture_output=True,check=True)
        assert json.loads(res.stdout)['result']['verdict'].endswith('IF INPUT VALID')
        (path/'in.json').write_text('{"kind": "synthetic", "kind": "externally-enclosed"}')
        bad=subprocess.run(cmd,cwd=td,capture_output=True)
        assert bad.returncode==2 and not bad.stdout
        assert json.loads(bad.stderr)['verdict']=='INVALID INPUT'
print('Three isolated positive controls and three malformed inputs passed.')
