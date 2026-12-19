#import <Cocoa/Cocoa.h>
#import <libproc.h>
#include <string.h>
// Open the latest successful native build, or raise its still-running window.
int main(void){
  @autoreleasepool {
    [NSApplication sharedApplication];
    NSString *home=NSHomeDirectory();
    NSString *builder=[home stringByAppendingPathComponent:@"Applications/MEILIS OS Builder.app"];
    NSString *path=[home stringByAppendingPathComponent:@"Library/Application Support/org.meilis.osbuilder/virtual-armv7/last-screen.json"];
    NSData *data=[NSData dataWithContentsOfFile:path];
    NSDictionary *last=data?[NSJSONSerialization JSONObjectWithData:data options:0 error:nil]:nil;
    pid_t pid=[last[@"pid"] intValue];
    if(pid>0){
      NSRunningApplication *running=[NSRunningApplication runningApplicationWithProcessIdentifier:pid];
      char name[128]={0};
      if(running&&proc_name(pid,name,sizeof name)>0&&!strcmp(name,"MEILIS-preview")){
        [running unhide];[running activateWithOptions:NSApplicationActivateAllWindows|NSApplicationActivateIgnoringOtherApps];
        puts("ACTIVE");return 0;
      }
    }
    NSTask *t=[NSTask new];
    t.executableURL=[NSURL fileURLWithPath:[builder stringByAppendingPathComponent:@"Contents/MacOS/meilis-os-builder"]];
    t.arguments=@[@"--run-meilis"];
    NSPipe *log=[NSPipe pipe];t.standardError=log;
    NSError *err=nil;
    NSString *reason=nil;
    if([t launchAndReturnError:&err]){
      data=[log.fileHandleForReading readDataToEndOfFile];
      [t waitUntilExit];if(!t.terminationStatus)return 0;
      reason=[[NSString alloc]initWithData:data encoding:NSUTF8StringEncoding];
    }
    NSAlert *alert=[NSAlert new];alert.messageText=@"Не удалось запустить MEILIS OS";
    alert.informativeText=reason?:err.localizedDescription?:@"Проверьте установку конструктора.";
    [alert addButtonWithTitle:@"Открыть конструктор"];[alert addButtonWithTitle:@"Закрыть"];
    [NSApp activateIgnoringOtherApps:YES];
    if([alert runModal]==NSAlertFirstButtonReturn)[NSWorkspace.sharedWorkspace openURL:[NSURL fileURLWithPath:builder]];
    return 1;
  }
}
