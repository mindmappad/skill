#!/usr/bin/env python3
import argparse
import base64
import json
import os
import re
import ssl
import sys
import urllib.parse
import urllib.request
import webbrowser
import zlib

SITE = 'https://mindmappad.com/'
LANGS = ['ko', 'en', 'es', 'pt', 'ja', 'zh', 'fr', 'de', 'id', 'vi']
MARKER = re.compile(r'^(?:[-*+]|\d+[.)])\s+')
HEADING = re.compile(r'^(#{1,6})\s+(.*)$')
PICTURE = re.compile(r'^!\[[^\]]*\]\((https?://\S+)\)\s*(.*)$')
LINKED = re.compile(r'^\[(.+)\]\((https?://\S+)\)$')
RADIAL = 5
LONG_LINK = 6000
UPLOAD_TIMEOUT = 10
GCM_REDUCTION = 0xe1 << 120


def parse_lines(text):
    rows = []
    heading_depth = -1
    for raw in text.expandtabs(4).splitlines():
        line = raw.rstrip()
        if not line.strip():
            continue
        heading = HEADING.match(line.strip())
        if heading:
            heading_depth = len(heading.group(1)) - 1
            rows.append((heading_depth * 1000, heading.group(2).strip()))
            continue
        indent = len(line) - len(line.lstrip())
        label = MARKER.sub('', line.strip()).strip()
        if label:
            rows.append(((heading_depth + 1) * 1000 + indent, label))
    return rows


def build_tree(rows):
    roots = []
    stack = []
    for indent, label in rows:
        node = make_node(label)
        while stack and stack[-1][0] >= indent:
            stack.pop()
        (stack[-1][1] if stack else roots).append(node)
        stack.append((indent, node))
    return roots


def make_node(label):
    attrs = {}
    picture = PICTURE.match(label)
    if picture:
        attrs['m'], label = picture.group(1), picture.group(2)
    linked = LINKED.match(label)
    if linked:
        label, attrs['l'] = linked.group(1), linked.group(2)
    return [label, attrs] if attrs else [label]


def compact(node):
    return node[0] if len(node) == 1 else [node[0], *(part if isinstance(part, dict) else compact(part) for part in node[1:])]


def pack(tree, title):
    snapshot = json.dumps([1, 1, tree, RADIAL, title], ensure_ascii=False, separators=(',', ':'))
    deflater = zlib.compressobj(9, zlib.DEFLATED, -15)
    return deflater.compress(snapshot.encode('utf-8')) + deflater.flush()


def encode(data):
    return base64.urlsafe_b64encode(data).decode('ascii').rstrip('=')


def long_link(packed, lang):
    return f'{SITE}{lang}/#c' + encode(packed)


def xtime(value):
    return ((value << 1) ^ 0x1b) & 0xff if value & 0x80 else value << 1


def rotate(value, count):
    return ((value << count) | (value >> (8 - count))) & 0xff


def make_sbox():
    box = [0x63] * 256
    p = q = 1
    while True:
        p ^= xtime(p)
        q ^= q << 1
        q ^= q << 2
        q ^= q << 4
        q &= 0xff
        if q & 0x80:
            q ^= 0x09
        box[p] = q ^ rotate(q, 1) ^ rotate(q, 2) ^ rotate(q, 3) ^ rotate(q, 4) ^ 0x63
        if p == 1:
            return box


SBOX = make_sbox()


def expand_key(key):
    words = [list(key[i:i + 4]) for i in range(0, 16, 4)]
    constant = 1
    for i in range(4, 44):
        word = words[i - 1]
        if i % 4 == 0:
            word = [SBOX[b] for b in word[1:] + word[:1]]
            word[0] ^= constant
            constant = xtime(constant)
        words.append([a ^ b for a, b in zip(words[i - 4], word)])
    return [sum(words[i:i + 4], []) for i in range(0, 44, 4)]


