import unittest, json, re, pathlib
from html.parser import HTMLParser
ROOT=pathlib.Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'
PROVINCES={'Almería','Cádiz','Córdoba','Granada','Huelva','Jaén','Málaga','Sevilla'}
ANDALUCIA={'04':103,'11':45,'14':77,'18':174,'21':80,'23':97,'29':103,'41':106}
class Links(HTMLParser):
    def __init__(self):super().__init__();self.urls=[];self.ids=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        for key in ('href','src'):
            if key in a:self.urls.append(a[key])
class SecurityMarkup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.csp=[]
        self.referrer=[]
        self.violations=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="meta":
            if a.get("http-equiv","").lower()=="content-security-policy":self.csp.append(a.get("content",""))
            if a.get("name")=="referrer":self.referrer.append(a.get("content",""))
        if tag in {"iframe","object","embed","form","base","style"}:self.violations.append(tag)
        if "style" in a or any(k.lower().startswith("on") for k in a):self.violations.append("inline")
        if tag=="script" and not a.get("src","").startswith("/"):self.violations.append("script")
        for key in ("src","href"):
            if key in a and a[key].lower().startswith(("javascript:","http:","//")):self.violations.append("unsafe URL")

class Tests(unittest.TestCase):
    def test_security_markup(self):
        for f in DIST.rglob("*.html"):
            p=SecurityMarkup();p.feed(f.read_text(encoding="utf-8"))
            self.assertEqual(p.violations,[],f)
            self.assertEqual(len(p.csp),1,f)
            for expected in ("default-src 'none'","script-src 'self'","object-src 'none'","form-action 'none'","base-uri 'none'"):
                self.assertIn(expected,p.csp[0],f)
            self.assertNotIn("unsafe-inline",p.csp[0],f)
            self.assertNotIn("unsafe-eval",p.csp[0],f)
            self.assertEqual(p.referrer,["no-referrer"],f)
        self.assertIn("X-Frame-Options: DENY",(DIST/"_headers").read_text(encoding="utf-8"))
        self.assertIn("Strict-Transport-Security: max-age=31536000",(DIST/"_headers").read_text(encoding="utf-8"))
    def test_inventory(self):
        data=json.loads((ROOT/'src/catalog.json').read_text(encoding='utf-8'))
        self.assertEqual(len(data['guides']),27)
        self.assertEqual(len({x['slug'] for x in data['guides']}),27)
        self.assertEqual(len(data['operators']),8)
        self.assertEqual({x['province'] for x in data['guides']},PROVINCES)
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
        self.assertEqual(index.count('data-guide='),27)
        self.assertIn('id="guideSearch"',index)
        for p in PROVINCES:
            self.assertIn(f'<option>{p}</option>',index)
            self.assertIn(f'<h3>{p}</h3>',index)
        rural=(DIST/'turismo-rural.html').read_text(encoding='utf-8')
        for p in PROVINCES:self.assertIn(f'<option>{p}</option>',rural)
        self.assertIn('Andalucía (8 provincias)',(DIST/'municipios.html').read_text(encoding='utf-8'))
    def test_no_sensitive_integrations(self):
        for f in DIST.rglob('*.html'):
            self.assertNotIn('<form',f.read_text(encoding='utf-8'))
            self.assertNotIn('google-analytics.com',f.read_text(encoding='utf-8'))
    def test_public_directory(self):
        data=json.loads((ROOT/'src/rta-directory.json').read_text(encoding='utf-8'))
        records=data['records']
        self.assertGreater(len(records),18000)
        self.assertEqual(len({r['registration'] for r in records}),len(records))
        self.assertEqual({k for r in records for k in r},{'name','registration','municipality','province','category'})
        self.assertEqual({r['province'] for r in records},PROVINCES)
        self.assertEqual(len(data['coverage']),104)
        self.assertTrue(all(x['status']=='complete' for x in data['coverage']))
        self.assertEqual(len({(r['province'],r['category']) for r in data['coverage']}),104)
        self.assertEqual({r['province'] for r in data['coverage']},PROVINCES)
        self.assertEqual(len({r['category'] for r in data['coverage']}),13)
        from collections import Counter
        counts=Counter((r['province'],r['category']) for r in records)
        for row in data['coverage']:
            self.assertEqual(counts[(row['province'],row['category'])],row['eligible'])
            self.assertLessEqual(row['eligible'],row['returned'])
        self.assertEqual(sum(r['eligible'] for r in data['coverage']),len(records))
        self.assertTrue((DIST/'assets/rta-directory.json').is_file())
        active=json.loads((DIST/'assets/active-directory.json').read_text(encoding='utf-8'))
        self.assertEqual(len(active['records']),92)
        self.assertEqual({r['category'] for r in active['records']},{'Empresa de turismo activo'})
        self.assertEqual({r['province'] for r in active['records']},PROVINCES)
        self.assertIn('data-source="active-directory.json"',(DIST/'empresas.html').read_text(encoding='utf-8'))
    def test_municipalities(self):
        data=json.loads((ROOT/'src/municipalities.json').read_text(encoding='utf-8'))
        rows=data['records']
        self.assertEqual(len(rows),8132)
        self.assertEqual(len({r['code'] for r in rows}),len(rows))
        self.assertEqual(sum(r['province']=='14' for r in rows),77)
        self.assertEqual(sum(r['province']=='29' for r in rows),103)
        for code,n in ANDALUCIA.items():self.assertEqual(sum(r['province']==code for r in rows),n)
        self.assertEqual(sum(ANDALUCIA.values()),785)
        self.assertEqual({r['province'] for r in rows},{f'{i:02}' for i in range(1,53)})
        self.assertTrue((DIST/'assets/municipalities.json').is_file())
    def test_photo_licenses_and_build(self):
        photos=json.loads((ROOT/'src/photos.json').read_text(encoding='utf-8-sig'))
        self.assertGreaterEqual(len(photos),13)
        credits=(DIST/'creditos.html').read_text(encoding='utf-8')
        for slug,meta in photos.items():
            src=ROOT/'src/photos'/f'{slug}.jpg'
            self.assertTrue(src.read_bytes().startswith(b'\xff\xd8'))
            self.assertGreater(src.stat().st_size,10000)
            self.assertEqual(src.read_bytes(),(DIST/'assets/photos'/f'{slug}.jpg').read_bytes())
            self.assertTrue(meta[1] and meta[2].startswith(('https://commons.wikimedia.org/','https://www.ign.es/wms-inspire/pnoa-ma?')))
            self.assertIn(f'id="{slug}"',credits)
            if meta[2].startswith('https://www.ign.es/wms-inspire/pnoa-ma?'):
                self.assertIn('creativecommons.org/licenses/by/4.0/',credits)
                self.assertIn('Ortofotografía PNOA',meta[0])
    def test_guide_photo_integrity(self):
        import sys,hashlib
        sys.path.insert(0,str(ROOT))
        import build
        keys=list(build.PHOTO_KEYS.values())
        self.assertEqual(len(keys),len(set(keys)))
        sources=[build.PHOTOS[key][2] for key in keys]
        self.assertEqual(len(sources),len(set(sources)))
        hashes=[hashlib.sha256((ROOT/'src/photos'/f'{key}.jpg').read_bytes()).hexdigest() for key in keys]
        self.assertEqual(len(hashes),len(set(hashes)))
        for g in build.GUIDES:
            markup=build.guide_art(g)
            key=build.PHOTO_KEYS.get(g['slug'])
            if key:
                self.assertIn(f'/assets/photos/{key}.jpg',markup)
                if build.is_aerial_photo(key):self.assertIn('Vista aérea oficial',markup)
            else:
                self.assertIn('photo-pending',markup)
                self.assertNotIn('<img',markup)
                self.assertNotIn('<svg',markup)
        home=(DIST/'index.html').read_text(encoding='utf-8')
        images=re.findall(r'<img[^>]+src="(/assets/photos/[^"]+)"',home)
        self.assertEqual(len(images),len(set(images)),images)
if __name__=='__main__':unittest.main()
