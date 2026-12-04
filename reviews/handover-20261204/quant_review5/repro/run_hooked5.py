"""Run a byte-identical copy of an author strategy file, capturing the first argument of metrics()/summarize()/period_metrics().
Executes the file's own `if __name__ == "__main__":` body unchanged in the module namespace. Read-only w.r.t. repo."""
import sys,os,ast,importlib.util,pickle,io,contextlib,resource,traceback
wd,fn=sys.argv[1],sys.argv[2]
os.chdir(wd); sys.path.insert(0,wd)
src=open(fn).read()
spec=importlib.util.spec_from_file_location('strat',os.path.join(wd,fn)); m=importlib.util.module_from_spec(spec); sys.modules['strat']=m; spec.loader.exec_module(m)
caps=[]
for name in ['metrics','summarize','period_metrics']:
    if hasattr(m,name):
        orig=getattr(m,name)
        def mk(orig,name):
            def hook(*a,**k):
                try: caps.append((name,a[0].copy() if hasattr(a[0],'copy') else a[0], a[1].copy() if len(a)>1 and hasattr(a[1],'copy') else None))
                except Exception: pass
                return orig(*a,**k)
            return hook
        setattr(m,name,mk(orig,name))
sys.argv=[fn]
tree=ast.parse(src); body=None
for node in tree.body:
    if isinstance(node,ast.If) and 'main' in ast.unparse(node.test): body=node.body
code=compile(ast.Module(body=body,type_ignores=[]),fn,'exec')
buf=io.StringIO(); err=None
try:
    with contextlib.redirect_stdout(buf): exec(code,m.__dict__)
except BaseException as e: err=traceback.format_exc()
open('run_hooked.log','w').write(buf.getvalue())
pickle.dump(caps,open('caps.pkl','wb'))
print('captured',len(caps),'err' if err else 'ok', (err or '')[-600:])
print('peak_rss_MB', round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1))
