"""Compile/exercise native Preview NSEvent bridge and optional disposable QEMU regression.

No OS-level keyboard injection: the driver calls actual Display methods using synthetic
NSEvents. QEMU tests assert guest state, not just generated QMP; physical/AppKit routing
and guest visual acceptance remain separate gates. Autorepeat is intentionally suppressed.
"""
import argparse
import builtins
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out',type=Path,required=True)
parser.add_argument('--elf',type=Path)
parser.add_argument('--config',type=Path)
parser.add_argument('--suite',choices=['runtime','organizer','groups'],default='runtime')
parser.add_argument('--without-volume',action='store_true')
a=parser.parse_args()
a.out=a.out.resolve();a.out.mkdir(parents=True,exist_ok=False)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compile(source,target):
    command=['/usr/bin/clang','-fobjc-arc','-framework','Cocoa','-Wall','-Wextra','-Werror','-Wno-unused-parameter',str(source),'-o',str(target)]
    p=subprocess.run(command,capture_output=True,text=True)
    (a.out/(target.name+'-compile.log')).write_text(json.dumps(command)+'\n'+p.stdout+p.stderr+f'\nexit={p.returncode}\n')
    assert p.returncode==0,p.stderr
compile(ROOT/'OS-BUILDER/src-tauri/src/builders/preview.m',a.out/'MEILIS-preview')
compile(ROOT/'OS-BUILDER/tests/native_preview_driver.m',a.out/'driver')
transcript=[]
p=subprocess.Popen([str(a.out/'driver')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
def send(action,**kwargs):
    request=dict(action=action,**kwargs)
    p.stdin.write(json.dumps(request)+'\n');p.stdin.flush()
    line=p.stdout.readline();assert line,(request,p.poll(),p.stderr.read())
    response=json.loads(line);transcript.append(dict(request=request,response=response));return response

def keyevent(key,down):return dict(execute='input-send-event',arguments=dict(events=[dict(type='key',data=dict(down=down,key=dict(type='qcode',data=key)))]))
SHIFT=1<<17;CTRL=1<<18;ALT=1<<19;CMD=1<<20;CAPS=1<<16
try:
    mapping=send('map')['map']
    expected={}
    for codes,keys in [
        ([12,13,14,15,17,16,32,34,31,35], 'q w e r t y u i o p'),
        ([0,1,2,3,5,4,38,40,37], 'a s d f g h j k l'),
        ([6,7,8,9,11,45,46], 'z x c v b n m'),
        ([18,19,20,21,23,22,26,28,25,29], '1 2 3 4 5 6 7 8 9 0'),
        ([50,27,24,33,30,42,41,39,43,47,44], 'grave_accent minus equal bracket_left bracket_right backslash semicolon apostrophe comma dot slash'),
        ([36,48,49,51,53], 'ret tab spc backspace esc'),
        ([56,60,59,62,58,61], 'shift shift_r ctrl ctrl_r alt alt_r'),
        ([115,116,117,119,121,123,124,125,126], 'home pgup delete end pgdn left right down up')]:
        expected.update(zip(map(str,codes),keys.split()))
    assert mapping==expected,(mapping,expected)
    assert len(mapping)==67
    assert len(set(mapping.values()))==len(mapping)
    for code,key in mapping.items():
        if int(code) in [56,60,59,62,58,61]:continue
        assert send('down',code=int(code),characters='Ж')['sent']==[keyevent(key,True)]
        assert not send('down',code=int(code))['sent']
        assert not send('down',code=int(code),repeat=True)['sent']
        assert send('up',code=int(code))['sent']==[keyevent(key,False)]
        assert not send('up',code=int(code))['sent']
    assert not send('down',code=255)['sent']
    for code,mask,flag,qcode in [(56,2,SHIFT,'shift'),(60,4,SHIFT,'shift_r'),(59,1,CTRL,'ctrl'),(62,0x2000,CTRL,'ctrl_r'),(58,0x20,ALT,'alt'),(61,0x40,ALT,'alt_r')]:
        assert send('flags',code=code,flags=mask|flag)['sent']==[keyevent(qcode,True)]
        assert not send('flags',code=code,flags=mask|flag)['sent']
        assert send('flags',code=code,flags=0)['sent']==[keyevent(qcode,False)]
    send('flags',code=56,flags=SHIFT|2)
    send('flags',code=60,flags=SHIFT|2|4)
    assert send('flags',code=56,flags=SHIFT|4)['sent']==[keyevent('shift',False)]
    assert send('down',code=12,flags=SHIFT|4)['sent']==[keyevent('q',True)]
    send('up',code=12);send('release')
    for action in ['release','resign','window-blur','app-blur']:
        send('flags',code=56,flags=SHIFT|2);send('down',code=12,flags=SHIFT|2)
        r=send(action);assert r['held']==0 and len(r['sent'])==2
        assert not send('down',code=12,repeat=True)['sent']
        assert not send('down',code=12,flags=SHIFT|2)['sent']
        assert not send('up',code=12)['sent']
        assert send('down',code=12)['sent']==[keyevent('q',True)];send('up',code=12)
    for flag in [SHIFT,CTRL,ALT]:assert not send('down',code=12,flags=flag)['sent']
    send('down',code=12)
    assert send('down',code=8,flags=CMD)['sent']==[keyevent('q',False)]
    assert not send('up',code=8,flags=CMD)['sent']
    assert not send('equivalent',code=24,flags=CMD)['sent']
    assert send('equivalent',code=24,flags=CMD)['zoom']>1
    assert send('down',code=29,flags=CMD)['zoom']==1
    assert send('down',code=13,flags=CMD)['exits']==1
    assert send('down',code=12,flags=CMD)['exits']==2
    assert send('down',code=12,flags=CMD,repeat=True)['exits']==2
    assert send('flags',code=57,flags=CAPS)['sent']==[keyevent('caps_lock',True),keyevent('caps_lock',False)]
    assert send('flags',code=57,flags=0)['sent']==[keyevent('caps_lock',True),keyevent('caps_lock',False)]
    send('down',code=12);send('ready',value=False)
    assert send('down',code=0)['sent']==[keyevent('q',False)]
    assert not send('flags',code=56,flags=SHIFT|2)['sent']
    send('ready',value=True)
    assert not send('down',code=12,repeat=True)['sent']
    print('PASS native NSEvent bridge: 67 unique mappings, down/up, duplicate/repeat suppression, side-specific modifiers, inherited flags, focus release, Command isolation/zoom/exit, Caps, readiness',flush=True)
    # Keep existing guest acceptance assertions; adapt the keyboard transport
    # and add host-focus integration cases to the runtime suite.
    if a.elf:
        assert a.config
        source=ROOT/'system/virt-armv7/ui'/dict(runtime='test_runtime_input.py',organizer='test_organizer_input.py',groups='test_tile_groups_input.py')[a.suite]
        text=source.read_text()
        old="q('input-send-event', events=[dict(type='key', data=dict(down=down, key=dict(type='qcode', data=code)))])" if a.suite=='runtime' else "q('input-send-event',events=[dict(type='key',data=dict(down=down,key=dict(type='qcode',data=code)))])"
        assert text.count(old)==1
        maskmap={'shift':(56,SHIFT,2),'shift_r':(60,SHIFT,4),'ctrl':(59,CTRL,1),'ctrl_r':(62,CTRL,0x2000),'alt':(58,ALT,0x20),'alt_r':(61,ALT,0x40)}
        heldmods=set()
        reverse={value:int(code) for code,value in mapping.items()}
        def bridge_event(q,code,down):
            if code=='caps_lock':
                result=send('flags',code=57,flags=CAPS) if down else dict(sent=[])
            elif code in maskmap:
                if down:heldmods.add(code)
                else:heldmods.discard(code)
                flags=0
                for m in heldmods:flags|=maskmap[m][1]|maskmap[m][2]
                result=send('flags',code=maskmap[code][0],flags=flags)
            else:
                flags=0
                for m in heldmods:flags|=maskmap[m][1]|maskmap[m][2]
                result=send('down' if down else 'up',code=reverse[code],flags=flags)
            for message in result['sent']:q(message['execute'],**message['arguments'])
        text=text.replace(old,'native_bridge_event(q,code,down)')
        if a.suite=='runtime':
            marker="            print('PASS QEMU raw input:"
            assert text.count(marker)==1
            extra="""            launch('D'); state(2, layout='ru')
            event('q', True); state(2, 2)
            home(); launch('D'); state(2, 2)
            native_bridge_action(q, 'down', code=12, repeat=True); state(2, 2)
            native_bridge_action(q, 'app-blur'); state(2, 2)
            native_bridge_action(q, 'down', code=12, repeat=True); state(2, 2)
            native_bridge_action(q, 'down', code=12, flags=1<<17); state(2, 2)
            key('q'); state(2, 4)
            event('ctrl', True); home(); launch('D'); state(2, 4)
            key('q'); state(2, 4)
            native_bridge_action(q, 'window-blur'); key('q'); state(2, 6)
            key('ret'); serial('adaptive', 'communication=idle')
            print('PASS native bridge actual guest host-focus cleanup, repeat/inherited-modifier rejection, old-focus Ctrl ownership and Enter no-send', flush=True)
"""
            text=text.replace(marker,extra+marker)
        def bridge_action(q,action,**kwargs):
            result=send(action,**kwargs)
            if action in ['app-blur','window-blur','release','resign']:heldmods.clear()
            for message in result['sent']:q(message['execute'],**message['arguments'])
        (a.out/'guest-adapter.py').write_text(text)
        previous_argv=sys.argv
        sys.argv=[str(source),str(a.elf.resolve()),str(a.config.resolve()),'--out',str(a.out/'guest')]
        if a.without_volume:
            assert a.suite!='runtime'
            sys.argv.append('--without-volume')
        try:exec(builtins.compile(text,str(source),'exec'),{'__file__':str(source),'__name__':'__main__','native_bridge_event':bridge_event,'native_bridge_action':bridge_action})
        finally:sys.argv=previous_argv
        print('PASS actual QEMU guest assertions through native Display down/up/modifiers (synthetic NSEvents); keyboard transport adapter plus runtime host-focus cases',flush=True)
    result=dict(result='PASS',scope='Native synthetic NSEvents + actual QEMU guest state when requested; NOT physical/AppKit routing or visual acceptance',mappings=len(mapping),guest_test=bool(a.elf),guest_suite=a.suite,without_volume=a.without_volume,host_autorepeat='intentionally suppressed; no synthetic up/down rearming',source_sha256={str(f.relative_to(ROOT)):digest(f) for f in [ROOT/'OS-BUILDER/src-tauri/src/builders/preview.m',ROOT/'OS-BUILDER/tests/native_preview_driver.m',Path(__file__).resolve()]})
    (a.out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
finally:
    p.stdin.close()
    try:p.wait(timeout=5)
    except subprocess.TimeoutExpired:p.terminate();p.wait(timeout=5)
    (a.out/'native-transcript.json').write_text(json.dumps(transcript,ensure_ascii=False,indent=2)+'\n')
    (a.out/'driver-stderr.log').write_text(p.stderr.read())
