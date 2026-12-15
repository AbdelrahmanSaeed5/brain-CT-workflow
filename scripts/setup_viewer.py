"""Fetch the pinned, integrity-checked browser bundle. No runtime CDN required."""
from pathlib import Path
import base64, hashlib, io, tarfile, urllib.request, urllib.parse
VERSION = '0.69.0'
INTEGRITY = 'YMjQvJgD1W2b7DuoxkwlC4VxbrgIePRJ5qyQzXKxi2v2MBVg285P/CIQyg46oDDGDIcaNlbd+MhtO/edMbXJkA=='
root = Path(__file__).resolve().parents[1]

def install(payload=None):
    if payload is None:
        payload = urllib.request.urlopen(f'https://registry.npmjs.org/@niivue/niivue/-/niivue-{VERSION}.tgz',timeout=60).read()
    if base64.b64encode(hashlib.sha512(payload).digest()).decode() != INTEGRITY:
        raise RuntimeError('NiiVue package integrity mismatch')
    archive = tarfile.open(fileobj=io.BytesIO(payload),mode='r:gz')
    encoded = archive.extractfile('package/build/index.min.js').read().decode()
    # This release publishes its standalone ESM bundle as a URL-encoded export.
    if not encoded.startswith('export const esm = "'):
        raise RuntimeError('Unexpected bundle format')
    bundle = urllib.parse.unquote(encoded.split('"',2)[1])
    vendor = root/'demo/static/vendor'; vendor.mkdir(exist_ok=True)
    (vendor/'niivue.js').write_text(bundle,encoding='utf-8')
    print(f'NiiVue {VERSION} installed locally and SHA-512 verified')

if __name__ == '__main__': install()
