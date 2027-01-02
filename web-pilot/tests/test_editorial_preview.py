from pathlib import Path
import tempfile
import unittest
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import editorial_preview

class EditorialPreviewTests(unittest.TestCase):
    def test_separate_preview_keeps_catalog_but_no_sales(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=editorial_preview.editorial(Path(tmp)/"editorial")
            self.assertTrue((out/"assets/rta-directory.json").is_file())
            self.assertTrue((out/"assets/municipalities.json").is_file())
            self.assertEqual(len(list((out/"guias").glob("*.html"))),27)
            self.assertIn("Disallow: /",(out/"robots.txt").read_text(encoding="utf-8"))
            for f in out.rglob("*.html"):
                s=f.read_text(encoding="utf-8")
                self.assertIn("noindex,nofollow",s)
                self.assertNotIn('href="/profesionales.html"',s)
                self.assertNotIn("19 €/mes",s)
                self.assertNotIn("downloadRequest",s)
            # Original commercial private candidate is preserved unchanged.
            self.assertIn("19 €/mes",(ROOT/"dist/profesionales.html").read_text(encoding="utf-8"))

if __name__=="__main__":
    unittest.main()
