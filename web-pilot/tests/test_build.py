import unittest, json, re, pathlib
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
class Links(HTMLParser):
    def __init__(self):super().__init__();self.urls=[];self.ids=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        for key in ('href','src'):
            if key in a:self.urls.append(a[key])
class Tests(unittest.TestCase):
    def test_inventory(self):
        data=json.loads((ROOT/'src/catalog.json').read_text(encoding='utf-8'))
        self.assertEqual(len(data['guides']),15)
        self.assertEqual(len({x['slug'] for x in data['guides']}),15)
        self.assertEqual(len(data['operators']),8)
        self.assertEqual({x['province'] for x in data['guides']},{'Córdoba','Málaga'})
        for x in data['guides']:
            self.assertTrue(x['source'].startswith('https://'))
            self.assertTrue((DIST/'guias'/f'{x["slug"]}.html').exists())
            self.assertIn(x['source'],(DIST/'guias'/f'{x["slug"]}.html').read_text(encoding='utf-8'))
    def test_links_and_unique_ids(self):
        for f in DIST.rglob('*.html'):
            p=Links();p.feed(f.read_text(encoding='utf-8'));self.assertEqual(len(p.ids),len(set(p.ids)),f)
            for u in p.urls:
                if u.startswith('/'):
                    path=u.split('#')[0].split('?')[0];target=DIST/path.lstrip('/')
                    if target.is_dir():target=target/'index.html'
                    self.assertTrue(target.is_file(),(f,u))
    def test_private(self):
        for f in DIST.rglob('*.html'):
            self.assertIn('noindex,nofollow',f.read_text(encoding='utf-8'),f)
        self.assertIn('Disallow: /',(DIST/'robots.txt').read_text(encoding='utf-8'))
        index=(DIST/'index.html').read_text(encoding='utf-8')
        self.assertEqual(index.count('data-guide='),15)
        self.assertIn('id="guideSearch"',index)
    def test_no_sensitive_integrations(self):
        for f in DIST.rglob('*.html'):
            self.assertNotIn('<form',f.read_text(encoding='utf-8'))
            self.assertNotIn('google-analytics.com',f.read_text(encoding='utf-8'))
if __name__=='__main__':unittest.main()
