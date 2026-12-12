"""Build the portable source bundle and its no-install results preview."""
from pathlib import Path
import zipfile
import io
from app import MODULES
from batch import bundle

if __name__ == '__main__':
    root=Path(__file__).parent
    with zipfile.ZipFile(root/'AutomotiveLab.zip','w',zipfile.ZIP_DEFLATED) as z:
        for folder in ['','static','templates','projects','tests','reports']:
            for path in (root/folder).iterdir():
                if path.is_file() and path.suffix in {'.py','.html','.js','.css','.md','.txt','.jpg','.bat'}:
                    z.write(path,'AutomotiveLab/'+path.relative_to(root).as_posix())
        with zipfile.ZipFile(io.BytesIO(bundle(MODULES))) as demos:
            z.writestr('AutomotiveLab/Results.html',demos.read('Results.html'))
