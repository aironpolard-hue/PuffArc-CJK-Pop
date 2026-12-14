"""Fetch and verify the nine OFL inputs recorded in the distribution."""
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from urllib.parse import quote
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
LICENSES = ROOT / '商用成品' / 'Licenses'
GOOGLE_FONTS_REV = '97b86ff6f36da243cc5de16185f9e82eebec2970'


def prepare():
    records = (LICENSES / 'NOTICE.txt').read_text(encoding='utf-8').strip().split('\n\n')[2:]
    if len(records) != 9:
        raise ValueError('Expected nine upstream font entries in NOTICE.txt')
    for record in records:
        filename, version, page, checksum = record.splitlines()
        if '/releases/tag/' in page:
            key = 'KNBobohei'
            url = page.replace('/releases/tag/', '/releases/download/') + '/' + quote(filename)
        else:
            key = page.rsplit('/', 1)[1]
            url = f'https://raw.githubusercontent.com/google/fonts/{GOOGLE_FONTS_REV}/ofl/{key}/{quote(filename)}'
        folder = ROOT / '研究' / '候选' / key
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / filename
        if target.is_file():
            data = target.read_bytes()
        else:
            with urlopen(url, timeout=90) as response:
                data = response.read()
        if 'SHA256 ' + sha256(data).hexdigest() != checksum:
            raise ValueError(f'SHA-256 mismatch. Place {version} at {target} and retry.')
        if not target.exists():
            target.write_bytes(data)
        copyfile(LICENSES / f'{key}-OFL.txt', folder / 'OFL.txt')
        print('Verified:', filename)


if __name__ == '__main__':
    prepare()
