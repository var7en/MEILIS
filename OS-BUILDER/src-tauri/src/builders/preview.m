/* Windowed view of the actual virt RAM framebuffer. No network or desktop permissions. */
#import <Cocoa/Cocoa.h>
#include <sys/mman.h>
#include <unistd.h>
#include <signal.h>
#include <IOKit/hidsystem/IOLLEvent.h>

static NSTask *guest;
static NSPipe *commands, *responses;
static const size_t length = 480 * 800 * 4;
static const uint8_t *pixels;
static char ram[]="/tmp/meilis-ram-XXXXXX";
static NSWindow *window;
static bool started, closing;
static dispatch_source_t termination;

static unsigned polls;

static void sendQMP(NSString *action, NSDictionary *args) {
    NSData *data=[NSJSONSerialization dataWithJSONObject:@{@"execute":action,@"arguments":args}
                                                 options:0 error:nil];
    if ((![commands.fileHandleForWriting writeData:data error:nil] ||
         ![commands.fileHandleForWriting writeData:[NSData dataWithBytes:"\n" length:1] error:nil]) && !closing)
        [NSApp terminate:nil];
}
@interface Display : NSView <NSWindowDelegate>
@property(nonatomic, strong) NSData *frameData;
@property(nonatomic) NSPoint origin;
@property(nonatomic, strong) NSMutableIndexSet *heldKeys;
- (void)releaseKeys;
@end

