"""Export the same public literals as Streamlit. No customer data or raw files."""
import ast, base64, csv, io, json, re, runpy, zlib, hashlib
from pathlib import Path
d = Path("dashboard")
source = (d/"release.py").read_bytes().replace(b"\r\n",b"\n")
app = source.decode("utf-8-sig")
engine = runpy.run_path(str(d/"assistant_engine.py"))
bundle = {k: ast.literal_eval(re.search("^"+k+"=(.*)$",app,re.M)[1])
          for k in ("exp","bonus","BOOK")}
encoded=ast.literal_eval(re.search('^segment_blob=(.*)$',app,re.M)[1])
bundle['segments']=json.loads(zlib.decompress(base64.b64decode(encoded)))
bundle.update(intents=engine["INTENTS"], cities=engine["CITIES"], fill=sorted(engine["FILL"]),
              choices=ast.literal_eval(next(n.value for n in ast.walk(ast.parse(app)) if isinstance(n,ast.Assign)
                                            and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="choices")),
              release=hashlib.sha256(source).hexdigest())
blob = re.search('base64.b64decode\\("([^"]+)"',app)[1]
reader = csv.DictReader(io.StringIO(zlib.decompress(base64.b64decode(blob)).decode()))
bundle["fields"] = reader.fieldnames
assert set(reader.fieldnames)==set("city location week band orders gross refunds revenue rider pack punctual overhead nights idle".split())
bundle["cells"]=[[v if k in ("location","band","city") else float(v) for k,v in row.items()] for row in reader]
assert len(bundle["cells"])==352
(d/"snapshot.json").write_text(json.dumps(bundle,ensure_ascii=False,allow_nan=False,separators=(",",":")),encoding="utf8")
