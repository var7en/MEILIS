from pathlib import Path
import multiprocessing as mp, sys,tempfile,contextlib
sys.path.insert(0,'system/virt-armv7')
import image
base={'home':'04632'+'0'*16+'5701','folders':[{'items':''},{'items':''}], 'icons':['']*7,'paper':'#ffffff','ink':'#000000','effects':[0]*4}
def run(i):
    with open(f'stress-{i}.log','w') as log, contextlib.redirect_stdout(log),tempfile.TemporaryDirectory() as t:
        return image.screen_roundtrip(Path('stress-elf/meilis.elf').resolve(),Path(t),'portrait-test',base)
if __name__=="__main__":
    with mp.Pool(3) as pool:
        results=pool.map(run,range(12))
    print("PASS",sum(results),"/ 12 parallel guest runs")
    assert all(results)