@implementation Display
- (BOOL)acceptsFirstResponder { return YES; }
- (BOOL)acceptsFirstMouse:(NSEvent *)event { return YES; }
- (BOOL)resignFirstResponder { [self releaseKeys]; return [super resignFirstResponder]; }
- (void)windowDidResignKey:(NSNotification *)note { [self releaseKeys]; }
- (void)applicationDidResignActive:(NSNotification *)note { [self releaseKeys]; }
- (void)windowWillClose:(NSNotification *)note { [self releaseKeys]; [NSApp terminate:nil]; }
- (BOOL)keyboardReady {
    return started && !closing && NSApp.active && self.window.keyWindow && !self.window.attachedSheet;
}
- (NSString *)qcode:(unsigned short)code {
    static NSDictionary *map;
    static dispatch_once_t once;
    dispatch_once(&once, ^{
        map=@{@0:@"a",@1:@"s",@2:@"d",@3:@"f",@4:@"h",@5:@"g",@6:@"z",@7:@"x",
              @8:@"c",@9:@"v",@11:@"b",@12:@"q",@13:@"w",@14:@"e",@15:@"r",@16:@"y",
              @17:@"t",@18:@"1",@19:@"2",@20:@"3",@21:@"4",@22:@"6",@23:@"5",
              @24:@"equal",@25:@"9",@26:@"7",@27:@"minus",@28:@"8",@29:@"0",
              @30:@"bracket_right",@31:@"o",@32:@"u",@33:@"bracket_left",@34:@"i",@35:@"p",
              @36:@"ret",@37:@"l",@38:@"j",@39:@"apostrophe",@40:@"k",@41:@"semicolon",
              @42:@"backslash",@43:@"comma",@44:@"slash",@45:@"n",@46:@"m",@47:@"dot",
              @48:@"tab",@49:@"spc",@50:@"grave_accent",@51:@"backspace",@53:@"esc",
              @56:@"shift",@60:@"shift_r",@59:@"ctrl",@62:@"ctrl_r",@58:@"alt",@61:@"alt_r",
              @115:@"home",@116:@"pgup",@117:@"delete",@119:@"end",@121:@"pgdn",
              @123:@"left",@124:@"right",@125:@"down",@126:@"up"};
    });
    return map[@(code)];
}
- (void)sendKey:(NSString *)key down:(BOOL)down {
    sendQMP(@"input-send-event",@{@"events":@[
        @{@"type":@"key",@"data":@{@"down":@(down),@"key":@{@"type":@"qcode",@"data":key}}}]});
}
- (void)releaseKeys {
    NSIndexSet *held=[self.heldKeys copy];
    [self.heldKeys removeAllIndexes];
    [held enumerateIndexesUsingBlock:^(NSUInteger code, BOOL *stop) {
        [self sendKey:[self qcode:(unsigned short)code] down:NO];
    }];
}
- (void)setKey:(unsigned short)code down:(BOOL)down {
    NSString *key=[self qcode:code];
    if (!key) return;
    if (!self.heldKeys) self.heldKeys=[NSMutableIndexSet new];
    if ([self.heldKeys containsIndex:code]==down) return;
    if (down) [self.heldKeys addIndex:code]; else [self.heldKeys removeIndex:code];
    [self sendKey:key down:down];
}
- (BOOL)inheritedModifiers:(NSEventModifierFlags)flags {
    return ((flags & NSEventModifierFlagShift) && ![self.heldKeys containsIndex:56] && ![self.heldKeys containsIndex:60]) ||
           ((flags & NSEventModifierFlagControl) && ![self.heldKeys containsIndex:59] && ![self.heldKeys containsIndex:62]) ||
           ((flags & NSEventModifierFlagOption) && ![self.heldKeys containsIndex:58] && ![self.heldKeys containsIndex:61]);
}
- (void)flagsChanged:(NSEvent *)event {
    if (![self keyboardReady] || (event.modifierFlags & NSEventModifierFlagCommand)) {
        [self releaseKeys]; return;
    }
    unsigned mask=0;
    switch(event.keyCode) {
        case 56:mask=NX_DEVICELSHIFTKEYMASK;break;
        case 60:mask=NX_DEVICERSHIFTKEYMASK;break;
        case 59:mask=NX_DEVICELCTLKEYMASK;break;
        case 62:mask=NX_DEVICERCTLKEYMASK;break;
        case 58:mask=NX_DEVICELALTKEYMASK;break;
        case 61:mask=NX_DEVICERALTKEYMASK;break;
        case 57:
            [self sendKey:@"caps_lock" down:YES];
            [self sendKey:@"caps_lock" down:NO];
            return;
        default:return;
    }
    [self setKey:event.keyCode down:(event.modifierFlags & mask)!=0];
}
- (NSRect)screenArea {
    NSSize size=self.bounds.size;
    CGFloat scale=MIN(size.width/480,size.height/800);
    return NSMakeRect((size.width-480*scale)/2,(size.height-800*scale)/2,480*scale,800*scale);
}
- (void)tick:(NSTimer *)timer {
    if (closing) return;
    if (!guest.running || (!started && ++polls>400)) {
        fprintf(stderr,"MEILIS: нет видеосигнала или QEMU завершился.\n");
        [NSApp terminate:nil];
        return;
    }
    if (!started) {
        // Both inversion modes have a contrasting home indicator.
        if (!memcmp(pixels,pixels+(783*480+240)*4,3)) return;
        started=true;
#ifdef MEILIS_UI_TEST
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW,NSEC_PER_SEC/2),dispatch_get_main_queue(),^{
            if (window.frame.size.width!=420 || window.frame.size.height!=732) exit(20);
            NSRect a=[self screenArea];
            [self tap:NSMakePoint(NSMinX(a)+a.size.width/8, NSMaxY(a)-a.size.height*0.13)];
            dispatch_after(dispatch_time(DISPATCH_TIME_NOW,NSEC_PER_SEC/2),dispatch_get_main_queue(),^{
                if (pixels[(321*480+78)*4]!=234) exit(21);
                fprintf(stderr,"PASS native calculator tap\n");
                [window close];
            });
        });
