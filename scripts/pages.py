#!/usr/bin/env python3
"""Build a static web root and optionally push the generated gh-pages branch."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from publish import publish

CLT = Path('/Library/Developer/CommandLineTools/usr/bin/git')
GIT = str(CLT) if sys.platform=='darwin' and CLT.is_file() and shutil.which('git')=='/usr/bin/git' else 'git'


def git(directory,*args):
    return subprocess.check_output([GIT,'-C',directory,*args],text=True).strip()


def build(folder):
    folder.mkdir(parents=True,exist_ok=True)
    if any(folder.iterdir()):
        raise ValueError('Use an empty staging directory.')
    publish(ROOT/'assets',folder,False)
    publish(ROOT/'assets',folder,True)
    for name in ('NOTICE.md','LICENSE'):
        shutil.copyfile(ROOT/name,folder/name)
    (folder/'.nojekyll').touch()
    (folder/'primrose-edition.txt').write_text(git(ROOT,'rev-parse','HEAD')+'\n')
    for name in ('map.html','index.html','vendor/pdfjs/pdf.min.js','vendor/pdfjs/pdf.worker.min.js','vendor/pdfjs/LICENSE.txt'):
        if not (folder/name).is_file():
            raise ValueError('Missing '+name)
    files = [p for p in folder.rglob('*') if p.is_file()]
    size = sum(p.stat().st_size for p in files)
    if size>=1_000_000_000 or any(p.stat().st_size>=100_000_000 for p in files):
        raise ValueError('Check GitHub Pages and Git file limits.')
    print(f'Built {len(files)} files ({size/1e6:.1f} MB) at {folder}',flush=True)


def deploy(folder):
    if git(ROOT,'status','--porcelain','--untracked-files=normal','--','web','assets','compiler','templates','publish.py'):
        raise ValueError('Commit the site inputs first.')
    remote = git(ROOT,'remote','get-url','origin')
    # The system default for a new repository can differ from the checkout.
    object_format = git(ROOT,'rev-parse','--show-object-format')
    git(folder,'init','--quiet','--object-format='+object_format,'-b','gh-pages')
    git(folder,'remote','add','origin',remote)
    if git(folder,'ls-remote','--heads','origin','gh-pages'):
        git(folder,'fetch','--depth=1','origin','gh-pages')
        git(folder,'cat-file','-e','FETCH_HEAD:primrose-edition.txt')
        git(folder,'update-ref','refs/heads/gh-pages','FETCH_HEAD')
    git(folder,'add','-f','--','.')
    if git(folder,'diff','--cached','--name-only'):
        git(folder,'commit','--quiet','-m','Publish Primrose '+git(ROOT,'rev-parse','--short','HEAD'))
        git(folder,'push','origin','HEAD:refs/heads/gh-pages')
    if git(folder,'ls-remote','origin','refs/heads/gh-pages').split()[0]!=git(folder,'rev-parse','HEAD'):
        raise ValueError('Could not verify the published branch.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--output',type=Path,help='build locally into an empty folder')
    mode.add_argument('--deploy',action='store_true',help='push only the generated site to origin/gh-pages')
    args=parser.parse_args()
    try:
        if args.output:
            build(args.output)
        else:
            with tempfile.TemporaryDirectory(prefix='primrose-pages-') as temp:
                build(Path(temp))
                deploy(Path(temp))
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1,f'Pages build failed: {exc}\n')
