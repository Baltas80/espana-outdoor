from urllib.request import urlopen, Request
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from pathlib import Path
from datetime import datetime, timezone
import json,time,sys
ROOT=Path(__file__).resolve().parent
BASE="https://datos.juntadeandalucia.es/api/v0/openrta/search"
CATEGORIES=["Casa rural","Complejo turístico rural","Campamento de turismo","Empresa de turismo activo","Oficina de turismo","Punto de información turística","Vivienda turística de alojamiento rural","EC. Turismo ecológico","Agencia de viajes","AIAT. Actividades deportivas","AIAT. Ocio, entretenimiento y esparcimiento","AIAT. Transporte turístico, autobuses, coches de caballo, alquiler de bicicletas u otros","REST. Restauración y catering turístico"]
PROVINCES=["ALMERÍA","CÁDIZ","CÓRDOBA","GRANADA","HUELVA","JAÉN","MÁLAGA","SEVILLA"]
def fetch(category,province="-",size=0):
    q={"id":"-","object_type":category,"category":"-","group":"-","modality":"-","province":province,"municipality":"-","order_by":"name","mode":"ASC","format":"json","size":size}
    req=Request(BASE+"?"+urlencode(q),headers={"User-Agent":"EspanaOutdoorWeb/1.0; public-data directory","Accept":"application/json"})
    with urlopen(req,timeout=60) as response:
        return json.load(response)
def clean_large(category):
    reports=[];public=[]
    for province in PROVINCES:
        data=fetch(category,province)
        entries=data.get("results",[]);total=int(data.get("total_hits",len(entries)))
        if len(entries)!=total:
            if total>25000:raise ValueError("Request unexpectedly large")
            time.sleep(.8);data=fetch(category,province,total);entries=data.get("results",[])
        if len(entries)!=total:raise ValueError("Incomplete province response")
        count=0
        for e in entries:
            if e.get("provinces")!=province or e.get("ind_pub_open_rta")!="S":continue
            name=str(e.get("name") or "").strip();code=str(e.get("registration_code") or "").strip();town=str(e.get("municipalities") or "").strip()
            if name and code and town:
                public.append({"name":name,"registration":code,"municipality":town,"province":province.title(),"category":category});count+=1
        reports.append({"province":province.title(),"category":category,"returned":total,"eligible":count,"status":"complete"})
        time.sleep(.8)
    return reports,public
def clean(category):
    if category=="Vivienda turística de alojamiento rural":return clean_large(category)
    # Province-specific zero-result queries return HTTP 400. Fetch this
    # specific category at regional level to distinguish real zero results.
    # Do NOT persist the unfiltered responses or private fields.
    data=fetch(category)
    entries=data.get("results",[])
    total=int(data.get("total_hits",len(entries)))
    if len(entries)!=total:
        if total>25000:raise ValueError("Request unexpectedly large; review API limits")
        time.sleep(.5)
        data=fetch(category,size=total)
        entries=data.get("results",[])
    if len(entries)!=total:raise ValueError("Incomplete response")
    public=[];report=[]
    for province in PROVINCES:
        subset=[entry for entry in entries if entry.get("provinces")==province]
        count=0
        for entry in subset:
            if entry.get("ind_pub_open_rta")!="S":continue
            name=str(entry.get("name") or "").strip()
            code=str(entry.get("registration_code") or "").strip()
            town=str(entry.get("municipalities") or "").strip()
            if not (name and code and town):continue
            public.append({"name":name,"registration":code,"municipality":town,"province":province.title(),"category":category})
            count+=1
        report.append({"province":province.title(),"category":category,"returned":len(subset),"eligible":count,"status":"complete"})
    return report,public
def main():
    report=[];records=[];seen=set()
    for category in CATEGORIES:
        try:
            partial,public=clean(category)
        except (HTTPError,URLError,ValueError) as err:
            print("UNVERIFIED",category,type(err).__name__,getattr(err,'code',''),flush=True)
            report.extend({"province":province.title(),"category":category,"status":"unverified"} for province in PROVINCES)
        else:
            report.extend(partial)
            for record in public:
                if record["registration"] not in seen:
                    records.append(record);seen.add(record["registration"])
            print(category,[(x["province"],x["returned"],x["eligible"]) for x in partial],flush=True)
        time.sleep(.8)
    expected={(province.title(),category) for province in PROVINCES for category in CATEGORIES}
    if {(row['province'],row['category']) for row in report} != expected:raise SystemExit('Incomplete province/category coverage')
    if not records: raise SystemExit("No complete public records; refusing to replace previous snapshot")
    result={"source":"https://www.juntadeandalucia.es/datosabiertos/portal/dataset/openrta","license":"CC BY 4.0","license_url":"https://creativecommons.org/licenses/by/4.0/","retrieved":datetime.now(timezone.utc).isoformat(),"coverage":report,"records":records,"scope":"Andalucía, ocho provincias y categorías seleccionadas; no incluye personas físicas de guía individual ni datos personales de contacto"}
    out=ROOT/"src"/"rta-directory.json"
    if out.exists():
        previous=json.loads(out.read_text(encoding="utf-8"))
        if any(c["status"]!="complete" for c in report) and previous["records"]:
            raise SystemExit("Partial refresh refused; previous snapshot preserved")
    if any(c['status']!='complete' for c in report):raise SystemExit('Incomplete refresh refused')
    if sum(c['eligible'] for c in report)!=len(records):raise SystemExit('Duplicate registration across province/category subsets; review before publishing')
    temp=out.with_suffix('.json.tmp')
    temp.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    temp.replace(out)
    print("Public, deduplicated directory records:",len(records),flush=True)
if __name__=="__main__":main()