#endif
        unlink(ram);
        ram[0]=0;
        fprintf(stderr,"MEILIS FRAME %.0fx%.0f\n",window.frame.size.width,window.frame.size.height);
        fflush(stderr);
    }
    static uint32_t last;
    uint32_t request=*(const volatile uint32_t *)(pixels+length);
    if(request!=last){
        last=request;
        switch(request&255){
            case 3:NSBeep();break;
            case 1:{
                NSAlert *dialog=[NSAlert new];dialog.messageText=@"Открыть страницу в браузере Mac";
                NSTextField *address=[[NSTextField alloc]initWithFrame:NSMakeRect(0,0,280,24)];
                address.placeholderString=@"https://";dialog.accessoryView=address;
                [dialog addButtonWithTitle:@"Открыть"];[dialog addButtonWithTitle:@"Отмена"];
                [self releaseKeys];
                [dialog beginSheetModalForWindow:window completionHandler:^(NSModalResponse r){
                    if(r!=NSAlertFirstButtonReturn)return;
                    NSString *s=address.stringValue;
                    NSURL *url=[NSURL URLWithString:[s containsString:@":"]?s:[@"https://" stringByAppendingString:s]];
                    if([url.scheme isEqual:@"https"]&&url.host.length&&!url.user)[NSWorkspace.sharedWorkspace openURL:url];
                    else NSBeep();
                }];break;
            }
            case 2:{
                NSOpenPanel *picker=[NSOpenPanel openPanel];
                picker.prompt=@"Просмотр";picker.allowsMultipleSelection=YES;
                [self releaseKeys];
                [picker beginSheetModalForWindow:window completionHandler:^(NSModalResponse response){
                    if(response!=NSModalResponseOK)return;
                    NSTask *p=[NSTask new];p.executableURL=[NSURL fileURLWithPath:@"/usr/bin/qlmanage"];
                    p.arguments=[@[@"-p"] arrayByAddingObjectsFromArray:[picker.URLs valueForKey:@"path"]];
                    p.standardOutput=[NSFileHandle fileHandleWithNullDevice];p.standardError=p.standardOutput;
                    if(![p launchAndReturnError:nil])NSBeep();
                }];break;
            }
        }
    }
    if (self.frameData && !memcmp(self.frameData.bytes,pixels,length)) return;
    self.frameData=[NSData dataWithBytes:pixels length:length];
    [self setNeedsDisplay:YES];
}
- (void)drawRect:(NSRect)rect {
    [[NSColor blackColor] setFill]; NSRectFill(self.bounds);
    if (!self.frameData) return;
    CGDataProviderRef provider=CGDataProviderCreateWithCFData((__bridge CFDataRef)self.frameData);
    CGColorSpaceRef color=CGColorSpaceCreateDeviceRGB();
    CGImageRef image=CGImageCreate(480,800,8,32,480*4,color,
        kCGBitmapByteOrder32Little | (uint32_t)kCGImageAlphaNoneSkipFirst,provider,NULL,true,kCGRenderingIntentDefault);
    CGContextRef context=NSGraphicsContext.currentContext.CGContext;
    CGContextSetInterpolationQuality(context,kCGInterpolationHigh);
    CGContextDrawImage(context,[self screenArea],image);
    CGImageRelease(image);
    CGColorSpaceRelease(color);
    CGDataProviderRelease(provider);
}
- (void)press:(NSPoint)p down:(BOOL)down {
    NSRect a=[self screenArea];
    if (!started || !NSPointInRect(p,a)) return;
    int x=round(32767*(p.x-a.origin.x)/a.size.width);
    int y=round(32767*(1-(p.y-a.origin.y)/a.size.height));
    sendQMP(@"input-send-event",@{@"events":@[
        @{@"type":@"abs",@"data":@{@"axis":@"x",@"value":@(x)}},
        @{@"type":@"abs",@"data":@{@"axis":@"y",@"value":@(y)}},
        @{@"type":@"btn",@"data":@{@"button":@"left",@"down":@(down)}}]});
 }
- (void)tap:(NSPoint)p {
    [self press:p down:YES];
    [self press:p down:NO];
}
- (void)mouseDown:(NSEvent *)event {
    self.origin=[self convertPoint:event.locationInWindow fromView:nil];
}
- (void)mouseDragged:(NSEvent *)event {
    [[NSCursor closedHandCursor] set];
}
- (void)mouseUp:(NSEvent *)event {
    [[NSCursor arrowCursor] set];
    NSPoint end=[self convertPoint:event.locationInWindow fromView:nil];
    if (!NSPointInRect(self.origin,[self screenArea]) || !NSPointInRect(end,[self screenArea])) return;
    [self press:self.origin down:YES];
    [self press:end down:NO];
}
- (BOOL)performKeyEquivalent:(NSEvent *)event {
    if (!(event.modifierFlags & NSEventModifierFlagCommand)) return NO;
    [self keyDown:event];
    return YES;
}
- (void)keyDown:(NSEvent *)event {
    if (event.modifierFlags & NSEventModifierFlagCommand) {
        [self releaseKeys];
        if (event.isARepeat) return;
        if (event.keyCode==13 || event.keyCode==12) { [NSApp terminate:nil]; return; }
        NSScrollView *scroll=self.enclosingScrollView;CGFloat zoom=scroll.magnification;
        if(event.keyCode==24)zoom*=1.4;else if(event.keyCode==27)zoom/=1.4;else if(event.keyCode==29)zoom=1;else return;
        [scroll setMagnification:MAX(1,MIN(12,zoom)) centeredAtPoint:NSMakePoint(NSMidX(self.visibleRect),NSMidY(self.visibleRect))];return;
    }
    if (![self keyboardReady]) { [self releaseKeys]; return; }
    // QMP has no repeat/focus token. Synthetic up/down would re-arm old-focus keys.
    if (event.isARepeat || [self inheritedModifiers:event.modifierFlags]) return;
    [self setKey:event.keyCode down:YES];
}
- (void)keyUp:(NSEvent *)event { [self setKey:event.keyCode down:NO]; }
@end

