"""Builds pictures.json from public-domain highlight paintings in the Met Museum's open access API.

Reddit ended its RSS feeds in November 2026, so the default win pictures now come from the museum.
The script runs daily via GitHub Actions (or by hand) and samples a fresh set each time,
so the pictures rotate. API docs: https://metmuseum.github.io/
"""
import json
import random
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_FILE = ROOT / 'pictures.json'
API = 'https://collectionapi.metmuseum.org/public/collection'
SEARCH = {'q': '*', 'hasImages': 'true', 'isPublicDomain': 'true', 'isHighlight': 'true', 'medium': 'Paintings'}
USER_AGENT = 'sudoku-pictures (+https://github.com/jjkramhoeft/sudoku)'
SAMPLE = 200   # pictures kept per run
# The Met only serves ~600px web images or multi-megabyte originals, so the originals are resized
# through images.weserv.nl (free, CDN-cached); the Met's own web image stays as the fallback.
RESIZE = 'https://images.weserv.nl/?url={}&w=1800&h=1800&fit=inside&we&output=jpg&q=82'
DELAY = 1      # seconds between requests; the API answers 403 when called much faster


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as res:
                return json.load(res)
        except Exception as e:
            print(f'  {url}: attempt {attempt + 1} failed: {e}')
            time.sleep(20 * (attempt + 1))
    return None


def search_ids():
    ids, offset = [], 0
    while True:
        query = urllib.parse.urlencode({**SEARCH, 'limit': 100, 'offset': offset})
        data = get(f'{API}/v1.1/search?{query}')
        page = (data or {}).get('objectIDs') or []
        ids += page
        offset += len(page)
        if not page or offset >= data.get('total', 0):
            return ids
        time.sleep(DELAY)


def to_picture(obj):
    if not obj or not obj.get('isPublicDomain'):
        return None
    small, original = obj.get('primaryImageSmall'), obj.get('primaryImage')
    if not small and not original:
        return None
    title = (obj.get('title') or 'Untitled').strip()
    if obj.get('objectDate'):
        title += f' ({obj["objectDate"]})'
    artist = (obj.get('artistDisplayName') or '').strip()
    return {
        'url': RESIZE.format(urllib.parse.quote(original.removeprefix('https://'), safe='/')) if original else small,
        'small': small or original,
        'link': obj.get('objectURL') or f'https://www.metmuseum.org/art/collection/search/{obj["objectID"]}',
        'title': f'{title}, {artist}' if artist else title,
        'credit': artist or 'The Met',
    }


def main():
    sys.stdout.reconfigure(line_buffering=True)
    ids = search_ids()
    print(f'{len(ids)} matching paintings')
    pictures = []
    for object_id in random.sample(ids, min(SAMPLE, len(ids))):
        time.sleep(DELAY)
        pic = to_picture(get(f'{API}/v1/objects/{object_id}'))
        if pic:
            pictures.append(pic)

    if not pictures:
        sys.exit('Nothing could be fetched; pictures.json left unchanged.')

    out = {
        'updated': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'source': 'The Metropolitan Museum of Art',
        'pictures': pictures,
    }
    OUT_FILE.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'Wrote {len(pictures)} pictures to {OUT_FILE.name}')


if __name__ == '__main__':
    main()