def encrypt_block(round_keys, block):
    state = [a ^ b for a, b in zip(block, round_keys[0])]
    for round_index in range(1, 11):
        state = [SBOX[state[(i + 4 * (i % 4)) % 16]] for i in range(16)]
        if round_index < 10:
            mixed = []
            for start in range(0, 16, 4):
                column = state[start:start + 4]
                total = column[0] ^ column[1] ^ column[2] ^ column[3]
                mixed += [column[i] ^ total ^ xtime(column[i] ^ column[(i + 1) % 4]) for i in range(4)]
            state = mixed
        state = [a ^ b for a, b in zip(state, round_keys[round_index])]
    return bytes(state)


def gcm_multiply(x, y):
    product = 0
    for bit in range(127, -1, -1):
        if (x >> bit) & 1:
            product ^= y
        y = (y >> 1) ^ (GCM_REDUCTION if y & 1 else 0)
    return product


def seal(key, plain):
    round_keys = expand_key(key)
    counter_block = lambda counter: encrypt_block(round_keys, bytes(12) + counter.to_bytes(4, 'big'))
    cipher = bytearray()
    for start in range(0, len(plain), 16):
        chunk = plain[start:start + 16]
        cipher += bytes(a ^ b for a, b in zip(chunk, counter_block(start // 16 + 2)))
    hash_key = int.from_bytes(encrypt_block(round_keys, bytes(16)), 'big')
    digest = 0
    for start in range(0, len(cipher), 16):
        digest = gcm_multiply(digest ^ int.from_bytes(bytes(cipher[start:start + 16]).ljust(16, b'\0'), 'big'), hash_key)
    digest = gcm_multiply(digest ^ (len(cipher) * 8), hash_key)
    return bytes(cipher) + (digest ^ int.from_bytes(counter_block(1), 'big')).to_bytes(16, 'big')


def short_link(packed, title):
    secret = os.urandom(16)
    body = urllib.parse.urlencode({'d': 'k' + encode(seal(secret, b'c' + packed)), 't': title}).encode('ascii')
    request = urllib.request.Request(SITE + 'api/s', data=body, headers={'Origin': SITE.rstrip('/'), 'User-Agent': 'mindmappad-skill'})
    context = ssl.create_default_context()
    context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    with urllib.request.urlopen(request, timeout=UPLOAD_TIMEOUT, context=context) as response:
        return f"{SITE}s/{json.load(response)['id']}#{encode(secret)}"


def can_open():
    if os.environ.get('SSH_CONNECTION') or os.environ.get('CI'):
        return False
    return sys.platform in ('darwin', 'win32') or bool(os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY'))


def open_link(link):
    try:
        return can_open() and webbrowser.open(link)
    except webbrowser.Error:
        return False


def main():
    parser = argparse.ArgumentParser(description='Turn an indented outline into a mind map link.')
    parser.add_argument('file', nargs='?', help='outline file (default: stdin)')
    parser.add_argument('--title', help='map title (default: the root topic)')
    parser.add_argument('--lang', default='en', choices=LANGS, help='editor language of the long link (default: en); a short link follows the browser language')
    parser.add_argument('--long', action='store_true', help='store nothing on the server; put the whole map in a long link')
    parser.add_argument('--no-open', action='store_true', help='only print the link; do not open it in the default browser')
    args = parser.parse_args()

    text = open(args.file, encoding='utf-8').read() if args.file else sys.stdin.read()
    roots = build_tree(parse_lines(text))
    if not roots:
        sys.exit('error: the outline is empty')
    if len(roots) > 1:
        if not args.title:
            sys.exit('error: the outline has several top-level lines; indent everything under one root line or pass --title')
        roots = [[args.title, *roots]]

    root = roots[0]
    title = (args.title or root[0])[:80]
    packed = pack(compact(root), title)
    link = long_link(packed, args.lang)
    if not args.long:
        try:
            link = short_link(packed, title)
        except (OSError, ValueError, KeyError):
            print('warning: the short link could not be made, so this is the long link', file=sys.stderr)
    if len(link) > LONG_LINK:
        print(f'warning: the link is {len(link)} characters long; some chat apps cut long links, so consider fewer or shorter nodes', file=sys.stderr)
    print(link)
    if not args.no_open:
        print('opened in the default browser' if open_link(link) else 'not opened: no desktop browser here, so share the link instead', file=sys.stderr)


if __name__ == '__main__':
    main()
