"""Prepare a fresh disposable Unity project for the generated check.py data."""
from pathlib import Path
import shutil
import sys

here = Path(__file__).resolve().parent
root = here.parent
project = Path(sys.argv[1]).resolve()
project.mkdir(parents=True, exist_ok=False)
assets = project / 'Assets'
(assets / 'Plugins').mkdir(parents=True)
(project / 'ProjectSettings').mkdir()
(project / 'Packages').mkdir()
(project / 'Packages/manifest.json').write_text('{"dependencies":{}}')
(project / 'ProjectSettings/ProjectVersion.txt').write_text('m_EditorVersion: 2022.3.62f3c1\n')
shutil.copy(root / 'runtime/src/libAccelerated.dylib', assets / 'Plugins')
for script in ['ThreadFitRuntime.cs', 'ThreadFitLayerPair.cs', 'ThreadFitLayers.cs', 'ThreadFitSmoke.cs']:
    shutil.copy(root / 'unity' / script, assets)
shutil.copy(here / 'MacRunner.cs', assets)
shutil.copytree(here / 'Editor', assets / 'Editor')
(assets / 'csc.rsp').write_text('-define:THREADFIT_PLAYER_SMOKE')
