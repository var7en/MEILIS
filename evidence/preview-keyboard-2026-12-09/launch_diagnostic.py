"""Disposable diagnostic copy only: log delivered AppKit events and QMP coordinates."""
from pathlib import Path
stage=Path(__file__).resolve().parent
source=(stage/'launch_window.py').read_text()
source=source.replace("out=stage/'window-v2'", "out=stage/'window-v3-diagnostic'")
source=source.replace('org.meilis.keyboardtest20261209','org.meilis.keyboarddiagnostic20261209').replace('MEILIS Keyboard Test 20261209','MEILIS Keyboard Diagnostic 20261209')
needle="command=['/usr/bin/clang'"
insert='''preview=(root/'OS-BUILDER/src-tauri/src/builders/preview.m').read_text()
preview=preview.replace('    NSData *data=[NSJSONSerialization', '    fprintf(stderr,"QMP %s %s\\\\n",action.UTF8String,args.description.UTF8String); fflush(stderr);\\n    NSData *data=[NSJSONSerialization',1)
for method in ('mouseDown','mouseUp','keyDown','keyUp','flagsChanged'):
    signature='- (void)'+method+':(NSEvent *)event {'
    trace=' fprintf(stderr,"EVENT '+method+' xy=%.2f,%.2f code=%u active=%d key=%d ready=%d\\\\n",event.locationInWindow.x,event.locationInWindow.y,event.keyCode,NSApp.active,self.window.keyWindow,[self keyboardReady]); fflush(stderr);'
    preview=preview.replace(signature,signature+trace,1)
preview=preview.replace('    int x=round(32767*','    fprintf(stderr,"POINT %.2f %.2f AREA %s\\\\n",p.x,p.y,NSStringFromRect(a).UTF8String); fflush(stderr);\\n    int x=round(32767*',1)
diagnostic=out/'preview-diagnostic.m';diagnostic.write_text(preview)
'''
source=source.replace(needle,insert+needle)
source=source.replace("str(root/'OS-BUILDER/src-tauri/src/builders/preview.m'),'-o'", "str(diagnostic),'-o'")
exec(compile(source,str(stage/'launch_window.py'),'exec'))
