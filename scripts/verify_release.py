"""Rebuild from v1.1 in a temporary folder. Only the evidence file is updated."""
from pathlib import Path
import hashlib, importlib.metadata as meta, platform, shutil, subprocess, sys, tempfile
from datetime import datetime, timezone
from zipfile import ZipFile

root=Path.cwd()
if len(sys.argv)!=2 or not (root/'scripts/build.py').exists():
    raise SystemExit('Run python scripts/verify_release.py PATH_TO_SOURCE_ZIP from repository root')
archive=Path(sys.argv[1]).resolve()
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def git(*args):
    return subprocess.check_output(['git',*args],text=True).strip()
log=['Zippto Night Owl | Final verification',datetime.now(timezone.utc).isoformat(),
     'Source HEAD before run '+git('rev-parse','HEAD'),
     'Python '+platform.python_version()+' on '+platform.system(),
     ' '.join(k+'=='+meta.version(k) for k in ['duckdb','numpy','scipy','pandas','streamlit','plotly','reportlab','pypdf']),
     'Archive SHA256 '+digest(archive)]
with ZipFile(archive) as z:
    if len(z.namelist())!=9 or any(Path(n).name!=n for n in z.namelist()):
        raise ValueError('Expected flat nine-file archive')
    if (root/'data/raw').exists():
        for n in z.namelist():
            if (root/'data/raw'/n).read_bytes()!=z.read(n):
                raise ValueError(n)
        log.append('Existing raw files match all nine ZIP members byte for byte.')
with tempfile.TemporaryDirectory(prefix='nightowl-') as tmp:
    folder=Path(tmp)
    for d in ['scripts','tests','dashboard']:
        shutil.copytree(root/d,folder/d)
    for name in ['app.py','chat_app.py','Ask_Zippto.html','release.py','snapshot.json']:
        (folder/'dashboard'/name).unlink()
    log.append('Node '+subprocess.check_output(['node','-v'],text=True).strip())
    for file in ['scripts/build.py','scripts/answers.py','scripts/experiment.py',
                 'tests/test_experiment.py','tests/replay_denominator.py',
                 'scripts/package_dashboard.py','tests/test_dashboard.py','scripts/cfo.py','scripts/full_report.py',
                 'scripts/daytime.py','tests/test_daytime.py','scripts/daytime_report.py',
                 'scripts/forecast.py','tests/test_forecast.py','scripts/forecast_report.py',
                 'scripts/package_chat.py','tests/test_chat.py','scripts/chat_examples.py',
                 'scripts/package_release.py','tests/test_release.py','scripts/package_fast.py','dashboard/build.mjs','tests/test_fast.py']:
        cmd=['node',file] if file.endswith('.mjs') else [sys.executable,'-X','utf8',file]
        if file=='scripts/build.py':
            cmd.append(str(archive))
        r=subprocess.run(cmd,cwd=folder,encoding='utf8',errors='replace',
                         stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if r.returncode:
            raise RuntimeError(file+'\n'+r.stdout[-2000:])
        log.append('\nPASS '+file)
        for line in r.stdout.splitlines():
            if 'M5 slices' in line or 'prompt checks' in line or file in ['tests/replay_denominator.py','scripts/package_dashboard.py'] or line.startswith(
                    ('Ran ','OK','test_','All 12','Validated','Assignment,','Dashboard smoke')):
                log.append(line)
        print('Passed',file,flush=True)
    log.append('\nRebuilt outputs compared with workspace | SHA256 of rebuilt content')
    for p in sorted([*(folder/'reports').rglob('*'),folder/'dashboard/app.py',folder/'dashboard/chat_app.py',folder/'dashboard/Ask_Zippto.html',folder/'dashboard/release.py',folder/'dashboard/snapshot.json',*(folder/'dist').glob('*')]):
        if not p.is_file():
            continue
        rel=p.relative_to(folder)
        dst=root/rel
        if p.suffix=='.pdf':
            from pypdf import PdfReader
            def contents(f):
                return [page.extract_text() for page in PdfReader(f).pages]
            expected=7 if p.name=='Zippto_Full_Report.pdf' else 1
            ok=contents(p)==contents(dst) and len(contents(p))==expected
            for pdf in [p,dst]:
                assert any(a.get_object().get('/A',{}).get('/URI')=='https://zippto-nightowl-intelligence.vercel.app/explore.html' for a in PdfReader(pdf).pages[0]['/Annots'])
            method=f'{expected}-page text and Vercel link'
        else:
            ok=p.read_text(encoding='utf-8-sig')==dst.read_text(encoding='utf-8-sig')
            method='text, normalized newlines/BOM'
        log.append(('MATCH ' if ok else 'REVIEW ')+rel.as_posix()+' | '+method+' | '+digest(p))
    for rel in ['scripts','tests','dashboard']:
        for p in sorted((root/rel).glob('*')):
            if p.is_file():
                log.append('INPUT '+p.relative_to(root).as_posix()+' '+digest(p))
log.append('Tracked paths under data/ at run time = '+str(len(git('ls-files','data').splitlines())))
path=root/'reports/release_evidence.txt'
path.write_text('\n'.join(log)+'\n',encoding='utf8')
if any(s.startswith('REVIEW') for s in log):
    raise ValueError('Inspect mismatched files in reports/release_evidence.txt')
print('Rebuilt reports and dashboard matched.')
