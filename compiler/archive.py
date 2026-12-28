"""Cache pinned publisher PDFs without replacing an existing local edition."""
import hashlib
import shutil
from pathlib import Path
import subprocess
import tempfile


def cached_pdf(cache, doc, fetch=False):
    url = doc.get('capture',doc['url'])
    path = cache/doc['url'].split('/')[-1]

    def verify(file):
        if hashlib.sha256(file.read_bytes()).hexdigest() != doc['sha256']:
            raise ValueError(f'Checksum mismatch for {path.name}. Review the edition before replacing.')

    if not path.exists() and fetch:
        cache.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            target = Path(tmp)/path.name
            subprocess.run(['curl','-fsSL','--proto','=https','--max-time','120',
                            '-o',str(target),url], check=True)
            verify(target)
            target.rename(path)
    verify(path)
    return path


def pages(path):
    """Poppler uses form feeds to separate pages, including empty ones."""
    if path.suffix == '.txt':
        text = path.read_text(encoding='utf-8')
    elif shutil.which('pdftotext'):
        text = subprocess.run(['pdftotext', '-', '-'], input=path.read_bytes(),
                              stdout=subprocess.PIPE, check=True).stdout.decode('utf-8')
    else:
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ValueError('Install pypdf or pdftotext to read PDFs') from None
        return [p.extract_text() for p in PdfReader(str(path)).pages]
    result = text.split('\f')
    if not result[-1].strip():
        result.pop()
    return result
