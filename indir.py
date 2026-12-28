from pathlib import Path
import urllib.request,zipfile,io
d=Path('data')
d.mkdir(exist_ok=True)
if not all((d/n).exists() for n in ('train.csv','test.csv')):
    archive=Path('archive.zip')
    if not archive.exists():
        archive=io.BytesIO(urllib.request.urlopen('https://www.kaggle.com/api/v1/datasets/download/teejmahal20/airline-passenger-satisfaction',timeout=100).read())
    with zipfile.ZipFile(archive) as z:
        for n in ('train.csv','test.csv'):
            (d/n).write_bytes(z.read(n))
print('CSV dosyalari hazir.')
