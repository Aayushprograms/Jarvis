import ast,glob,sys,importlib,subprocess
from pathlib import Path
from importlib import metadata

ROOT = Path(__file__).resolve().parents[1]
print('ROOT',ROOT)

# collect python files
files = list(ROOT.glob('*.py')) + list((ROOT/'api').glob('*.py')) + list((ROOT/'voice').glob('*.py')) + list((ROOT/'services').glob('*.py')) + list((ROOT/'database').glob('*.py'))
mods=set()
for f in files:
    try:
        tree=ast.parse(f.read_text(encoding='utf-8'), filename=str(f))
    except Exception as e:
        print('PARSE_ERROR',f,e)
        continue
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for n in node.names:
                mods.add(n.name.split('.')[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                mods.add(node.module.split('.')[0])

# local modules and stdlib
local = {p.stem for p in ROOT.glob('*.py')} | {p.name for p in ROOT.iterdir() if p.is_dir()}
try:
    stdlib = set(sys.stdlib_module_names)
except Exception:
    # fallback: small set
    stdlib = set(['sys','os','json','re','math','time','threading','subprocess','pathlib','typing'])

# read requirements
req_file = ROOT / 'requirements.txt'
reqs = []
if req_file.exists():
    for line in req_file.read_text(encoding='utf-8').splitlines():
        line=line.strip()
        if not line or line.startswith('#'):
            continue
        # extract package name before any version spec
        pkg = line.split('==')[0].split('>=')[0].split('<=')[0].strip()
        reqs.append(pkg.lower())

missing = []
not_in_reqs = []
checked = []
for m in sorted(mods):
    if m in ('__future__',):
        continue
    if m in local or m in stdlib:
        continue
    checked.append(m)
    # check if present in requirements
    found_in_reqs = any(r for r in reqs if r.replace('-','_') == m.replace('-','_') or m in r or r in m)
    if not found_in_reqs:
        not_in_reqs.append(m)
    # try import
    try:
        importlib.import_module(m)
    except Exception as e:
        missing.append((m,str(e)))

print('\nFOUND_IMPORTS',len(checked))
for m in checked:
    print('IMPORT',m)

print('\nNOT_IN_REQUIREMENTS')
for m in not_in_reqs:
    print(m)

print('\nMISSING_ON_IMPORT')
for m,e in missing:
    print(m,'->',e)

# Attempt to install modules that are missing or not in requirements
installed_added = []
for m in sorted(set([x[0] for x in missing]) | set(not_in_reqs)):
    # skip if already installed
    try:
        importlib.import_module(m)
        continue
    except Exception:
        pass
    print('\nATTEMPT_INSTALL',m)
    # try pip install using module name
    res = subprocess.run([sys.executable,'-m','pip','install',m], capture_output=True, text=True)
    print(res.stdout)
    if res.returncode != 0:
        print('INSTALL_FAILED',m,res.stderr[:200])
        continue
    # get version
    version = None
    try:
        version = metadata.version(m)
    except Exception:
        # try mapping common cases
        nm = m.replace('_','-')
        try:
            version = metadata.version(nm)
        except Exception:
            # try import and __version__
            try:
                mod = importlib.import_module(m)
                version = getattr(mod,'__version__',None)
            except Exception:
                version = None
    if version:
        entry = f"{m}=={version}"
    else:
        entry = m
    # append to requirements.txt if not present
    if req_file.exists():
        text = req_file.read_text(encoding='utf-8')
        if m.lower() not in text.lower():
            req_file.write_text(text + '\n' + entry + '\n', encoding='utf-8')
            installed_added.append(entry)
    else:
        req_file.write_text(entry+'\n', encoding='utf-8')
        installed_added.append(entry)

print('\nPACKAGES_ADDED')
for e in installed_added:
    print(e)

# compile all
print('\nCOMPILING_ALL')
errs=0
for f in files:
    try:
        import py_compile
        py_compile.compile(str(f), doraise=True)
    except Exception as e:
        print('COMPILE_ERROR', f, e)
        errs+=1
print('COMPILED', 'OK' if errs==0 else errs)

# test importing main app
print('\nTEST_IMPORT_MAIN')
sys.path.insert(0, str(ROOT))
try:
    importlib.import_module('main')
    print('MAIN_IMPORT_OK')
except Exception as e:
    print('MAIN_IMPORT_FAILED', e)

# test uvicorn startup dry-run by trying to import uvicorn and app
try:
    import uvicorn
    print('UVICORN_AVAILABLE')
except Exception as e:
    print('UVICORN_MISSING', e)

# write simple report file
report = ROOT / 'dependency_report.txt'
with report.open('w', encoding='utf-8') as f:
    f.write('FOUND_IMPORTS\n')
    for m in checked:
        f.write(m+'\n')
    f.write('\nNOT_IN_REQUIREMENTS\n')
    for m in not_in_reqs:
        f.write(m+'\n')
    f.write('\nMISSING_ON_IMPORT\n')
    for m,e in missing:
        f.write(f"{m} -> {e}\n")
    f.write('\nPACKAGES_ADDED\n')
    for e in installed_added:
        f.write(e+'\n')

print('\nREPORT_WRITTEN',report)
