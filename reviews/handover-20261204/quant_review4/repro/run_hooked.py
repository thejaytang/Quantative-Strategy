"""Run an author strategy copy (byte-identical) with metrics() hooked to capture daily series. Read-only w.r.t. repo."""
import sys,os,importlib.util,pickle,io,contextlib
wd,out=sys.argv[1],sys.argv[2]
os.chdir(wd); sys.path.insert(0,wd)
spec=importlib.util.spec_from_file_location('strat',os.path.join(wd,'strategy.py')); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
caps=[]; orig=m.metrics
def hook(*a,**k):
    d=a[0]
    try: caps.append(d.copy())
    except Exception: caps.append(d)
    return orig(*a,**k)
m.metrics=hook
if hasattr(m,'period_metrics'): pass
buf=io.StringIO()
with contextlib.redirect_stdout(buf): m.main()
open(os.path.join(wd,'run_hooked.log'),'w').write(buf.getvalue())
pickle.dump(caps,open(out,'wb'))
print('captured',len(caps),'series; last line:',buf.getvalue().strip().split('\n')[-1][:200])
import resource; print('peak_rss_MB', round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,1))
