// Package the two supplied sprite cells as application icon assets.
#import <Cocoa/Cocoa.h>
int main(int argc,char **argv) {
    if(argc!=2)return 1;
    NSImage *source=[[NSImage alloc] initWithContentsOfFile:@(argv[1])];
    if(!source)return 2;
    source.size=NSMakeSize(951,480);
    for(int i=0;i<2;i++){
        NSBitmapImageRep *rep=[[NSBitmapImageRep alloc]initWithBitmapDataPlanes:NULL pixelsWide:1024 pixelsHigh:1024 bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSDeviceRGBColorSpace bytesPerRow:0 bitsPerPixel:0];
        NSGraphicsContext.currentContext=[NSGraphicsContext graphicsContextWithBitmapImageRep:rep];
        [NSGraphicsContext currentContext].imageInterpolation=NSImageInterpolationHigh;
        NSRect square=NSMakeRect(0,0,1024,1024);
        [[NSBezierPath bezierPathWithRoundedRect:square xRadius:210 yRadius:210]addClip];
        [source drawInRect:square fromRect:NSMakeRect(i?484:3,9,462,462) operation:NSCompositingOperationCopy fraction:1];
        if(![[rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}]writeToFile:i?@"public/dark.png":@"public/light.png" atomically:YES])return 3;
    }
}
