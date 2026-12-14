#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <MetalPerformanceShaders/MetalPerformanceShaders.h>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <string>

using namespace std;
struct Frame { float width, height, time, frame; };
static void require(bool ok, NSString *reason) {
    if (!ok) { fprintf(stderr,"%s\n",reason.UTF8String); exit(1); }
}
int main(int argc, const char **argv) { @autoreleasepool {
    if(argc!=6){fprintf(stderr,"render shader-path asset-dir width height fps < timestamp-list > rgba\n");return 1;}
    NSString *home=[NSString stringWithUTF8String:argv[2]];
    int w=atoi(argv[3]), h=atoi(argv[4]), fps=atoi(argv[5]);
    auto file=[&](NSString *name){return [home stringByAppendingPathComponent:name];};
    auto source=[](NSString *path){NSError *error=nil; auto src=[NSString stringWithContentsOfFile:path encoding:NSUTF8StringEncoding error:&error]; require(src!=nil,error.localizedDescription); return src;};
    id<MTLDevice> gpu=MTLCreateSystemDefaultDevice(); require(gpu!=nil,@"A Metal device is required");
    id<MTLCommandQueue> queue=[gpu newCommandQueue];
    NSError *err=nil;
    NSString *s=source([NSString stringWithUTF8String:argv[1]]);
    s=[s stringByReplacingOccurrencesOfString:@"#include \"captions.h\"" withString:source(file(@"captions.h"))];
    id<MTLLibrary> lib=[gpu newLibraryWithSource:s options:nil error:&err];
    require(lib!=nil,err.localizedDescription);
    auto pipe=[&](NSString *name){NSError *e=nil; auto p=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:name] error:&e];require(p!=nil,e.localizedDescription);return p;};
    auto film=pipe(@"film"),finish=pipe(@"finish");
    fprintf(stderr,"%s: %dx%d at %d fps\n",gpu.name.UTF8String,w,h,fps);
    NSArray *names=@[@"day",@"night",@"cloud",@"sky",@"titles",@"city",@"dish",@"grain",@"clay",@"spiral",@"noise"];
    NSMutableArray *maps=[NSMutableArray array];
    id<MTLCommandBuffer> upload=[queue commandBuffer]; auto blit=[upload blitCommandEncoder];
    for (NSString *name in names) { @autoreleasepool {
        auto d=[NSData dataWithContentsOfFile:file([name stringByAppendingString:@".rgba"]) options:NSDataReadingMappedIfSafe error:nil];
        require(d!=nil && d.length>=8, [@"No image: " stringByAppendingString:name]);
        const uint32_t *bytes=(const uint32_t *)d.bytes; NSUInteger x=bytes[0],y=bytes[1];
        require(d.length==8+4*x*y,[@"Incomplete image: " stringByAppendingString:name]);
        auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:x height:y mipmapped:YES];
        desc.storageMode=MTLStorageModeShared;desc.usage=MTLTextureUsageShaderRead;
        id<MTLTexture> tex=[gpu newTextureWithDescriptor:desc];require(tex!=nil,name);
        [tex replaceRegion:MTLRegionMake2D(0,0,x,y) mipmapLevel:0 withBytes:bytes+2 bytesPerRow:x*4];
        [blit generateMipmapsForTexture:tex]; [maps addObject:tex];
    }}
    [blit endEncoding];[upload commit];[upload waitUntilCompleted];require(!upload.error,upload.error.localizedDescription);
    auto surface=[&](int scale){auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA16Float width:w/scale height:h/scale mipmapped:NO];desc.usage=MTLTextureUsageShaderWrite|MTLTextureUsageShaderRead;desc.storageMode=MTLStorageModePrivate;return [gpu newTextureWithDescriptor:desc];};
    auto raw=surface(1),mini=surface(3),g1=surface(3),small=surface(12),g2=surface(12);
    auto resize=[[MPSImageBilinearScale alloc] initWithDevice:gpu];
    auto blur1=[[MPSImageGaussianBlur alloc] initWithDevice:gpu sigma:2.8*h/1080.],blur2=[[MPSImageGaussianBlur alloc] initWithDevice:gpu sigma:5.2*h/1080.];
    blur1.edgeMode=MPSImageEdgeModeClamp;blur2.edgeMode=MPSImageEdgeModeClamp;
    struct Slot { id<MTLBuffer> pixels; id<MTLCommandBuffer> cb; };
    array<Slot,3> slots{};
    for (auto &s:slots) s.pixels=[gpu newBufferWithLength:w*h*4 options:MTLResourceStorageModeShared];
    auto flush=[&](Slot &s){if(s.cb!=nil){[s.cb waitUntilCompleted];require(s.cb.error==nil,s.cb.error.localizedDescription); if (fwrite(s.pixels.contents,4,w*h,stdout)!=size_t(w*h)) exit(2);s.cb=nil;}};
    float t;int count=0;double start=NSDate.timeIntervalSinceReferenceDate;
    while(cin>>t){@autoreleasepool {
        Slot &slot=slots[count%slots.size()];flush(slot);
        auto cb=[queue commandBuffer];slot.cb=cb;
        Frame f={(float)w,(float)h,t,roundf(t*fps)};
        auto dispatch=[&](id<MTLComputeCommandEncoder> enc){[enc setBytes:&f length:sizeof(f) atIndex:0];[enc dispatchThreads:MTLSizeMake(w,h,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];[enc endEncoding];};
        auto e=[cb computeCommandEncoder];[e setComputePipelineState:film];
        for(NSUInteger j=0;j<maps.count;j++)[e setTexture:maps[j] atIndex:j];
        [e setTexture:raw atIndex:11];dispatch(e);
        [resize encodeToCommandBuffer:cb sourceTexture:raw destinationTexture:mini];
        [blur1 encodeToCommandBuffer:cb sourceTexture:mini destinationTexture:g1];
        [resize encodeToCommandBuffer:cb sourceTexture:g1 destinationTexture:small];
        [blur2 encodeToCommandBuffer:cb sourceTexture:small destinationTexture:g2];
        auto post=[cb computeCommandEncoder];[post setComputePipelineState:finish];
        [post setTexture:raw atIndex:0];[post setTexture:g1 atIndex:1];[post setTexture:g2 atIndex:2];[post setTexture:maps[4] atIndex:3];[post setBuffer:slot.pixels offset:0 atIndex:1];dispatch(post);
        [cb commit];count++; if(count%240==0)fprintf(stderr,"t=%6.2f   %d frames   %.1f fps\n",t,count,count/(NSDate.timeIntervalSinceReferenceDate-start));
    }}
    for(int i=0;i<3;i++)flush(slots[(count+i)%3]);
    fprintf(stderr,"%d frames, %.1fs\n",count,NSDate.timeIntervalSinceReferenceDate-start);return 0;
}}