static void cleanup(void) {
    closing=true;
    if (guest.running) {
        [(Display *)window.delegate releaseKeys];
        [guest terminate]; [guest waitUntilExit];
    }
    if (window.delegate) [NSNotificationCenter.defaultCenter removeObserver:window.delegate];
    if (ram[0]) unlink(ram);
}

int main(int argc, char **argv) {
    if (argc<4) return 1;
    signal(SIGPIPE,SIG_IGN);
    int fd=mkstemp(ram);
    if (fd<0) return 2;
    atexit(cleanup);
    if (ftruncate(fd,512*1024*1024)) return 3;
    pixels=mmap(NULL,length+4,PROT_READ,MAP_SHARED,fd,8*1024*1024);
    close(fd);
    if (pixels==MAP_FAILED) return 4;
    [NSApplication sharedApplication];
    signal(SIGTERM,SIG_IGN);
    termination=dispatch_source_create(DISPATCH_SOURCE_TYPE_SIGNAL,SIGTERM,0,dispatch_get_main_queue());
    dispatch_source_set_event_handler(termination, ^{ [NSApp terminate:nil]; });
    dispatch_resume(termination);
    [NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
    guest=[NSTask new];
    guest.executableURL=[NSURL fileURLWithPath:@(argv[1])];
    NSMutableArray *args=[NSMutableArray array];
    for (int i=2;i<argc;i++) [args addObject:@(argv[i])];
    [args addObjectsFromArray:@[@"-object",
        [NSString stringWithFormat:@"memory-backend-file,id=ram,size=512M,mem-path=%s,share=on",ram],
        @"-machine",@"memory-backend=ram",@"-qmp",@"stdio"]];
    guest.arguments=args;
    guest.standardInput=commands=[NSPipe pipe];
    guest.standardOutput=responses=[NSPipe pipe];
    NSError *failure=nil;
    if (![guest launchAndReturnError:&failure]) { NSLog(@"%@",failure); return 5; }
    responses.fileHandleForReading.readabilityHandler=^(NSFileHandle *file){
        NSData *reply=file.availableData;
        if (!reply.length) file.readabilityHandler=nil;
        else if ([[[NSString alloc] initWithData:reply encoding:NSUTF8StringEncoding] containsString:@"error"])
            fwrite(reply.bytes,1,reply.length,stderr);
    };
    sendQMP(@"qmp_capabilities",@{});
    window=[[NSWindow alloc] initWithContentRect:NSMakeRect(0,0,420,700)
        styleMask:NSWindowStyleMaskTitled|NSWindowStyleMaskClosable|NSWindowStyleMaskMiniaturizable|NSWindowStyleMaskResizable
        backing:NSBackingStoreBuffered defer:NO];
    window.title=@"MEILIS  ·  Предпросмотр";
    window.releasedWhenClosed=NO;
    window.minSize=NSMakeSize(240,432);
    [window setFrame:NSMakeRect(0,0,420,732) display:NO];
    Display *view=[Display new];
    NSScrollView *scroll=[[NSScrollView alloc]initWithFrame:window.contentView.bounds];
    scroll.allowsMagnification=YES;scroll.minMagnification=1;scroll.maxMagnification=12;
    view.frame=scroll.contentView.bounds;view.autoresizingMask=NSViewWidthSizable|NSViewHeightSizable;
    scroll.documentView=view;window.contentView=scroll;
    window.title=@"MEILIS  ·  Масштаб ⌘+  ⌘−  ⌘0";
    window.delegate=view;
    [NSNotificationCenter.defaultCenter addObserver:view selector:@selector(applicationDidResignActive:)
        name:NSApplicationDidResignActiveNotification object:NSApp];
    [window makeFirstResponder:view];
    [window center];
    [window makeKeyAndOrderFront:nil];
    [NSApp activateIgnoringOtherApps:YES];
    [NSTimer scheduledTimerWithTimeInterval:0.05 target:view selector:@selector(tick:) userInfo:nil repeats:YES];
    [NSApp run];
    return 0;
}
