import json
import unittest
from urllib.parse import urljoin, urlparse

from app import app


class LocalizedPagesTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()

    def test_no_roaming_experience_is_translated(self):
        response = self.client.get('/cv?lang=hu')

        self.assertEqual(response.status_code, 200)
        self.assertIn('2026. október – jelenleg'.encode(), response.data)
        self.assertIn(
            'Igény szerinti ERP-testreszabás és modulfejlesztés, '
            'haladó Python- és JavaScript-ismeretekkel.'.encode(),
            response.data,
        )
        response.close()

    def test_solutions_page_is_translated(self):
        response = self.client.get('/solutions?lang=hu')

        self.assertEqual(response.status_code, 200)
        self.assertIn('Megoldások'.encode(), response.data)
        self.assertIn('ERP architektúra és Odoo modernizáció'.encode(), response.data)
        response.close()

    def test_odoo_apps_are_featured_in_both_languages(self):
        app_store_url = 'https://apps.odoo.com/apps/browse?repo_maintainer_id=1176574'
        localized_content = (
            ('hu', 'Közzétett Odoo-modulok', 'Modulok megtekintése', 'Gyakorlati bővítmények értesítésekhez, készletkezelési munkafolyamatokhoz és informatívabb felülethez.'),
            ('en', 'Published Odoo modules', 'Explore the modules', 'Practical add-ons for notifications, inventory workflows, and a more helpful interface.'),
        )

        for lang, title, browse_label, description in localized_content:
            with self.subTest(lang=lang):
                response = self.client.get(f'/?lang={lang}')

                self.assertEqual(response.status_code, 200)
                self.assertIn(title.encode(), response.data)
                self.assertIn(browse_label.encode(), response.data)
                self.assertIn(description.encode(), response.data)
                self.assertIn(f'href="/odoo-apps?lang={lang}"'.encode(), response.data)
                self.assertIn(f'href="{app_store_url}"'.encode(), response.data)
                response.close()

    def test_odoo_module_showcase_uses_listing_details_in_both_languages(self):
        modules = (
            (
                'https://apps.odoo.com/apps/modules/19.0/ntfy_push_core',
                'https://apps.odoocdn.com/apps/assets/19.0/ntfy_push_core/branding.png?428dee1',
                ('17.0', '18.0', '19.0'),
                'Integrate Odoo with ntfy.sh for fast, privacy-first push notifications with automatic user subscriptions and background delivery.',
                'Az Odoo és az ntfy.sh integrálása gyors, adatvédelem-központú push értesítésekhez, automatikus felhasználói feliratkozással és háttérben történő kézbesítéssel.',
            ),
            (
                'https://apps.odoo.com/apps/modules/19.0/nurefexc_stock_picking_note_templates',
                'https://apps.odoocdn.com/apps/assets/19.0/nurefexc_stock_picking_note_templates/branding.png?25db523',
                ('18.0', '19.0'),
                'Reusable note templates for Inventory operations in Odoo.',
                'Újrafelhasználható megjegyzéssablonok az Odoo készletkezelési műveleteihez.',
            ),
            (
                'https://apps.odoo.com/apps/modules/19.0/nurefexc_web_model_help',
                'https://apps.odoocdn.com/apps/assets/19.0/nurefexc_web_model_help/branding.png?9ba6d69',
                ('18.0', '19.0'),
                'Add HTML help content to any Odoo model and display it as a button.',
                'HTML súgótartalom hozzáadása bármely Odoo-modellhez, amely gombként jeleníthető meg.',
            ),
            (
                'https://apps.odoo.com/apps/modules/19.0/nurefexc_web_view_refresh',
                'https://apps.odoocdn.com/apps/assets/19.0/nurefexc_web_view_refresh/branding.png?cf16b8e',
                ('18.0', '19.0'),
                'Adds a dedicated refresh button to all views for easy data reloading.',
                'Külön frissítésgomb hozzáadása az összes nézethez az adatok egyszerű újratöltéséhez.',
            ),
            (
                'https://apps.odoo.com/apps/modules/19.0/nurefexc_web_always_show_all_view',
                'https://apps.odoocdn.com/apps/assets/19.0/nurefexc_web_always_show_all_view/icon.png?15505d2',
                ('18.0', '19.0'),
                'Keep view switcher buttons visible even with a single view.',
                'A nézetváltó gombok megjelenítése akkor is, ha csak egy nézet érhető el.',
            ),
        )

        for lang, summary_index in (('en', 3), ('hu', 4)):
            with self.subTest(lang=lang):
                response = self.client.get(f'/odoo-apps?lang={lang}')

                self.assertEqual(response.status_code, 200)
                self.assertIn(b'<link rel="icon"', response.data)
                self.assertIn(('Published Odoo modules' if lang == 'en' else 'Közzétett Odoo-modulok').encode(), response.data)
                self.assertIn(('Odoo versions' if lang == 'en' else 'Odoo-verziók').encode(), response.data)
                self.assertIn(('License' if lang == 'en' else 'Licenc').encode(), response.data)
                self.assertEqual(response.data.count(b'LGPL-3'), 5)
                self.assertEqual(response.data.count(b'<span class="odoo-app-badge">17.0</span>'), 1)
                self.assertEqual(response.data.count(b'<span class="odoo-app-badge">18.0</span>'), 5)
                self.assertEqual(response.data.count(b'<span class="odoo-app-badge">19.0</span>'), 5)
                for module in modules:
                    with self.subTest(source_url=module[0]):
                        self.assertIn(f'href="{module[0]}"'.encode(), response.data)
                        escaped_image = module[1].replace('&', '&amp;')
                        self.assertIn(f'src="{escaped_image}"'.encode(), response.data)
                        self.assertIn(module[summary_index].encode(), response.data)
                        for version in module[2]:
                            self.assertIn(f'<span class="odoo-app-badge">{version}</span>'.encode(), response.data)
                response.close()

    def test_opentrack_is_removed_from_the_website_and_terminal_animation(self):
        for path in ('/', '/odoo-apps'):
            with self.subTest(path=path):
                response = self.client.get(f'{path}?lang=en')

                self.assertEqual(response.status_code, 200)
                self.assertNotIn(b'opentrack', response.data.lower())
                self.assertNotIn(b'open-track-dev', response.data.lower())
                response.close()

        script_response = self.client.get('/static/js/terminal.js')
        self.assertEqual(script_response.status_code, 200)
        self.assertNotIn(b'opentrack', script_response.data.lower())
        script_response.close()

    def test_html_pages_include_favicon_links(self):
        for path in ('/', '/cv', '/contact', '/solutions'):
            with self.subTest(path=path):
                response = self.client.get(f'{path}?lang=hu')

                self.assertEqual(response.status_code, 200)
                self.assertIn(b'<link rel="icon"', response.data)
                response.close()

    def test_favicon_is_available_at_root(self):
        response = self.client.get('/favicon.ico')

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data)
        response.close()

    def test_manifest_icon_paths_resolve_to_static_assets(self):
        response = self.client.get('/static/site.webmanifest')
        manifest = json.loads(response.data)
        response.close()

        for icon in manifest['icons']:
            with self.subTest(icon=icon['src']):
                icon_url = urljoin('/static/site.webmanifest', icon['src'])
                icon_path = urlparse(icon_url).path
                icon_response = self.client.get(icon_path)
                self.assertEqual(icon_response.status_code, 200)
                icon_response.close()

    def test_unknown_route_renders_localized_not_found_page(self):
        for lang, message in (('hu', 'Az oldal nem található'), ('en', 'Page not found')):
            with self.subTest(lang=lang):
                response = self.client.get(f'/does-not-exist?lang={lang}')

                self.assertEqual(response.status_code, 404)
                self.assertIn(message.encode(), response.data)
                self.assertIn(b'<link rel="icon"', response.data)
                response.close()


if __name__ == '__main__':
    unittest.main()