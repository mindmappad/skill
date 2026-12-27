#!/usr/bin/env python3
import argparse
import base64
import json
import re
import sys
import zlib

SITE = 'https://mindmappad.github.io/'
LANGS = ['ko', 'en', 'es', 'pt', 'ja', 'zh', 'fr', 'de', 'id', 'vi']
MARKER = re.compile(r'^(?:[-*+]|\d+[.)])\s+')
HEADING = re.compile(r'^(#{1,6})\s+(.*)$')
LONG_LINK = 6000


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
        node = [label]
        while stack and stack[-1][0] >= indent:
            stack.pop()
        (stack[-1][1] if stack else roots).append(node)
        stack.append((indent, node))
    return roots


def compact(node):
    return node[0] if len(node) == 1 else [node[0], *map(compact, node[1:])]


def make_link(tree, title, lang):
    snapshot = json.dumps([1, 1, tree, 0, title], ensure_ascii=False, separators=(',', ':'))
    deflater = zlib.compressobj(9, zlib.DEFLATED, -15)
    packed = deflater.compress(snapshot.encode('utf-8')) + deflater.flush()
    return f'{SITE}{lang}/#c' + base64.urlsafe_b64encode(packed).decode('ascii').rstrip('=')


def main():
    parser = argparse.ArgumentParser(description='Turn an indented outline into a mind map link.')
    parser.add_argument('file', nargs='?', help='outline file (default: stdin)')
    parser.add_argument('--title', help='map title (default: the root topic)')
    parser.add_argument('--lang', default='en', choices=LANGS, help='editor language (default: en)')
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
    link = make_link(compact(root), (args.title or root[0])[:80], args.lang)
    if len(link) > LONG_LINK:
        print(f'warning: the link is {len(link)} characters long; some chat apps cut long links, so consider fewer or shorter nodes', file=sys.stderr)
    print(link)


if __name__ == '__main__':
    main()
