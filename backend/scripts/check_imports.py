import ast,glob,sys,importlib
from pathlib import Path
files = glob.glob('*.py') + glob.glob('api/*.py') + glob.glob('voice/*.py') + glob.glob('services/*.py') + glob.glob('database/*.py')
mods=set()
for f in files:
    try:
        tree=ast.parse(open(f,'r',encoding='utf-8').read(), filename=f)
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

# filter local imports (files/folders present)
local = set([p.stem for p in Path('.').glob('*.py')]) | set([p.name for p in Path('.').glob('*/')])
missing=[]
checked=[]
stdlib = set(sys.stdlib_module_names) if hasattr(sys, 'stdlib_module_names') else set()
for m in sorted(mods):
    if m in ('__future__',):
        continue
    if m in local or m in stdlib:
        continue
    try:
        importlib.import_module(m)
    except Exception as e:
        missing.append((m,str(e)))
    checked.append(m)
print('FOUND_IMPORTS',len(checked))
for m in checked:
    print('IMPORT',m)
print('\nMISSING')
for m,e in missing:
    print(m,'->',e)
