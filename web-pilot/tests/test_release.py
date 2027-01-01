import os, tempfile, unittest, pathlib, xml.etree.ElementTree as ET
import sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import release
class ReleaseTests(unittest.TestCase):
    def test_requires_explicit_legal_and_contact_review(self):
        with self.assertRaises(ValueError):
            release.load_config({})
        with self.assertRaises(ValueError):
            release.load_config({"EO_LEGAL_APPROVED":"yes"})
    def test_public_candidate_only_with_synthetic_test_configuration(self):
        env={"EO_LEGAL_NAME":"Example Test Only","EO_LEGAL_TAX_ID":"TEST000000","EO_LEGAL_ADDRESS":"Synthetic address for test, Spain","EO_CONTACT_EMAIL":"test@example.invalid","EO_LEGAL_APPROVED":"yes","EO_CONTACT_VERIFIED":"yes"}
        with tempfile.TemporaryDirectory() as tmp:
            out=pathlib.Path(tmp)/"public"
            release.release(out,env)
            self.assertEqual((out/'CNAME').read_text(encoding='utf-8').strip(),"espanaoutdoor.es")
            self.assertIn('Allow: /',(out/'robots.txt').read_text(encoding='utf-8'))
            self.assertIn('https://espanaoutdoor.es/sitemap.xml',(out/'robots.txt').read_text(encoding='utf-8'))
            self.assertIn('index,follow',(out/'index.html').read_text(encoding='utf-8'))
            self.assertIn('rel="canonical"',(out/'index.html').read_text(encoding='utf-8'))
            self.assertIn('Example Test Only',(out/'aviso-legal.html').read_text(encoding='utf-8'))
            self.assertIn('test@example.invalid',(out/'contacto.html').read_text(encoding='utf-8'))
            self.assertIn('mailto:test@example.invalid',(out/'profesionales.html').read_text(encoding='utf-8'))
            self.assertTrue((out/'municipios.html').exists() and (out/'rutas.html').exists())
            self.assertIn('noindex,nofollow',(out/'404.html').read_text(encoding='utf-8'))
            self.assertIn('noindex,nofollow',(ROOT/'dist'/'index.html').read_text(encoding='utf-8'))
            self.assertNotIn('Example Test Only',(ROOT/'dist'/'index.html').read_text(encoding='utf-8'))
            tree=ET.parse(out/'sitemap.xml')
            self.assertTrue(all(x.text.startswith('https://espanaoutdoor.es/') for x in tree.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')))
if __name__=="__main__":unittest.main()
