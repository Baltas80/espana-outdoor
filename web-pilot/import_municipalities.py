from urllib.request import urlopen,Request
from pathlib import Path
from datetime import datetime,timezone
import json,csv,io,collections
URL="https://analisi.transparenciacatalunya.cat/api/v3/views/x5xm-w9x7/export.csv?accessType=DOWNLOAD"
SOURCE="https://datos.gob.es/es/catalogo/a09002970-municipios-de-espana"
with urlopen(Request(URL,headers={"User-Agent":"EspanaOutdoorWeb/1.0; municipal directory"}),timeout=45) as r:
    raw=r.read(8*1024*1024)
reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
if reader.fieldnames!=["Codi","Nom","Codi Província"]:raise SystemExit("Municipal schema changed")
rows=list(reader);records=[];seen=set()
for r in rows:
    code=r["Codi"];prov=r["Codi Província"];name=r["Nom"].strip()
    if (code,name) in {("999998","No consta"),("999999","Altres/Diversos")}:continue
    if len(code)!=6 or not code.isdigit() or code[:2]!=prov or len(prov)!=2 or not name:raise ValueError("Invalid municipality")
    if code[:5] in seen: raise ValueError("Duplicate municipality")
    seen.add(code[:5]);records.append({"code":code[:5],"check_digit":code[-1],"name":name,"province":prov})
if len(records)<8000:raise ValueError("Incomplete national municipality list")
data={"source":SOURCE,"license_url":"https://web.gencat.cat/ca/generalitat/dades-indicadors/dades-obertes/llicencies","retrieved":datetime.now(timezone.utc).isoformat(),"records":records}
out=Path(__file__).resolve().parent/"src"/"municipalities.json"
out.write_text(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
counts=collections.Counter(r["province"] for r in records)
print("Municipalities",len(records),"Córdoba",counts["14"],"Málaga",counts["29"],"Provinces",len(counts))

