/* Exercise the shipped Display methods with synthetic NSEvents, not OS keyboard injection. */
#define main meilis_preview_main
#include "../src-tauri/src/builders/preview.m"
#undef main
#include <fcntl.h>
#include <errno.h>

static unsigned exits;
@interface TestApplication : NSApplication
@end
@implementation TestApplication
- (void)terminate:(id)sender { ++exits; }
@end

@interface TestDisplay : Display
@property(nonatomic) BOOL ready;
@end
@implementation TestDisplay
- (BOOL)keyboardReady { return self.ready; }
@end

int main(void) {
    @autoreleasepool {
        [TestApplication sharedApplication];
        TestDisplay *view=[TestDisplay new];view.ready=YES;
        NSScrollView *scroll=[[NSScrollView alloc]initWithFrame:NSMakeRect(0,0,480,800)];
        scroll.allowsMagnification=YES;scroll.minMagnification=1;scroll.maxMagnification=12;
        view.frame=scroll.contentView.bounds;scroll.documentView=view;
        commands=[NSPipe pipe];
        int fd=commands.fileHandleForReading.fileDescriptor;
        fcntl(fd,F_SETFL,fcntl(fd,F_GETFL)|O_NONBLOCK);
        char *line=NULL;size_t capacity=0;
        while (getline(&line,&capacity,stdin)>0) {
            @autoreleasepool {
                NSDictionary *input=[NSJSONSerialization JSONObjectWithData:[[@(line) stringByTrimmingCharactersInSet:NSCharacterSet.newlineCharacterSet] dataUsingEncoding:NSUTF8StringEncoding] options:0 error:nil];
                if (![input isKindOfClass:NSDictionary.class]) return 10;
                NSString *action=input[@"action"];
                if ([action isEqual:@"release"]) [view releaseKeys];
                else if ([action isEqual:@"resign"]) [view resignFirstResponder];
                else if ([action isEqual:@"window-blur"]) [view windowDidResignKey:[NSNotification notificationWithName:NSWindowDidResignKeyNotification object:nil]];
                else if ([action isEqual:@"app-blur"]) [view applicationDidResignActive:nil];
                else if ([action isEqual:@"ready"]) view.ready=[input[@"value"] boolValue];
                else if (![action isEqual:@"map"]) {
                    NSEventType type=([action isEqual:@"down"] || [action isEqual:@"equivalent"])?NSEventTypeKeyDown:[action isEqual:@"up"]?NSEventTypeKeyUp:NSEventTypeFlagsChanged;
                    NSEvent *event=[NSEvent keyEventWithType:type location:NSZeroPoint modifierFlags:[input[@"flags"] unsignedIntegerValue] timestamp:0 windowNumber:0 context:nil characters:input[@"characters"]?:@"" charactersIgnoringModifiers:input[@"characters"]?:@"" isARepeat:[input[@"repeat"] boolValue] keyCode:[input[@"code"] unsignedShortValue]];
                    if ([action isEqual:@"equivalent"]) [view performKeyEquivalent:event];
                    else if (type==NSEventTypeKeyDown) [view keyDown:event];
                    else if (type==NSEventTypeKeyUp) [view keyUp:event];
                    else [view flagsChanged:event];
                }
                NSMutableData *data=[NSMutableData new];char buffer[4096];ssize_t n;
                while ((n=read(fd,buffer,sizeof buffer))>0) [data appendBytes:buffer length:(NSUInteger)n];
                if (n<0 && errno!=EAGAIN) return 11;
                NSMutableArray *sent=[NSMutableArray new];
                NSString *text=[[NSString alloc]initWithData:data encoding:NSUTF8StringEncoding];
                for (NSString *entry in [text componentsSeparatedByString:@"\n"])
                    if (entry.length) [sent addObject:[NSJSONSerialization JSONObjectWithData:[entry dataUsingEncoding:NSUTF8StringEncoding] options:0 error:nil]];
                NSMutableDictionary *result=[@{@"sent":sent,@"held":@(view.heldKeys.count),@"exits":@(exits),@"zoom":@(scroll.magnification)} mutableCopy];
                if ([action isEqual:@"map"]) {
                    NSMutableDictionary *map=[NSMutableDictionary new];
                    for (unsigned code=0;code<256;code++) { NSString *key=[view qcode:code];if(key)map[[@(code) stringValue]]=key; }
                    result[@"map"]=map;
                }
                NSData *out=[NSJSONSerialization dataWithJSONObject:result options:0 error:nil];
                fwrite(out.bytes,1,out.length,stdout);fputc('\n',stdout);fflush(stdout);
            }
        }
        free(line);
    }
    return 0;
}
