import os, tempfile, unittest, pathlib, json, xml.etree.ElementTree as ET
import sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import release
import cloudflare_release
import check_pages_policy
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
            fixture=pathlib.Path(tmp)/"routes.json"
            fixture.write_text(json.dumps({"routes":[{"id":"pr-mu-57","name":"Ruta de prueba"}],"sources":[{"name":"Fuente de prueba"}]}),encoding="utf-8")
            release.release(out,env,legacy_catalog_path=fixture,min_legacy_routes=1,expected_legacy_sha256=None)
            self.assertEqual((out/'data'/'routes-catalog.json').read_bytes(),fixture.read_bytes())
            for page_path in out.rglob("*.html"):
                self.assertIn('http-equiv="Content-Security-Policy"',page_path.read_text(encoding="utf-8"))
            self.assertIn('id="legacy-route"',(out/'ruta.html').read_text(encoding='utf-8'))
            self.assertTrue((out/'legacy-route.js').exists())
            self.assertIn('mailto:test@example.invalid',(out/'municipios.html').read_text(encoding='utf-8'))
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
            urls={x.text for x in tree.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
            for name in ('aviso-legal.html','privacidad.html'):
                doc=(out/name).read_text(encoding='utf-8')
                self.assertIn('content="noindex,follow"',doc)
                self.assertNotIn('https://espanaoutdoor.es/'+name,urls)
                self.assertNotIn('property="og:image"',doc)
                self.assertIn('href="/'+name+'"',(out/'index.html').read_text(encoding='utf-8'))
            for g in release.build.GUIDES:
                slug=g['slug']
                doc=(out/'guias'/f'{slug}.html').read_text(encoding='utf-8')
                key=release.build.PHOTO_KEYS.get(slug)
                if key:
                    self.assertIn(f'property="og:image" content="https://espanaoutdoor.es/assets/photos/{key}.jpg"',doc)
                else:
                    self.assertNotIn('property="og:image"',doc)
                    self.assertNotIn('name="twitter:image"',doc)
                    self.assertIn('name="twitter:card" content="summary"',doc)

    def test_cloudflare_production_guard_and_hosting_notice(self):
        env={"EO_LEGAL_NAME":"Example Test Only","EO_LEGAL_TAX_ID":"TEST000000","EO_LEGAL_ADDRESS":"Synthetic address for test, Spain","EO_CONTACT_EMAIL":"test@example.invalid","EO_LEGAL_APPROVED":"yes","EO_CONTACT_VERIFIED":"yes"}
        self.assertIn("GitHub Pages", release.render_legal(release.load_config(env))["privacidad.html"])
        with self.assertRaises(ValueError):
            cloudflare_release.cloudflare_environment(env)
        env=dict(env, CF_PAGES="1", CF_PAGES_BRANCH="web/pilot-2027")
        with self.assertRaises(ValueError):
            cloudflare_release.cloudflare_environment(env)
        env["EO_CF_PRODUCTION_APPROVED"]="yes"
        cfg=release.load_config(cloudflare_release.cloudflare_environment(env))
        privacy=release.render_legal(cfg)["privacidad.html"]
        self.assertIn("Cloudflare Pages",privacy)
        self.assertNotIn("GitHub Pages",privacy)
        with self.assertRaises(ValueError):
            cloudflare_release.cloudflare_environment(dict(env, CF_PAGES_BRANCH="main"))
        with self.assertRaises(ValueError):
            release.load_config(dict(env, EO_HOST_PROVIDER="unverified"))
    def test_cloudflare_canonical_matches_clean_urls(self):
        env={"EO_LEGAL_NAME":"Example Test Only","EO_LEGAL_TAX_ID":"TEST000000","EO_LEGAL_ADDRESS":"Synthetic address for test, Spain","EO_CONTACT_EMAIL":"test@example.invalid","EO_LEGAL_APPROVED":"yes","EO_CONTACT_VERIFIED":"yes","EO_HOST_PROVIDER":"cloudflare"}
        with tempfile.TemporaryDirectory() as tmp:
            out=pathlib.Path(tmp)/"public"
            fixture=pathlib.Path(tmp)/"routes.json"
            fixture.write_text(json.dumps({"routes":[{"id":"pr-mu-57","name":"Ruta de prueba"}],"sources":[{"name":"Source"}]}),encoding="utf-8")
            release.release(out,env,legacy_catalog_path=fixture,min_legacy_routes=1,expected_legacy_sha256=None)
            self.assertIn('rel="canonical" href="https://espanaoutdoor.es/empresas"',(out/"empresas.html").read_text(encoding="utf-8"))
            self.assertIn('https://espanaoutdoor.es/empresas</',(out/"sitemap.xml").read_text(encoding="utf-8"))
            self.assertIn('Strict-Transport-Security: max-age=31536000',(out/"_headers").read_text(encoding="utf-8"))
            self.assertTrue((out/"ruta.html").exists())
            self.assertIn('property="og:url" content="https://espanaoutdoor.es/empresas"',(out/"empresas.html").read_text(encoding='utf-8'))
            self.assertIn('id="mailRequest"',(out/"profesionales.html").read_text(encoding='utf-8'))
            self.assertIn('data-contact="test@example.invalid"',(out/"municipios.html").read_text(encoding='utf-8'))
    def test_exact_pages_branch_rule(self):
        env={"deployment_branch_policy":{"custom_branch_policies":True,"protected_branches":False}}
        correct={"total_count":1,"branch_policies":[{"name":"web/pilot-2027","type":"branch"}]}
        check_pages_policy.validate(env,correct)
        for rules in [[], [{"name":"main","type":"branch"}], [{"name":"web/*","type":"branch"}], [{"name":"web/pilot-2027","type":"branch"},{"name":"main","type":"branch"}]]:
            with self.assertRaises(ValueError):
                check_pages_policy.validate(env,{"total_count":len(rules),"branch_policies":rules})
    def test_reject_incomplete_or_duplicate_catalog(self):
        from legacy_catalog import read_index
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/"index.json"
            p.write_text(json.dumps({"routes":[{"id":"a","name":"A"},{"id":"a","name":"B"}],"sources":[{}]}),encoding="utf-8")
            with self.assertRaises(ValueError):
                read_index(p,1,expected_sha256=None)
    def test_hash_rejects_modified_catalog_even_if_ids_valid(self):
        from legacy_catalog import read_index
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/"index.json"
            original=json.dumps({"routes":[{"id":"a","name":"A"}],"sources":[{"name":"Source"}]})
            p.write_text(original,encoding="utf-8")
            sha=hashlib.sha256(p.read_bytes()).hexdigest()
            read_index(p,1,expected_sha256=sha)
            p.write_text(original.replace('"A"','"B"'),encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"integrity"):
                read_index(p,1,expected_sha256=sha)
if __name__=="__main__":unittest.main()
