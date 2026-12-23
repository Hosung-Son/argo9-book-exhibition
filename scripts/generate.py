#!/usr/bin/env python3
"""Generate the Vercel book-exhibition sample from the live a1bbs bstore client.

Reads (read-only) the source bstore index.html + assets folder and writes:
  index.html            existing client, asset/go paths rewritten for Vercel
  data/books.json       743 unique ISBN books (public fields only)
  data/placements.json  zone / dedicated-shelf placement reproduced from source data
  data/assets.json      copied image assets with sha256
  data/seed.json        house-book seed ISBN list (봄봄스쿨·a9press, required)
  data/manifest.json    version, hashes, seed policy
  data/validation.json  gap / validation report
  assets/...            cover/spine/back images + three.min.js + ad image

Seed policy (user direction 2026-12-23): when anyone builds the same 3D
bookstore/exhibition, the default books are always all of our house books
(봄봄스쿨·a9press). Other people's books are added on top of that base.
Generation FAILS if any house book is missing from books/placements.

The Yes24 addon code is never read or written here. Public JSON carries no
addon link; clicks go through /go/<isbn> (see api/go.js).
"""
import argparse
import collections
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys

NODE_EXTRACT = r"""
const fs = require('fs'), vm = require('vm');
const s = fs.readFileSync(process.argv[1], 'utf8');
function extract(name, next) {
  const i = s.indexOf('var ' + name + '=');
  if (i < 0) throw new Error('missing var ' + name);
  const j = s.indexOf('var ' + next, i);
  const ctx = vm.createContext({});
  vm.runInContext(s.slice(i, j), ctx, {timeout: 10000});
  return ctx[name];
}
process.stdout.write(JSON.stringify({
  BOOKS: extract('BOOKS', 'PUB_BOOKS'),
  PUB_BOOKS: extract('PUB_BOOKS', 'CATS'),
  CATS: extract('CATS', 'KINDS'),
}));
"""

HOUSE_PUBLISHERS = {'봄봄스쿨', 'a9press'}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def norm_publisher(p):
    return (p or '').strip().lower()


def is_house(book):
    return bool(book.get('pubShelf')) or norm_publisher(book.get('publisher')) in HOUSE_PUBLISHERS


