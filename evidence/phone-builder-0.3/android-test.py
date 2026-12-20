# coding: utf-8
import subprocess,io,time,json,sys,re,hashlib
from pathlib import Path
from PIL import Image,ImageChops
adb=str(Path.home()/'Library/Android/sdk/platform-tools/adb')
device='emulator-5584'
def call(*args):return subprocess.check_output([adb,'-s',device,*map(str,args)],timeout=30)
def shell(*args):return call('shell',*args).decode()
assert shell('getprop','ro.kernel.qemu').strip()=='1'
assert '1080x2400' in shell('wm','size')
def point(x,y):return int(x*2.25),int(y*2.25+300)
def tap(x,y):
 shell('input','tap',*point(x,y));time.sleep(.15)
def swipe(x,y,X,Y):
 shell('input','swipe',*point(x,y),*point(X,Y),450);time.sleep(.3)
def shot(name):
 time.sleep(.35)
 data=call('exec-out','screencap','-p')
 Path('android-'+name+'.png').write_bytes(data)
 return Image.open(io.BytesIO(data)).convert('RGB').crop((0,300,1080,2100))
def launch():
 shell('am','force-stop','org.meilis.preview')
 assert 'Status: ok' in shell('am','start','-W','-n','org.meilis.preview/.Main')
 time.sleep(1)
def ui():
 shell('uiautomator','dump','/sdcard/window.xml')
 return call('exec-out','cat','/sdcard/window.xml').decode()
def row(s):
 import xml.etree.ElementTree as ET
 for n in ET.fromstring(ui()).iter('node'):
    if s in n.attrib.get('text',''):
       x,y,X,Y=map(int,re.findall(r'\d+',n.attrib['bounds']))
       shell('input','tap',(x+X)//2,(y+Y)//2);time.sleep(.5);return
 raise AssertionError(s)
def same(a,b):return not ImageChops.difference(a,b).getbbox()
def home():tap(240,783)
def androidback():shell('input','keyevent',4);time.sleep(.45)
def test():
 launch()
 first=shot('home')
 swipe(60,104,180,438)
 moved=shot('moved');assert not same(first,moved)
 launch();assert same(shot('restarted'),moved)
 swipe(180,438,60,104);assert same(shot('restored'),first)
 print('PASS drag and restart',flush=True)
 tap(60,104);a=shot('zero')
 for x,y in [(78,349),(402,649),(186,549),(294,649)]:tap(x,y)
 assert not same(a,shot('sum'))
 tap(390,28);tap(60,104);assert same(a,shot('closed'))
 home();print('PASS calculator close clears state',flush=True)
 tap(300,680);shot('settings');tap(240,632);tap(240,230)
 assert 'Карантин' in ui()
 shot('guard');row('Карантин');assert 'пуст' in ui();androidback()
 tap(240,315);assert 'Защита телефона' in ui();shot('lock');androidback();home()
 tap(300,680);tap(240,565);tap(240,231)
 assert 'Память' in ui();shot('hardware');androidback();home()
 print('PASS guard, biometrics report, camera report',flush=True)
 tap(60,680);tap(96,349);tap(150,734);time.sleep(1)
 a=shell('dumpsys','activity','activities')
 assert re.search(r'(?:ResumedActivity|mCurrentFocus).*dialer',a,re.I)
 print('PASS Android dialer handoff without placing a call',flush=True)
 launch();tap(180,680);tap(34,430);tap(240,730);time.sleep(1)
 a=shell('dumpsys','activity','activities')
 assert re.search(r'(?:ResumedActivity|mCurrentFocus).*messaging',a,re.I)
 print('PASS Android SMS composer without sending',flush=True)
 launch();tap(420,216);tap(240,217)
 assert 'ZIP' in ui();shot('media');androidback();home()
 tap(420,680);tap(240,742)
 assert 'Главный экран Android' in ui();androidback();home()
 print('PASS media and Android launcher menu',flush=True)
if __name__=='__main__':test()
