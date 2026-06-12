import py_compile, glob
errs = 0
for f in glob.glob('**/*.py', recursive=True):
    try:
        py_compile.compile(f, doraise=True)
    except Exception as e:
        print('COMPILE_ERROR', f, e)
        errs += 1
print('COMPILED', 'OK' if errs == 0 else errs)
