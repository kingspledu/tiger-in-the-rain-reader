"""Render the PDFs into a static image reader. Run: python build.py"""
import json
from pathlib import Path
import fitz

root = Path(__file__).parent
out = root / 'docs'
(out / 'images').mkdir(parents=True, exist_ok=True)
books = []
for source in sorted(root.glob('*.pdf')):
    document = fitz.open(source)
    folder = out / 'images' / source.stem
    folder.mkdir(exist_ok=True)
    pages = []
    for number, page in enumerate(document, 1):
        target = folder / f'{number:03}.webp'
        if not target.exists():
            pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
            pix.pil_save(str(target), format='WEBP', quality=88, method=6)
        pages.append(f'images/{source.stem}/{target.name}')
    books.append({'id': source.stem, 'title': source.stem.replace('-', '–'), 'pages': pages})
    print(source.name, len(pages), flush=True)
(out / 'library.json').write_text(json.dumps(books), encoding='utf-8')
print('Total pages:', sum(len(b['pages']) for b in books))
