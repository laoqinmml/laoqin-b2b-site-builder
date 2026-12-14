import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('internal_links', Path(__file__).with_name('audit-internal-links.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class InternalLinksTest(unittest.TestCase):
    def check_site(self, files):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, html in files.items():
                file = root / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(html, encoding='utf-8')
            return module.audit(root.resolve(), ['https://example.com', 'https://www.example.com'], ['/products/'], 3)

    def test_series_model_depth_aliases_fragments_and_assets(self):
        result = self.check_site({
            'index.html': '<main><a href="products/">Products</a><a href="/manual.pdf">Download</a><a href="https://external.example/missing">External</a></main>',
            'products/index.html': '<main id="range"><a href="//www.example.com/products/tool/index.html#details">Tool</a></main>',
            'products/tool/index.html': '<main id="details"><a href="/products/#range">Back</a><a href="?utm=one#details">Self</a></main>',
            'manual.pdf': 'fixture',
        })
        self.assertEqual(result['errors'], [])
        self.assertEqual(result['max_product_click_depth'], 2)
        product = next(p for p in result['pages'] if p['url'] == '/products/tool/')
        self.assertEqual(product['inbound_pages_main_content'], 1)

    def test_detects_broken_links_and_fragments(self):
        result = self.check_site({'index.html': '<main id="real"><a href="#missing">Bad fragment</a><a href="/no-page/">Bad page</a></main>'})
        self.assertEqual({e['error'] for e in result['errors']}, {'missing_fragment', 'missing_target'})

    def test_footer_and_self_links_do_not_hide_orphans(self):
        result = self.check_site({
            'index.html': '<footer><a href="/products/tool/">Tool</a></footer>',
            'products/tool/index.html': '<main><a href="/products/tool/">Self</a></main>',
        })
        self.assertEqual(result['unreachable_product_pages'], ['/products/tool/'])
        self.assertEqual({e['error'] for e in result['errors']}, {'no_incoming_main_content_link', 'product_exceeds_click_depth'})

    def test_single_page_and_base_url(self):
        result = self.check_site({'index.html': '<base href="/"><main id="faq"><a href="#faq">FAQ</a></main>'})
        self.assertEqual(result['errors'], [])
        self.assertEqual(result['product_pages'], 0)


if __name__ == '__main__':
    unittest.main()
