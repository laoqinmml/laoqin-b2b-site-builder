"""Audit links in built HTML without third-party dependencies or network requests."""
import argparse
from collections import Counter, deque
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.ids, self.links = set(), []
        self.in_main = False
        self.base = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('id'):
            self.ids.add(attrs['id'])
        if tag == 'a' and attrs.get('name'):
            self.ids.add(attrs['name'])
        if tag == 'main':
            self.in_main = True
        if tag == 'base' and self.base is None:
            self.base = attrs.get('href')
        if tag == 'a' and attrs.get('href'):
            self.links.append((attrs['href'], self.in_main))

    def handle_endtag(self, tag):
        if tag == 'main':
            self.in_main = False


def audit(root, sites, prefixes, max_depth):
    pages, aliases = {}, {}
    for file in sorted(root.rglob('*.html')):
        rel = file.relative_to(root).as_posix()
        route = '/' + rel
        if rel == 'index.html' or rel.endswith('/index.html'):
            canonical = route[:-10]
            aliases[canonical.rstrip('/') or '/'] = canonical
        else:
            canonical = route
            aliases[route[:-5]] = canonical
        aliases[route] = canonical
        aliases[canonical] = canonical
        pages[canonical] = Page(file.read_text(encoding='utf-8'))
    if '/' not in pages:
        raise ValueError('Build must contain index.html at its root')

    hosts = {urlsplit(site).netloc.lower() for site in sites}
    graph = {route: set() for route in pages}
    incoming, errors = Counter(), []
    for route, page in pages.items():
        targets = set()
        base = urljoin(sites[0].rstrip('/') + route, page.base or '')
        for href, in_main in page.links:
            url = urlsplit(urljoin(base, href))
            if url.scheme not in ('http', 'https') or url.netloc.lower() not in hosts:
                continue
            dest = unquote(url.path) or '/'
            target = aliases.get(dest)
            if target:
                if url.fragment and unquote(url.fragment) not in pages[target].ids:
                    errors.append({'source': route, 'href': href, 'error': 'missing_fragment'})
                if in_main and target != route:
                    targets.add(target)
                    graph[route].add(target)
            else:
                asset = (root / dest.lstrip('/')).resolve()
                if not asset.is_relative_to(root) or not asset.is_file():
                    errors.append({'source': route, 'href': href, 'error': 'missing_target'})
        incoming.update(targets)

    depth, queue = {'/': 0}, deque(['/'])
    while queue:
        source = queue.popleft()
        for target in sorted(graph[source]):
            if target not in depth:
                depth[target] = depth[source] + 1
                queue.append(target)
    products = sorted(route for route in pages if any(
        route.startswith(prefix) and route not in (prefix, prefix + 'index.html')
        for prefix in prefixes))
    for route in products:
        if not incoming[route]:
            errors.append({'source': route, 'error': 'no_incoming_main_content_link'})
        if route not in depth or depth[route] > max_depth:
            errors.append({'source': route, 'error': 'product_exceeds_click_depth', 'depth': depth.get(route)})
    return {
        'pages_checked': len(pages), 'product_pages': len(products),
        'errors': errors,
        'max_product_click_depth': max((depth.get(r, 0) for r in products), default=None),
        'unreachable_product_pages': [r for r in products if r not in depth],
        'pages': [{'url': r, 'inbound_pages_main_content': incoming[r],
                   'clicks_from_home_main_content': depth.get(r)} for r in sorted(pages)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--site', action='append', required=True, help='Canonical origin; repeat for aliases')
    parser.add_argument('--product-prefix', action='append', default=[])
    parser.add_argument('--max-depth', type=int, default=3)
    parser.add_argument('--json', type=Path, help='Write full report outside the public build')
    args = parser.parse_args()
    for site in args.site:
        parsed = urlsplit(site)
        if parsed.scheme not in ('http', 'https') or not parsed.netloc or parsed.path not in ('', '/') or parsed.query or parsed.fragment:
            parser.error('--site must be an HTTP(S) origin without a path, query or fragment')
    if args.max_depth < 1:
        parser.error('--max-depth must be positive')
    prefixes = ['/' + p.strip('/') + '/' for p in args.product_prefix]
    root = args.directory.resolve()
    if args.json and args.json.resolve().is_relative_to(root):
        parser.error('--json report must be outside the public build')
    try:
        report = audit(root, args.site, prefixes, args.max_depth)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in report.items() if k != 'pages'}, ensure_ascii=False))
    return bool(report['errors'])


if __name__ == '__main__':
    raise SystemExit(main())