def rewrite_asset(path):
    if not path:
        return None
    return path.replace('/bstore/assets/', '/assets/')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source-index', required=True)
    ap.add_argument('--source-assets', required=True, help='source bstore assets dir')
    ap.add_argument('--out', required=True, help='sample project root')
    args = ap.parse_args()

    raw = subprocess.run(
        ['node', '-e', NODE_EXTRACT, os.path.abspath(args.source_index)],
        capture_output=True, text=True, check=True).stdout
    src = json.loads(raw)
    books_src, pub_src, cats = src['BOOKS'], src['PUB_BOOKS'], src['CATS']

    isbn_books = [b for b in books_src + pub_src if b.get('isbn')]
    sample_items = [b for b in books_src + pub_src if not b.get('isbn')]
    isbns = [b['isbn'] for b in isbn_books]
    dup = [i for i, c in collections.Counter(isbns).items() if c > 1]

    house = [b for b in isbn_books if is_house(b)]
    seed_isbns = sorted(b['isbn'] for b in house)

    out = args.out
    os.makedirs(os.path.join(out, 'data'), exist_ok=True)
    os.makedirs(os.path.join(out, 'assets', 'books'), exist_ok=True)

    # ---- copy assets (keep original paths: the reused client references them) ----
    copied = []
    for root, _dirs, files in os.walk(args.source_assets):
        for fn in sorted(files):
            sp = os.path.join(root, fn)
            rel = os.path.relpath(sp, args.source_assets)
            dp = os.path.join(out, 'assets', rel)
            os.makedirs(os.path.dirname(dp), exist_ok=True)
            shutil.copyfile(sp, dp)
            data = open(dp, 'rb').read()
            copied.append({'path': '/assets/' + rel.replace(os.sep, '/'),
                           'sha256': sha256_bytes(data), 'bytes': len(data)})
    copied_paths = {c['path'] for c in copied}

    # ---- books.json ----
    books, missing_files = [], []
    for b in isbn_books:
        images = {
            'cover': rewrite_asset(b.get('coverImage')),
            'spine': rewrite_asset(b.get('spineImage')),
            'back': rewrite_asset(b.get('backImage')),
            'spineSource': b.get('spineSource'),
        }
        for kind in ('cover', 'spine', 'back'):
            if images[kind] and images[kind] not in copied_paths:
                missing_files.append({'isbn': b['isbn'], 'kind': kind, 'path': images[kind]})
                images[kind] = None
        gaps = list(b.get('missing') or [])
        books.append({
            'isbn': b['isbn'],
            'kind': b.get('kind') or 'book',
            'title': b.get('t'), 'author': b.get('a'),
            'publisher': b.get('publisher'),
            'publishedAt': b.get('y') or None,
            'category': b.get('cat') or None,
            'categoryPath': b.get('categoryPath'),
            'priceKrw': b.get('salePrice') if b.get('salePrice') is not None else b.get('price'),
            'listPriceKrw': b.get('listPrice'),
            'pages': b.get('pageCount'),
            'dimensionsMm': {
                'width': b.get('widthMm'), 'height': b.get('heightMm'),
                'depth': b.get('depthMm'),
                'measured': bool(b.get('widthMm') and b.get('heightMm') and b.get('depthMm')),
            },
            'images': images,
            'yes24': {'productNo': None, 'rank': b.get('rank')},
            'houseBook': is_house(b),
            'seed': is_house(b),
            'gaps': gaps,
        })
    books.sort(key=lambda x: (0, x['yes24']['rank']) if x['yes24']['rank'] else (1, x['isbn']))

    # ---- placements.json ----
    # Reproduced from source fields only: zone (베스트셀러/확장 진열대),
    # dedicated house shelves (봄봄스쿨/a9press). Per-copy counts are computed
    # by the client placement algorithm at runtime (displayQty is 0 in source
    # data), so copies is null here rather than invented.
    def slot(b):
        return {'isbn': b['isbn'], 'copies': None, 'display': 'spine',
                'rank': b.get('rank'), 'category': b.get('cat') or None}

    shelves = []
    for zone in ('베스트셀러 진열대', '확장 진열대'):
        items = sorted([b for b in isbn_books if b.get('zone') == zone],
                       key=lambda b: b.get('rank') or 0)
        shelves.append({'shelfId': 'zone-' + zone, 'name': zone, 'kind': 'zone',
                        'levels': [{'level': 1, 'slots': [slot(b) for b in items]}]})
    for pub_name, key in (('봄봄스쿨 전용 서가', '봄봄스쿨'), ('a9press 전용 서가', 'a9press')):
        items = [b for b in house if norm_publisher(b.get('publisher')) == key]
        items.sort(key=lambda b: b.get('y') or '', reverse=True)
        shelves.append({'shelfId': 'house-' + key, 'name': pub_name, 'kind': 'house',
                        'seed': True,
                        'levels': [{'level': 1, 'slots': [slot(b) for b in items]}]})
    placed = [s['isbn'] for sh in shelves for lv in sh['levels'] for s in lv['slots']]

    placements = {
        'schemaVersion': 1,
        'copyCountNote': '진열 총 권수(6,241권)는 클라이언트 배치 알고리즘이 실행 시 계산한다. '
                         '원본 데이터의 displayQty는 전부 0이라 권별 복본 수는 지어내지 않고 copies=null로 둔다.',
        'shelves': shelves,
    }

    # ---- seed validation: house books are required, generation fails without them ----
    errors = []
    if dup:
        errors.append(f'duplicate ISBNs: {dup[:10]}')
    if len(isbn_books) != 743:
        errors.append(f'expected 743 ISBN books, got {len(isbn_books)}')
    book_isbn_set, placed_set = set(isbns), set(placed)
    missing_seed_books = [i for i in seed_isbns if i not in book_isbn_set]
    missing_seed_placed = [i for i in seed_isbns if i not in placed_set]
    if not seed_isbns:
        errors.append('seed policy violated: no house books (봄봄스쿨·a9press) in source')
    if missing_seed_books:
        errors.append(f'seed policy violated: {len(missing_seed_books)} house books missing from books.json')
    if missing_seed_placed:
        errors.append(f'seed policy violated: {len(missing_seed_placed)} house books missing from placements.json')
    if missing_files:
        errors.append(f'{len(missing_files)} referenced image files missing in source assets')

    validation = {
        'schemaVersion': 1,
        'ok': not errors,
        'errors': errors,
        'counts': {
            'isbnBooks': len(isbn_books),
            'uniqueIsbn': len(book_isbn_set),
            'houseBooksSeed': len(seed_isbns),
            'houseByPublisher': dict(collections.Counter(
                '봄봄스쿨' if norm_publisher(b.get('publisher')) == '봄봄스쿨' else 'a9press'
                for b in house)),
            'placedSlots': len(placed),
            'sampleItemsExcludedFromBooksJson': len(sample_items),
            'assetsCopied': len(copied),
            'assetsBytes': sum(c['bytes'] for c in copied),
        },
        'gaps': {
            'noCover': sum(1 for b in books if not b['images']['cover']),
            'noSpineImage': sum(1 for b in books if not b['images']['spine']),
            'generatedSpine': sum(1 for b in books if b['images']['spineSource'] == 'generated'),
            'realSpine': sum(1 for b in books if b['images']['spineSource'] == 'real'),
            'noBack': sum(1 for b in books if not b['images']['back']),
            'noDimensions': sum(1 for b in books if not b['dimensionsMm']['measured']),
            'noYes24ProductNo': sum(1 for b in books if not b['yes24']['productNo']),
        },
        'missingImageFiles': missing_files[:50],
        'categories': cats,
        'limitations': [
            'Yes24 상품번호가 원본 데이터에 없어 yes24.productNo=null. /go/<isbn>는 애드온 환경변수가 있어도 상품번호가 없으면 a1bbs 폴백으로 이동한다.',
            '권별 진열 복본 수는 원본에 없어 placements copies=null. 총 6,241권은 클라이언트 실행 시 계산값이다.',
            '샘플 상품 7개(굿즈·전자책·강의·서비스)는 ISBN이 없어 books.json에서 제외했다. 화면 클라이언트에는 그대로 들어 있다.',
        ],
    }

    def write_json(rel, obj):
        p = os.path.join(out, rel)
        text = json.dumps(obj, ensure_ascii=False, indent=1)
        open(p, 'w', encoding='utf-8').write(text + '\n')
        return sha256_bytes((text + '\n').encode('utf-8')), len(text.encode('utf-8'))

    books_doc = {'schemaVersion': 1, 'books': books}
    assets_doc = {'schemaVersion': 1, 'assets': copied,
                  'note': '원본 클라이언트 경로(/assets/books/...)를 유지했다. 해시는 각 항목 sha256 참조.'}
    seed_doc = {'schemaVersion': 1, 'policy': 'house-books-required',
                'source': '봄봄스쿨·a9press', 'count': len(seed_isbns),
                'isbns': seed_isbns,
                'note': '다른 사람이 같은 전시장/서점을 만들 때 기본 책은 무조건 우리 책 전부로 채운다. '
                        '입점자 책은 이 기본 진열 위에 추가된다. 삭제 가능 여부는 미정이라 잠금 UI는 만들지 않았다.'}

    os.makedirs(os.path.join(out, 'api'), exist_ok=True)
    write_json('api/books-index.json',
               {b['isbn']: b['yes24']['productNo'] for b in books})
    hb, bb = write_json('data/books.json', books_doc)
    hp, bp = write_json('data/placements.json', placements)
    ha, ba = write_json('data/assets.json', assets_doc)
    hs, _bs = write_json('data/seed.json', seed_doc)
    write_json('data/validation.json', validation)

    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
    version = now.strftime('%Y%m%d-%H%M%S') + '-' + hb[:7]
    manifest = {
        'schemaVersion': 1,
        'exhibitionId': 'bstore-main',
        'version': version,
        'generatedAt': now.isoformat(timespec='seconds'),
        'source': 'a1bbs bstore client snapshot (read-only extraction)',
        'clientMode': 'sample-v0: existing bstore client reused, renders from embedded data; '
                      'JSON files are generated and served alongside (not yet JSON-driven rendering)',
        'seed': {'policy': 'house-books-required', 'source': '봄봄스쿨·a9press',
                 'count': len(seed_isbns), 'path': '/data/seed.json', 'sha256': hs},
        'books': {'path': '/data/books.json', 'count': len(books), 'sha256': hb, 'bytes': bb},
        'placements': {'path': '/data/placements.json', 'slots': len(placed),
                       'displayCopiesClientComputed': 6241, 'sha256': hp, 'bytes': bp},
        'assets': {'path': '/data/assets.json', 'count': len(copied),
                   'totalBytes': sum(c['bytes'] for c in copied), 'sha256': ha, 'bytes': ba},
        'validation': {'path': '/data/validation.json', 'ok': validation['ok']},
    }
    write_json('data/manifest.json', manifest)

    # ---- index.html: reuse client, rewrite paths for Vercel root ----
    html = open(args.source_index, encoding='utf-8').read()
    html = html.replace('/bstore/assets/', '/assets/')
    html = html.replace('https://a1bbs.com/go/', '/go/')
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(html)

    print(json.dumps({'version': version, 'ok': validation['ok'],
                      'counts': validation['counts'], 'gaps': validation['gaps'],
                      'errors': errors}, ensure_ascii=False, indent=1))
    return 0 if validation['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
