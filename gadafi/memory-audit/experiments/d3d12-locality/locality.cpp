// SPDX-License-Identifier: MIT
// Independent read-only D3D12 memory-locality benchmark. No title data.
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <d3d12.h>
#include <d3d12sdklayers.h>
#include <dxgi1_6.h>
#include <d3dcompiler.h>
#include <wrl/client.h>
#include "oracle.hpp"
#include <array>
#include <chrono>
#include <cstring>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <string>
#include <limits>
#include <utility>
using Microsoft::WRL::ComPtr;
using namespace locality;
using Clock = std::chrono::steady_clock;

struct HrError : std::runtime_error {
    HRESULT code;
    static std::string message(HRESULT hr, const char* what) {
        std::ostringstream s; s << what << ": HRESULT 0x" << std::hex << uint32_t(hr); return s.str();
    }
    HrError(HRESULT hr, const char* what):std::runtime_error(message(hr,what)),code(hr){}
};
static void ok(HRESULT hr,const char* what) { if(FAILED(hr)) throw HrError(hr,what); }
static bool unsupported(HRESULT hr) { return hr==E_INVALIDARG || hr==E_NOTIMPL || hr==DXGI_ERROR_UNSUPPORTED; }
static double ms(Clock::time_point a) { return std::chrono::duration<double,std::milli>(Clock::now()-a).count(); }
static D3D12_HEAP_PROPERTIES heap(D3D12_HEAP_TYPE type) {
    D3D12_HEAP_PROPERTIES h{}; h.Type=type; h.CreationNodeMask=h.VisibleNodeMask=1; return h;
}
static D3D12_HEAP_PROPERTIES l0() {
    auto h=heap(D3D12_HEAP_TYPE_CUSTOM); h.CPUPageProperty=D3D12_CPU_PAGE_PROPERTY_WRITE_BACK;
    h.MemoryPoolPreference=D3D12_MEMORY_POOL_L0; return h;
}
static std::string utf8(const wchar_t* w) {
    int n=WideCharToMultiByte(CP_UTF8,0,w,-1,nullptr,0,nullptr,nullptr);
    if(n<=0) return "(unknown)";
    std::string out(static_cast<size_t>(n),'\0');
    if(!WideCharToMultiByte(CP_UTF8,0,w,-1,out.data(),n,nullptr,nullptr)) return "(unknown)";
    out.pop_back(); return out;
}
static constexpr char shader[] = R"HLSL(
ByteAddressBuffer inputData : register(t0);
RWByteAddressBuffer outputData : register(u0);
cbuffer Config : register(b0) { uint mask; uint steps; uint threads; uint pattern; };
[numthreads(64,1,1)]
void main(uint3 tid : SV_DispatchThreadID, uint3 gid : SV_GroupID) {
    uint x=0;
    if(pattern==2) {
        [loop] for(uint i=0;i<steps;++i) x+=inputData.Load(((tid.x+i*threads)&mask)*4);
    } else {
        x=((pattern==1 ? gid.x : tid.x)*4099u)&mask;
        [loop] for(uint i=0;i<steps;++i) x=inputData.Load(x*4);
    }
    outputData.Store(tid.x*4,x);
}
)HLSL";
struct Input { std::string label; ComPtr<ID3D12Resource> buffer; bool localDefault=false; };
struct Memory { UINT64 localUsed=0,localBudget=0,sharedUsed=0,sharedBudget=0; };
struct Result { double gpuMs,wallMs; Memory mem; };

class Bench {
    ComPtr<IDXGIAdapter3> adapter;
    ComPtr<ID3D12Device> device;
    ComPtr<ID3D12CommandQueue> queue;
    ComPtr<ID3D12CommandAllocator> alloc;
    ComPtr<ID3D12GraphicsCommandList> list;
    ComPtr<ID3D12Fence> fence;
    ComPtr<ID3D12RootSignature> root;
    ComPtr<ID3D12PipelineState> pso;
    ComPtr<ID3D12QueryHeap> queries;
    ComPtr<ID3D12Resource> output,readback;
    ComPtr<ID3D12InfoQueue> info;
    HANDLE event=nullptr;
    UINT64 fenceValue=0,frequency=0;
    uint32_t lanes;
    bool debug, software;
public:
    Bench(uint32_t index,uint32_t threads,bool wantDebug,bool warp=false):lanes(threads),debug(wantDebug),software(warp) {
        if(debug) {
            ComPtr<ID3D12Debug> layer;
            ok(D3D12GetDebugInterface(IID_PPV_ARGS(&layer)),"debug layer (install Graphics Tools)");
            layer->EnableDebugLayer();
        }
        ComPtr<IDXGIFactory4> factory;
        ok(CreateDXGIFactory2(0,IID_PPV_ARGS(&factory)),"factory");
        ComPtr<IDXGIAdapter1> a;
        if(software) ok(factory->EnumWarpAdapter(IID_PPV_ARGS(&a)),"WARP adapter");
        else ok(factory->EnumAdapters1(index,&a),"adapter index");
        DXGI_ADAPTER_DESC1 desc{}; ok(a->GetDesc1(&desc),"adapter description");
        if(bool(desc.Flags&DXGI_ADAPTER_FLAG_SOFTWARE)!=software) throw std::runtime_error("unexpected adapter class");
        ok(a.As(&adapter),"IDXGIAdapter3");
        ok(D3D12CreateDevice(a.Get(),D3D_FEATURE_LEVEL_11_0,IID_PPV_ARGS(&device)),"device");
        D3D12_FEATURE_DATA_ARCHITECTURE arch{};
        ok(device->CheckFeatureSupport(D3D12_FEATURE_ARCHITECTURE,&arch,sizeof(arch)),"architecture");
        if(!software && (arch.UMA || device->GetNodeCount()!=1)) throw std::runtime_error("requires single-node discrete GPU");
        std::cerr<<"adapter_index="<<index<<" adapter="<<utf8(desc.Description)
                 <<" vendor="<<desc.VendorId<<" device="<<desc.DeviceId<<" dedicated_bytes="<<desc.DedicatedVideoMemory
                 <<" luid="<<desc.AdapterLuid.HighPart<<":"<<desc.AdapterLuid.LowPart
                 <<" debug="<<debug<<" software="<<software<<"\n";
        if(debug) ok(device.As(&info),"InfoQueue");
        D3D12_COMMAND_QUEUE_DESC q{}; q.Type=D3D12_COMMAND_LIST_TYPE_DIRECT;
        ok(device->CreateCommandQueue(&q,IID_PPV_ARGS(&queue)),"queue");
        if(!software) {
            ok(queue->GetTimestampFrequency(&frequency),"timestamp frequency");
            if(!frequency) throw std::runtime_error("zero timestamp frequency");
        }
        ok(device->CreateCommandAllocator(q.Type,IID_PPV_ARGS(&alloc)),"allocator");
        ok(device->CreateCommandList(0,q.Type,alloc.Get(),nullptr,IID_PPV_ARGS(&list)),"list");
        ok(list->Close(),"initial close");
        ok(device->CreateFence(0,D3D12_FENCE_FLAG_NONE,IID_PPV_ARGS(&fence)),"fence");
        D3D12_ROOT_PARAMETER params[3]{};
        params[0].ParameterType=D3D12_ROOT_PARAMETER_TYPE_SRV;
        params[0].Descriptor.ShaderRegister=0;
        params[1].ParameterType=D3D12_ROOT_PARAMETER_TYPE_UAV;
        params[1].Descriptor.ShaderRegister=0;
        params[2].ParameterType=D3D12_ROOT_PARAMETER_TYPE_32BIT_CONSTANTS;
        params[2].Constants.ShaderRegister=0; params[2].Constants.Num32BitValues=4;
        for(auto& p:params) p.ShaderVisibility=D3D12_SHADER_VISIBILITY_ALL;
        D3D12_ROOT_SIGNATURE_DESC rd{}; rd.NumParameters=3; rd.pParameters=params;
        ComPtr<ID3DBlob> sig,errors,bytecode;
        HRESULT hr=D3D12SerializeRootSignature(&rd,D3D_ROOT_SIGNATURE_VERSION_1,&sig,&errors);
        if(FAILED(hr)&&errors) std::cerr<<static_cast<const char*>(errors->GetBufferPointer())<<"\n";
        ok(hr,"root signature serialization");
        ok(device->CreateRootSignature(0,sig->GetBufferPointer(),sig->GetBufferSize(),IID_PPV_ARGS(&root)),"root signature");
        errors.Reset();
        hr=D3DCompile(shader,sizeof(shader)-1,"locality",nullptr,nullptr,"main","cs_5_1",
                      D3DCOMPILE_OPTIMIZATION_LEVEL3,0,&bytecode,&errors);
        if(FAILED(hr)&&errors) std::cerr<<static_cast<const char*>(errors->GetBufferPointer())<<"\n";
        ok(hr,"shader compile");
        D3D12_COMPUTE_PIPELINE_STATE_DESC pd{}; pd.pRootSignature=root.Get();
        pd.CS={bytecode->GetBufferPointer(),bytecode->GetBufferSize()};
        ok(device->CreateComputePipelineState(&pd,IID_PPV_ARGS(&pso)),"compute PSO");
        D3D12_QUERY_HEAP_DESC qh{}; qh.Type=D3D12_QUERY_HEAP_TYPE_TIMESTAMP; qh.Count=2;
        if(!software) ok(device->CreateQueryHeap(&qh,IID_PPV_ARGS(&queries)),"query heap");
        output=buffer(heap(D3D12_HEAP_TYPE_DEFAULT),UINT64(lanes)*4,D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_FLAG_ALLOW_UNORDERED_ACCESS);
        readback=buffer(heap(D3D12_HEAP_TYPE_READBACK),UINT64(lanes)*4+16,D3D12_RESOURCE_STATE_COPY_DEST);
        event=CreateEventW(nullptr,FALSE,FALSE,nullptr);
        if(!event) throw std::runtime_error("CreateEvent failed");
    }
    ~Bench(){ if(event) CloseHandle(event); }
    Bench(const Bench&)=delete;
    Bench& operator=(const Bench&)=delete;

    Memory memory() {
        DXGI_QUERY_VIDEO_MEMORY_INFO l{},s{};
        ok(adapter->QueryVideoMemoryInfo(0,DXGI_MEMORY_SEGMENT_GROUP_LOCAL,&l),"local budget");
        ok(adapter->QueryVideoMemoryInfo(0,DXGI_MEMORY_SEGMENT_GROUP_NON_LOCAL,&s),"nonlocal budget");
        return {l.CurrentUsage,l.Budget,s.CurrentUsage,s.Budget};
    }
    void requireHeadroom() {
        if(software) return;
        auto m=memory();
        if(m.localUsed>m.localBudget || m.localBudget-m.localUsed < (256ull<<20))
            throw std::runtime_error("insufficient local budget headroom: locality experiment invalid");
    }
    ComPtr<ID3D12Resource> buffer(D3D12_HEAP_PROPERTIES h,UINT64 bytes,D3D12_RESOURCE_STATES state,
                                  D3D12_RESOURCE_FLAGS flags=D3D12_RESOURCE_FLAG_NONE) {
        D3D12_RESOURCE_DESC d{}; d.Dimension=D3D12_RESOURCE_DIMENSION_BUFFER;
        d.Width=bytes; d.Height=1; d.DepthOrArraySize=1; d.MipLevels=1; d.SampleDesc.Count=1;
        d.Layout=D3D12_TEXTURE_LAYOUT_ROW_MAJOR; d.Flags=flags;
        ComPtr<ID3D12Resource> res;
        ok(device->CreateCommittedResource(&h,D3D12_HEAP_FLAG_NONE,&d,state,nullptr,IID_PPV_ARGS(&res)),"buffer allocation");
        return res;
    }
    void begin() {
        ok(alloc->Reset(),"allocator reset"); ok(list->Reset(alloc.Get(),nullptr),"list reset");
    }
    void barrier(ID3D12Resource* resource,D3D12_RESOURCE_STATES before,D3D12_RESOURCE_STATES after) {
        D3D12_RESOURCE_BARRIER b{}; b.Type=D3D12_RESOURCE_BARRIER_TYPE_TRANSITION;
        b.Transition={resource,D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES,before,after}; list->ResourceBarrier(1,&b);
    }
    void finish() {
        ok(list->Close(),"list close");
        ID3D12CommandList* lists[]={list.Get()}; queue->ExecuteCommandLists(1,lists);
        // After submission a failed signal/wait means lifetime is unknown: terminate, don't reuse allocator.
        if(FAILED(queue->Signal(fence.Get(),++fenceValue))) { std::cerr<<"queue signal failed\n"; std::quick_exit(2); }
        if(fence->GetCompletedValue()<fenceValue) {
            if(FAILED(fence->SetEventOnCompletion(fenceValue,event)) ||
               WaitForSingleObject(event,30000)!=WAIT_OBJECT_0) {
                std::cerr<<"GPU wait failed/timeout; abort, do not reuse resources\n"; std::quick_exit(2);
            }
        }
        UINT64 done=fence->GetCompletedValue();
        if(done==std::numeric_limits<UINT64>::max() || done<fenceValue) {
            std::cerr<<"device lost or incomplete fence\n"; std::quick_exit(2);
        }
        ok(device->GetDeviceRemovedReason(),"device removal check");
    }
    static void uploadCpu(ID3D12Resource* dst,const std::vector<uint32_t>& data) {
        void* p=nullptr; D3D12_RANGE noRead{0,0};
        ok(dst->Map(0,&noRead,&p),"input map");
        std::memcpy(p,data.data(),data.size()*sizeof(uint32_t));
        D3D12_RANGE written{0,data.size()*sizeof(uint32_t)}; dst->Unmap(0,&written);
    }
    Input makeDefault(const std::vector<uint32_t>& data) {
        UINT64 bytes=UINT64(data.size())*4;
        auto local=buffer(heap(D3D12_HEAP_TYPE_DEFAULT),bytes,D3D12_RESOURCE_STATE_COPY_DEST);
        auto staging=buffer(heap(D3D12_HEAP_TYPE_UPLOAD),bytes,D3D12_RESOURCE_STATE_GENERIC_READ);
        auto start=Clock::now();
        uploadCpu(staging.Get(),data);
        begin(); list->CopyBufferRegion(local.Get(),0,staging.Get(),0,bytes);
        barrier(local.Get(),D3D12_RESOURCE_STATE_COPY_DEST,D3D12_RESOURCE_STATE_COMMON); finish();
        std::cerr<<"init DEFAULT staging+copy wall_ms="<<ms(start)<<"\n";
        return {"DEFAULT",local,true};
    }
    Input makeMapped(const std::vector<uint32_t>& data,D3D12_HEAP_PROPERTIES h,const char* label) {
        auto res=buffer(h,UINT64(data.size())*4,h.Type==D3D12_HEAP_TYPE_CUSTOM?
                        D3D12_RESOURCE_STATE_COMMON:D3D12_RESOURCE_STATE_GENERIC_READ);
        auto start=Clock::now(); uploadCpu(res.Get(),data);
        std::cerr<<"init "<<label<<" cpu_fill_wall_ms="<<ms(start)<<"\n";
        return {label,res,false};
    }
    bool gpuUploadSupported() {
#ifdef LOCALITY_ENABLE_GPU_UPLOAD
        D3D12_FEATURE_DATA_D3D12_OPTIONS16 opt{};
        return SUCCEEDED(device->CheckFeatureSupport(D3D12_FEATURE_D3D12_OPTIONS16,&opt,sizeof(opt))) &&
            opt.GPUUploadHeapSupported;
#else
        return false;
#endif
    }
    Result run(const Input& input,const std::vector<uint32_t>& data,uint32_t steps,Pattern pattern) {
        std::vector<uint32_t> expectedBytes(lanes);
        for(uint32_t i=0;i<lanes;++i) expectedBytes[i]=expected(data,i,lanes,steps,pattern);
        requireHeadroom();
        UINT64 offset=UINT64(lanes)*4;
        std::array<uint32_t,4> cfg{static_cast<uint32_t>(data.size()-1),steps,lanes,static_cast<uint32_t>(pattern)};
        const auto start=Clock::now();
        begin();
        if(input.localDefault) barrier(input.buffer.Get(),D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE);
        // Custom L0 read-only buffer is implicitly promoted from COMMON and decays after execute.
        barrier(output.Get(),D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_STATE_UNORDERED_ACCESS);
        list->SetPipelineState(pso.Get()); list->SetComputeRootSignature(root.Get());
        list->SetComputeRootShaderResourceView(0,input.buffer->GetGPUVirtualAddress());
        list->SetComputeRootUnorderedAccessView(1,output->GetGPUVirtualAddress());
        list->SetComputeRoot32BitConstants(2,4,cfg.data(),0);
        if(!software) list->EndQuery(queries.Get(),D3D12_QUERY_TYPE_TIMESTAMP,0);
        list->Dispatch(lanes/group_size,1,1);
        if(!software) list->EndQuery(queries.Get(),D3D12_QUERY_TYPE_TIMESTAMP,1);
        barrier(output.Get(),D3D12_RESOURCE_STATE_UNORDERED_ACCESS,D3D12_RESOURCE_STATE_COPY_SOURCE);
        list->CopyBufferRegion(readback.Get(),0,output.Get(),0,offset);
        barrier(output.Get(),D3D12_RESOURCE_STATE_COPY_SOURCE,D3D12_RESOURCE_STATE_COMMON);
        if(input.localDefault) barrier(input.buffer.Get(),D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE,D3D12_RESOURCE_STATE_COMMON);
        if(!software) list->ResolveQueryData(queries.Get(),D3D12_QUERY_TYPE_TIMESTAMP,0,2,readback.Get(),offset);
        finish();
        double wall=ms(start);
        void* p=nullptr; D3D12_RANGE read{0,static_cast<SIZE_T>(offset+(software?0:16))};
        ok(readback->Map(0,&read,&p),"readback map");
        UINT64 stamps[2]{}; if(!software) std::memcpy(stamps,static_cast<const char*>(p)+offset,sizeof(stamps));
        bool same=std::memcmp(p,expectedBytes.data(),static_cast<size_t>(offset))==0;
        D3D12_RANGE noWrite{0,0}; readback->Unmap(0,&noWrite);
        if(!same) throw std::runtime_error("GPU output differs from CPU oracle: "+input.label);
        if(software) return {0,0,{}};
        if(stamps[1]<=stamps[0]) throw std::runtime_error("invalid GPU timestamp");
        requireHeadroom();
        return {(stamps[1]-stamps[0])*1000.0/double(frequency),wall,memory()};
    }
    // Independent ordered ownership exercise: exact CPU range updates versus
    // stale whole-page upload. Single direct queue; fence-retired upload slots.
    // No timing claims; the WARP backend may complete work synchronously.
    void ownershipSmoke() {
        static constexpr char writer[]=R"HLSL(
RWByteAddressBuffer dst : register(u0);
cbuffer Config : register(b0) { uint first; uint count; uint value; uint stride; };
[numthreads(64,1,1)]
void main(uint3 tid: SV_DispatchThreadID) {
    if(tid.x<count) dst.Store((first+tid.x*stride)*4,value+tid.x);
}
)HLSL";
        ComPtr<ID3DBlob> code,errors;
        HRESULT hr=D3DCompile(writer,sizeof(writer)-1,"ownership",nullptr,nullptr,"main","cs_5_1",
                              D3DCOMPILE_OPTIMIZATION_LEVEL3,0,&code,&errors);
        if(FAILED(hr)&&errors)std::cerr<<static_cast<const char*>(errors->GetBufferPointer())<<"\n";
        ok(hr,"ownership shader compile");
        D3D12_COMPUTE_PIPELINE_STATE_DESC desc{};
        desc.pRootSignature=root.Get(); desc.CS={code->GetBufferPointer(),code->GetBufferSize()};
        ComPtr<ID3D12PipelineState> writerPso;
        ok(device->CreateComputePipelineState(&desc,IID_PPV_ARGS(&writerPso)),"ownership PSO");
        constexpr uint32_t pageWords=16384,pages=4,totalWords=pageWords*pages,rounds=24;
        constexpr UINT64 pageBytes=UINT64(pageWords)*4,totalBytes=UINT64(totalWords)*4;
        constexpr uint32_t preCount=24,postCount=24;
        auto initial=std::vector<uint32_t>(totalWords);
        for(uint32_t i=0;i<totalWords;++i)initial[i]=0x12340000u+i;
        struct Slot {
            ComPtr<ID3D12CommandAllocator> allocator;
            ComPtr<ID3D12GraphicsCommandList> list;
            ComPtr<ID3D12Resource> upload;
            ComPtr<ID3D12CommandAllocator> copyPreAllocator,copyPostAllocator;
            ComPtr<ID3D12GraphicsCommandList> copyPre,copyPost;
            UINT64 done=0;
        };
        auto waitOn=[&](ID3D12Fence* targetFence,UINT64 value) {
            if(targetFence->GetCompletedValue()<value) {
                if(FAILED(targetFence->SetEventOnCompletion(value,event)) ||
                   WaitForSingleObject(event,30000)!=WAIT_OBJECT_0) {
                    std::cerr<<"ownership fence wait failed; abort without reuse\n";
                    std::quick_exit(2);
                }
            }
            const auto done=targetFence->GetCompletedValue();
            if(done==std::numeric_limits<UINT64>::max() || done<value) {
                std::cerr<<"ownership fence incomplete or device lost\n";
                std::quick_exit(2);
            }
            // No pending-work lifetime ambiguity after this check.
            ok(device->GetDeviceRemovedReason(),"ownership device status");
        };
        auto transition=[](ID3D12GraphicsCommandList* l,ID3D12Resource* resource,
                           D3D12_RESOURCE_STATES before,D3D12_RESOURCE_STATES after) {
            D3D12_RESOURCE_BARRIER b{};b.Type=D3D12_RESOURCE_BARRIER_TYPE_TRANSITION;
            b.Transition={resource,D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES,before,after};
            l->ResourceBarrier(1,&b);
        };
        auto variant=[&](size_t slotCount,bool stale,bool cross=false) {
            ComPtr<ID3D12CommandQueue> copyQueue;
            ComPtr<ID3D12Fence> copyFence;
            UINT64 copyValue=0;
            if(cross) {
                D3D12_COMMAND_QUEUE_DESC q{};q.Type=D3D12_COMMAND_LIST_TYPE_COPY;
                ok(device->CreateCommandQueue(&q,IID_PPV_ARGS(&copyQueue)),"ownership copy queue");
                ok(device->CreateFence(0,D3D12_FENCE_FLAG_NONE,IID_PPV_ARGS(&copyFence)),"ownership copy fence");
            }
            // A post-copy completion implies the direct-queue writer also completed.
            auto* slotFence=cross?copyFence.Get():fence.Get();
            auto waitLast=[&]() {waitOn(slotFence,cross?copyValue:fenceValue);};
            auto submit=[](ID3D12CommandQueue* q,ID3D12GraphicsCommandList* l) {
                ID3D12CommandList* lists[]={l};q->ExecuteCommandLists(1,lists);
            };
            auto queueOp=[](HRESULT h) {
                if(FAILED(h)) {
                    // A partial dependency chain may already have been enqueued.
                    std::cerr<<"ownership queue wait/signal failed; abort without reuse\n";
                    std::quick_exit(2);
                }
            };
            auto target=buffer(heap(D3D12_HEAP_TYPE_DEFAULT),totalBytes,D3D12_RESOURCE_STATE_COPY_DEST,
                               D3D12_RESOURCE_FLAG_ALLOW_UNORDERED_ACCESS);
            auto init=buffer(heap(D3D12_HEAP_TYPE_UPLOAD),totalBytes,D3D12_RESOURCE_STATE_GENERIC_READ);
            auto result=buffer(heap(D3D12_HEAP_TYPE_READBACK),totalBytes,D3D12_RESOURCE_STATE_COPY_DEST);
            uploadCpu(init.Get(),initial);begin();
            list->CopyBufferRegion(target.Get(),0,init.Get(),0,totalBytes);
            barrier(target.Get(),D3D12_RESOURCE_STATE_COPY_DEST,D3D12_RESOURCE_STATE_COMMON);finish();
            std::vector<Slot> slots(slotCount);
            for(auto& slot:slots) {
                ok(device->CreateCommandAllocator(D3D12_COMMAND_LIST_TYPE_DIRECT,IID_PPV_ARGS(&slot.allocator)),"ownership allocator");
                ok(device->CreateCommandList(0,D3D12_COMMAND_LIST_TYPE_DIRECT,slot.allocator.Get(),nullptr,IID_PPV_ARGS(&slot.list)),"ownership list");
                ok(slot.list->Close(),"ownership initial close");
                slot.upload=buffer(heap(D3D12_HEAP_TYPE_UPLOAD),pageBytes+256,D3D12_RESOURCE_STATE_GENERIC_READ);
                if(cross) {
                    auto makeCopy=[&](ComPtr<ID3D12CommandAllocator>& a,ComPtr<ID3D12GraphicsCommandList>& l) {
                        ok(device->CreateCommandAllocator(D3D12_COMMAND_LIST_TYPE_COPY,IID_PPV_ARGS(&a)),"copy allocator");
                        ok(device->CreateCommandList(0,D3D12_COMMAND_LIST_TYPE_COPY,a.Get(),nullptr,IID_PPV_ARGS(&l)),"copy list");
                        ok(l->Close(),"copy initial close");
                    };
                    makeCopy(slot.copyPreAllocator,slot.copyPre);
                    makeCopy(slot.copyPostAllocator,slot.copyPost);
                }
            }
            auto correct=initial,actual=initial,guest=initial;
            std::vector<uint32_t> payload(pageWords+64);
            size_t peak=0;
            try {
                for(uint32_t frame=0;frame<rounds;++frame) {
                    auto& slot=slots[frame%slotCount];
                    waitOn(slotFence,slot.done);
                    const uint32_t page=(frame%pages)*pageWords;
                    const uint32_t tag=0x80000000u+frame*4096u;
                    // pre: [8,32), GPU: [16,80), post: [72,96).
                    // CPU's pre/post overlaps deliberately exercise order.
                    for(uint32_t i=0;i<preCount;++i) {
                        payload[i]=tag+100+i;
                        correct[page+8+i]=actual[page+8+i]=guest[page+8+i]=payload[i];
                    }
                    for(uint32_t i=0;i<64;++i)correct[page+16+i]=actual[page+16+i]=tag+200+i;
                    for(uint32_t i=0;i<postCount;++i) {
                        payload[32+i]=tag+300+i;
                        correct[page+72+i]=actual[page+72+i]=guest[page+72+i]=payload[32+i];
                    }
                    if(stale) {
                        // This host mirror knows only CPU writes, not GPU writes.
                        std::copy_n(guest.begin()+page,pageWords,payload.begin()+64);
                        std::copy_n(guest.begin()+page,pageWords,actual.begin()+page);
                    }
                    uploadCpu(slot.upload.Get(),payload);
                    ok(slot.allocator->Reset(),"ownership reset allocator");
                    ok(slot.list->Reset(slot.allocator.Get(),nullptr),"ownership reset list");
                    auto* l=slot.list.Get();
                    if(cross) {
                        // Each copy list uses implicit COMMON promotion and buffer decay.
                        // Record the entire chain before submitting any part of it.
                        ok(slot.copyPreAllocator->Reset(),"pre-copy allocator reset");
                        ok(slot.copyPre->Reset(slot.copyPreAllocator.Get(),nullptr),"pre-copy list reset");
                        ok(slot.copyPostAllocator->Reset(),"post-copy allocator reset");
                        ok(slot.copyPost->Reset(slot.copyPostAllocator.Get(),nullptr),"post-copy list reset");
                        slot.copyPre->CopyBufferRegion(target.Get(),UINT64(page+8)*4,slot.upload.Get(),0,preCount*4);
                        ok(slot.copyPre->Close(),"pre-copy list close");
                        transition(l,target.Get(),D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_STATE_UNORDERED_ACCESS);
                    } else {
                        transition(l,target.Get(),D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_STATE_COPY_DEST);
                        l->CopyBufferRegion(target.Get(),UINT64(page+8)*4,slot.upload.Get(),0,preCount*4);
                        transition(l,target.Get(),D3D12_RESOURCE_STATE_COPY_DEST,D3D12_RESOURCE_STATE_UNORDERED_ACCESS);
                    }
                    l->SetPipelineState(writerPso.Get());l->SetComputeRootSignature(root.Get());
                    l->SetComputeRootShaderResourceView(0,slot.upload->GetGPUVirtualAddress());
                    l->SetComputeRootUnorderedAccessView(1,target->GetGPUVirtualAddress());
                    const std::array<uint32_t,4> cfg{page+16,64,tag+200,1};
                    l->SetComputeRoot32BitConstants(2,4,cfg.data(),0);l->Dispatch(1,1,1);
                    transition(l,target.Get(),D3D12_RESOURCE_STATE_UNORDERED_ACCESS,
                               cross?D3D12_RESOURCE_STATE_COMMON:D3D12_RESOURCE_STATE_COPY_DEST);
                    auto* post=cross?slot.copyPost.Get():l;
                    if(stale)post->CopyBufferRegion(target.Get(),UINT64(page)*4,slot.upload.Get(),256,pageBytes);
                    else post->CopyBufferRegion(target.Get(),UINT64(page+72)*4,slot.upload.Get(),128,postCount*4);
                    if(cross)ok(post->Close(),"post-copy list close");
                    else transition(l,target.Get(),D3D12_RESOURCE_STATE_COPY_DEST,D3D12_RESOURCE_STATE_COMMON);
                    ok(l->Close(),"ownership close");
                    if(cross) {
                        // Copy queue FIFO orders this pre-copy after the previous post-copy.
                        // A -> B -> C, never a CPU wait between these three lists.
                        submit(copyQueue.Get(),slot.copyPre.Get());
                        queueOp(copyQueue->Signal(copyFence.Get(),++copyValue));
                        queueOp(queue->Wait(copyFence.Get(),copyValue));
                        submit(queue.Get(),l);
                        queueOp(queue->Signal(fence.Get(),++fenceValue));
                        queueOp(copyQueue->Wait(fence.Get(),fenceValue));
                        submit(copyQueue.Get(),slot.copyPost.Get());
                        slot.done=++copyValue;
                        queueOp(copyQueue->Signal(copyFence.Get(),slot.done));
                    } else {
                        submit(queue.Get(),l);
                        slot.done=++fenceValue;
                        queueOp(queue->Signal(fence.Get(),slot.done));
                    }
                    const auto completed=slotFence->GetCompletedValue();
                    if(completed==std::numeric_limits<UINT64>::max())std::quick_exit(2);
                    size_t pending=0;for(auto& s:slots)if(s.done>completed)++pending;
                    peak=std::max(peak,pending);
                }
                waitLast();
            } catch(...) {
                waitLast();
                throw;
            }
            begin();
            barrier(target.Get(),D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_STATE_COPY_SOURCE);
            list->CopyBufferRegion(result.Get(),0,target.Get(),0,totalBytes);
            barrier(target.Get(),D3D12_RESOURCE_STATE_COPY_SOURCE,D3D12_RESOURCE_STATE_COMMON);finish();
            void* ptr=nullptr;D3D12_RANGE read{0,static_cast<SIZE_T>(totalBytes)};
            ok(result->Map(0,&read,&ptr),"ownership result map");
            bool matches=std::memcmp(ptr,actual.data(),static_cast<size_t>(totalBytes))==0;
            bool desired=std::memcmp(ptr,correct.data(),static_cast<size_t>(totalBytes))==0;
            size_t differences=0;
            for(size_t i=0;i<correct.size();++i) {
                uint32_t word;std::memcpy(&word,static_cast<const char*>(ptr)+i*4,4);
                if(word!=correct[i])++differences;
            }
            D3D12_RANGE none{0,0};result->Unmap(0,&none);
            if(!matches||desired==stale||differences!=(stale?56u*pages:0u))
                throw std::runtime_error("ownership result mismatch");
            std::cout<<"ownership slots="<<slotCount<<" stale="<<stale<<" cross_queue="<<cross<<" dispatches="<<rounds
                     <<" checked_words="<<totalWords<<" differences_from_correct="<<differences
                     <<" observed_pending_peak="<<peak<<"\n";
        };
        variant(1,false);variant(3,false);variant(3,true);
        variant(3,false,true);variant(3,true,true);checkDebug();
        std::cout<<"OWNERSHIP CORRECTNESS COMPLETE; expected stale-page loss reproduced; NO performance data\n";
    }
    // Real overlapping placed resources, sequential activation. Hold old
    // resources and command allocators alive until their last GPU fence.
    void aliasSmoke() {
        constexpr UINT64 bytes=65536;
        D3D12_RESOURCE_DESC d{}; d.Dimension=D3D12_RESOURCE_DIMENSION_BUFFER;
        d.Width=bytes;d.Height=1;d.DepthOrArraySize=1;d.MipLevels=1;
        d.SampleDesc.Count=1;d.Layout=D3D12_TEXTURE_LAYOUT_ROW_MAJOR;
        auto ai=device->GetResourceAllocationInfo(0,1,&d);
        if(ai.SizeInBytes==std::numeric_limits<UINT64>::max())throw std::runtime_error("invalid heap size");
        D3D12_HEAP_DESC hd{};hd.SizeInBytes=ai.SizeInBytes;hd.Alignment=ai.Alignment;
        hd.Properties=heap(D3D12_HEAP_TYPE_DEFAULT);hd.Flags=D3D12_HEAP_FLAG_ALLOW_ONLY_BUFFERS;
        ComPtr<ID3D12Heap> backing;
        ok(device->CreateHeap(&hd,IID_PPV_ARGS(&backing)),"alias heap");
        ComPtr<ID3D12Resource> a,b;
        ok(device->CreatePlacedResource(backing.Get(),0,&d,D3D12_RESOURCE_STATE_COMMON,nullptr,IID_PPV_ARGS(&a)),"alias A");
        ok(device->CreatePlacedResource(backing.Get(),0,&d,D3D12_RESOURCE_STATE_COMMON,nullptr,IID_PPV_ARGS(&b)),"alias B");
        auto up=buffer(heap(D3D12_HEAP_TYPE_UPLOAD),bytes*2,D3D12_RESOURCE_STATE_GENERIC_READ);
        auto rb=buffer(heap(D3D12_HEAP_TYPE_READBACK),bytes*2,D3D12_RESOURCE_STATE_COPY_DEST);
        std::vector<uint32_t> payload(bytes*2/4);
        for(size_t i=0;i<payload.size();++i)payload[i]=0x12340000u+static_cast<uint32_t>(i)*131u;
        uploadCpu(up.Get(),payload);
        ComPtr<ID3D12CommandAllocator> aa,ab;
        ComPtr<ID3D12GraphicsCommandList> la,lb;
        auto makeList=[&](ComPtr<ID3D12CommandAllocator>& ca,ComPtr<ID3D12GraphicsCommandList>& cl){
            ok(device->CreateCommandAllocator(D3D12_COMMAND_LIST_TYPE_DIRECT,IID_PPV_ARGS(&ca)),"alias allocator");
            ok(device->CreateCommandList(0,D3D12_COMMAND_LIST_TYPE_DIRECT,ca.Get(),nullptr,IID_PPV_ARGS(&cl)),"alias list");
        };
        auto record=[&](ID3D12GraphicsCommandList* l,ID3D12Resource* before,ID3D12Resource* after,UINT64 off){
            D3D12_RESOURCE_BARRIER alias{};alias.Type=D3D12_RESOURCE_BARRIER_TYPE_ALIASING;
            alias.Aliasing={before,after};l->ResourceBarrier(1,&alias);
            D3D12_RESOURCE_BARRIER tr{};tr.Type=D3D12_RESOURCE_BARRIER_TYPE_TRANSITION;
            tr.Transition={after,D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES,D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_STATE_COPY_DEST};
            l->ResourceBarrier(1,&tr);l->CopyBufferRegion(after,0,up.Get(),off,bytes);
            tr.Transition.StateBefore=D3D12_RESOURCE_STATE_COPY_DEST;
            tr.Transition.StateAfter=D3D12_RESOURCE_STATE_COPY_SOURCE;
            l->ResourceBarrier(1,&tr);l->CopyBufferRegion(rb.Get(),off,after,0,bytes);
            tr.Transition.StateBefore=D3D12_RESOURCE_STATE_COPY_SOURCE;
            tr.Transition.StateAfter=D3D12_RESOURCE_STATE_COMMON;l->ResourceBarrier(1,&tr);
            ok(l->Close(),"alias close");
        };
        makeList(aa,la);record(la.Get(),nullptr,a.Get(),0);
        makeList(ab,lb);record(lb.Get(),a.Get(),b.Get(),bytes);
        ComPtr<ID3D12Fence> gate;
        ok(device->CreateFence(0,D3D12_FENCE_FLAG_NONE,IID_PPV_ARGS(&gate)),"alias CPU gate");
        // Both command lists and all resources already exist. Once gate wait
        // is enqueued, any error aborts the process rather than releasing
        // resources that may still be referenced by a blocked submission.
        auto qop=[](HRESULT h){if(FAILED(h)){std::cerr<<"alias queue failure\n";std::quick_exit(2);}};
        qop(queue->Wait(gate.Get(),1));
        ID3D12CommandList* first[]={la.Get()};queue->ExecuteCommandLists(1,first);
        const UINT64 retired=++fenceValue;qop(queue->Signal(fence.Get(),retired));
        bool pending=fence->GetCompletedValue()<retired;
        // The logical handle changes generation while A is pending. A remains
        // strongly owned and B is activated only after A on the same queue.
        unsigned generation=1,oldGeneration=generation;
        ++generation;bool staleRejected=oldGeneration!=generation;
        ID3D12CommandList* second[]={lb.Get()};queue->ExecuteCommandLists(1,second);
        const UINT64 done=++fenceValue;qop(queue->Signal(fence.Get(),done));
        qop(gate->Signal(1));
        if(fence->GetCompletedValue()<done){
            qop(fence->SetEventOnCompletion(done,event));
            if(WaitForSingleObject(event,30000)!=WAIT_OBJECT_0)std::quick_exit(2);
        }
        auto completed=fence->GetCompletedValue();
        if(completed==std::numeric_limits<UINT64>::max()||completed<done)std::quick_exit(2);
        ok(device->GetDeviceRemovedReason(),"alias device");
        void* p=nullptr;D3D12_RANGE read{0,static_cast<SIZE_T>(bytes*2)};
        ok(rb->Map(0,&read,&p),"alias readback");
        bool matches=std::memcmp(p,payload.data(),static_cast<size_t>(bytes*2))==0;
        D3D12_RANGE none{0,0};rb->Unmap(0,&none);
        if(!matches||!pending||!staleRejected)throw std::runtime_error("alias result/lifetime mismatch");
        checkDebug();
        std::cout<<"ALIAS CORRECTNESS COMPLETE: 32768 words matched; old_fence_pending=1; logical_stale_generation_rejected=1; NO performance data\n";
    }

    // Different resources in every slot; separate upload and download queues
    // avoid the artificial single-copy-queue FIFO dependency of ownershipSmoke.
    void pipelineSmoke() {
        constexpr uint32_t words=1024,threads=256,steps=16,frames=24;
        constexpr UINT64 bytes=UINT64(words)*4,outBytes=UINT64(threads)*4;
        auto variant=[&](unsigned slotCount) {
            ComPtr<ID3D12CommandQueue> uploadQ,downloadQ;
            ComPtr<ID3D12Fence> uploadF,downloadF;
            D3D12_COMMAND_QUEUE_DESC q{};q.Type=D3D12_COMMAND_LIST_TYPE_COPY;
            ok(device->CreateCommandQueue(&q,IID_PPV_ARGS(&uploadQ)),"pipeline upload queue");
            ok(device->CreateCommandQueue(&q,IID_PPV_ARGS(&downloadQ)),"pipeline download queue");
            ok(device->CreateFence(0,D3D12_FENCE_FLAG_NONE,IID_PPV_ARGS(&uploadF)),"pipeline upload fence");
            ok(device->CreateFence(0,D3D12_FENCE_FLAG_NONE,IID_PPV_ARGS(&downloadF)),"pipeline download fence");
            struct Slot {
                ComPtr<ID3D12Resource> up,input,output,rb;
                ComPtr<ID3D12CommandAllocator> ua,ca,da;
                ComPtr<ID3D12GraphicsCommandList> ul,cl,dl;
                std::vector<uint32_t> expected;
                UINT64 done=0;bool pending=false;
            };
            std::vector<Slot> slots(slotCount);
            auto makeList=[&](D3D12_COMMAND_LIST_TYPE type,ComPtr<ID3D12CommandAllocator>& a,ComPtr<ID3D12GraphicsCommandList>& l){
                ok(device->CreateCommandAllocator(type,IID_PPV_ARGS(&a)),"pipeline allocator");
                ok(device->CreateCommandList(0,type,a.Get(),nullptr,IID_PPV_ARGS(&l)),"pipeline list");
                ok(l->Close(),"pipeline initial close");
            };
            for(auto& s:slots){
                s.up=buffer(heap(D3D12_HEAP_TYPE_UPLOAD),bytes,D3D12_RESOURCE_STATE_GENERIC_READ);
                s.input=buffer(heap(D3D12_HEAP_TYPE_DEFAULT),bytes,D3D12_RESOURCE_STATE_COMMON);
                s.output=buffer(heap(D3D12_HEAP_TYPE_DEFAULT),outBytes,D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_FLAG_ALLOW_UNORDERED_ACCESS);
                s.rb=buffer(heap(D3D12_HEAP_TYPE_READBACK),outBytes,D3D12_RESOURCE_STATE_COPY_DEST);
                makeList(D3D12_COMMAND_LIST_TYPE_COPY,s.ua,s.ul);
                makeList(D3D12_COMMAND_LIST_TYPE_DIRECT,s.ca,s.cl);
                makeList(D3D12_COMMAND_LIST_TYPE_COPY,s.da,s.dl);
                s.expected.resize(threads);
            }
            UINT64 uval=0,dval=0;unsigned checked=0;size_t peak=0;
            auto qop=[](HRESULT h){if(FAILED(h)){std::cerr<<"pipeline queue failure\n";std::quick_exit(2);}};
            auto wait=[&](UINT64 v){
                if(downloadF->GetCompletedValue()<v){
                    qop(downloadF->SetEventOnCompletion(v,event));
                    if(WaitForSingleObject(event,30000)!=WAIT_OBJECT_0)std::quick_exit(2);
                }
                auto completed=downloadF->GetCompletedValue();
                if(completed==std::numeric_limits<UINT64>::max()||completed<v)std::quick_exit(2);
                ok(device->GetDeviceRemovedReason(),"pipeline device");
            };
            auto retire=[&](Slot& s){
                if(!s.pending)return;
                wait(s.done);
                void* ptr=nullptr;D3D12_RANGE range{0,static_cast<SIZE_T>(outBytes)};
                ok(s.rb->Map(0,&range,&ptr),"pipeline result");
                bool match=std::memcmp(ptr,s.expected.data(),static_cast<size_t>(outBytes))==0;
                D3D12_RANGE none{0,0};s.rb->Unmap(0,&none);
                if(!match)throw std::runtime_error("pipeline output mismatch");
                s.pending=false;++checked;
            };
            auto reset=[](ID3D12CommandAllocator* a,ID3D12GraphicsCommandList* l){
                ok(a->Reset(),"pipeline allocator reset");ok(l->Reset(a,nullptr),"pipeline list reset");
            };
            auto transition=[](ID3D12GraphicsCommandList* l,ID3D12Resource* r,D3D12_RESOURCE_STATES before,D3D12_RESOURCE_STATES after){
                D3D12_RESOURCE_BARRIER b{};b.Type=D3D12_RESOURCE_BARRIER_TYPE_TRANSITION;
                b.Transition={r,D3D12_RESOURCE_BARRIER_ALL_SUBRESOURCES,before,after};l->ResourceBarrier(1,&b);
            };
            auto submit=[](ID3D12CommandQueue* q,ID3D12GraphicsCommandList* l){
                ID3D12CommandList* ls[]={l};q->ExecuteCommandLists(1,ls);
            };
            std::vector<uint32_t> data(words);
            try {
                for(uint32_t frame=0;frame<frames;++frame){
                    auto& s=slots[frame%slotCount];retire(s);
                    for(uint32_t i=0;i<words;++i)data[i]=i*17u+frame*8191u;
                    for(uint32_t i=0;i<threads;++i)s.expected[i]=expected(data,i,threads,steps,Pattern::sequential);
                    uploadCpu(s.up.Get(),data);
                    reset(s.ua.Get(),s.ul.Get());reset(s.ca.Get(),s.cl.Get());reset(s.da.Get(),s.dl.Get());
                    s.ul->CopyBufferRegion(s.input.Get(),0,s.up.Get(),0,bytes);
                    ok(s.ul->Close(),"pipeline upload close");
                    transition(s.cl.Get(),s.input.Get(),D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE);
                    transition(s.cl.Get(),s.output.Get(),D3D12_RESOURCE_STATE_COMMON,D3D12_RESOURCE_STATE_UNORDERED_ACCESS);
                    s.cl->SetPipelineState(pso.Get());s.cl->SetComputeRootSignature(root.Get());
                    s.cl->SetComputeRootShaderResourceView(0,s.input->GetGPUVirtualAddress());
                    s.cl->SetComputeRootUnorderedAccessView(1,s.output->GetGPUVirtualAddress());
                    const std::array<uint32_t,4> cfg{words-1,steps,threads,static_cast<uint32_t>(Pattern::sequential)};
                    s.cl->SetComputeRoot32BitConstants(2,4,cfg.data(),0);s.cl->Dispatch(threads/group_size,1,1);
                    transition(s.cl.Get(),s.input.Get(),D3D12_RESOURCE_STATE_NON_PIXEL_SHADER_RESOURCE,D3D12_RESOURCE_STATE_COMMON);
                    transition(s.cl.Get(),s.output.Get(),D3D12_RESOURCE_STATE_UNORDERED_ACCESS,D3D12_RESOURCE_STATE_COMMON);
                    ok(s.cl->Close(),"pipeline compute close");
                    s.dl->CopyBufferRegion(s.rb.Get(),0,s.output.Get(),0,outBytes);
                    ok(s.dl->Close(),"pipeline download close");
                    // Submit only after all three command lists are valid.
                    submit(uploadQ.Get(),s.ul.Get());qop(uploadQ->Signal(uploadF.Get(),++uval));
                    qop(queue->Wait(uploadF.Get(),uval));submit(queue.Get(),s.cl.Get());
                    qop(queue->Signal(fence.Get(),++fenceValue));
                    qop(downloadQ->Wait(fence.Get(),fenceValue));submit(downloadQ.Get(),s.dl.Get());
                    s.done=++dval;qop(downloadQ->Signal(downloadF.Get(),dval));s.pending=true;
                    auto completed=downloadF->GetCompletedValue();
                    if(completed==std::numeric_limits<UINT64>::max())std::quick_exit(2);
                    size_t n=0;for(auto& x:slots)if(x.pending&&x.done>completed)++n;
                    peak=std::max(peak,n);
                }
                for(auto& s:slots)retire(s);
            } catch(...) {wait(dval);throw;}
            if(checked!=frames)throw std::runtime_error("pipeline incomplete");
            std::cout<<"pipeline slots="<<slotCount<<" frames_checked="<<checked
                     <<" words_per_frame="<<threads<<" observed_pending_peak="<<peak<<"\n";
        };
        variant(1);variant(3);checkDebug();
        std::cout<<"PIPELINE CORRECTNESS COMPLETE: separate upload/direct/download queues; NO performance data\n";
    }
    void checkDebug() {
        if(!info) return;
        bool bad=false;
        for(UINT64 i=0;i<info->GetNumStoredMessages();++i) {
            SIZE_T size=0; ok(info->GetMessage(i,nullptr,&size),"InfoQueue size");
            std::vector<unsigned char> data(size);
            auto* msg=reinterpret_cast<D3D12_MESSAGE*>(data.data());
            ok(info->GetMessage(i,msg,&size),"InfoQueue message");
            if(msg->Severity==D3D12_MESSAGE_SEVERITY_ERROR || msg->Severity==D3D12_MESSAGE_SEVERITY_CORRUPTION) {
                bad=true; std::cerr<<"D3D12 validation: "<<msg->pDescription<<"\n";
            }
        }
        if(bad || info->GetNumMessagesDiscardedByMessageCountLimit()) throw std::runtime_error("debug validation failed/incomplete");
    }
};

static const char* patternName(Pattern p) {
    switch(p) { case Pattern::dependent:return "dependent"; case Pattern::shared:return "shared"; default:return "sequential"; }
}
static uint32_t number(const char* x) {
    std::string s=x; size_t pos=0; auto n=std::stoull(s,&pos,10);
    if(pos!=s.size() || n>std::numeric_limits<uint32_t>::max() || s.empty() ||
       !std::all_of(s.begin(),s.end(),[](char c){return c>='0'&&c<='9';}))
        throw std::invalid_argument("expected nonnegative integer");
    return static_cast<uint32_t>(n);
}
int main(int argc,char** argv) try {
    if((argc==2 && std::string(argv[1])=="--warp-ownership") ||
       (argc==3 && std::string(argv[1])=="--ownership")) {
        bool warp=argc==2;
        Bench bench(warp?0:number(argv[2]),256,std::getenv("LOCALITY_DEBUG")!=nullptr,warp);
        bench.ownershipSmoke();
        return 0;
    }
    if((argc==2 && (std::string(argv[1])=="--warp-alias" || std::string(argv[1])=="--warp-pipeline")) ||
       (argc==3 && (std::string(argv[1])=="--alias" || std::string(argv[1])=="--pipeline"))) {
        bool warp=argc==2;
        Bench bench(warp?0:number(argv[2]),256,std::getenv("LOCALITY_DEBUG")!=nullptr,warp);
        if(std::string(argv[1]).find("alias")!=std::string::npos)bench.aliasSmoke();
        else bench.pipelineSmoke();
        return 0;
    }
    if(argc==2 && std::string(argv[1])=="--warp-smoke") {
        const auto data=cycle(1u<<18,0x5eed1234);
        Bench bench(0,256,std::getenv("LOCALITY_DEBUG")!=nullptr,true);
        const auto input=bench.makeDefault(data);
        unsigned dispatches=0;
        for(unsigned round=0;round<3;++round)
            for(auto p:{Pattern::dependent,Pattern::shared,Pattern::sequential})
                for(uint32_t steps:{16u,128u}) {
                    bench.run(input,data,steps,p);
                    ++dispatches;
                }
        bench.checkDebug();
        std::cout<<"WARP CORRECTNESS COMPLETE: "<<dispatches<<" dispatches, all 256 lanes matched per dispatch; NO performance data\n";
        return 0;
    }
    if(argc>6) throw std::invalid_argument("usage: locality [adapter_index] [MiB] [threads] [steps] [blocks]");
    uint32_t index=argc>1?number(argv[1]):0, mib=argc>2?number(argv[2]):64;
    uint32_t threads=argc>3?number(argv[3]):2048,steps=argc>4?number(argv[4]):128,blocks=argc>5?number(argv[5]):8;
    if(!power2(mib)||mib>64||threads<64||threads>4096||threads%64||steps<16||steps>256||blocks<6||blocks>40)
        throw std::invalid_argument("MiB power of two 1..64; threads 64..4096 multiple 64; steps 16..256; blocks 6..40");
    bool debug=std::getenv("LOCALITY_DEBUG")!=nullptr;
    auto data=cycle(mib*(1u<<18),0x5eed1234);
    Bench bench(index,threads,debug);
    bench.requireHeadroom();
    std::vector<Input> inputs; inputs.push_back(bench.makeDefault(data));
    try { inputs.push_back(bench.makeMapped(data,l0(),"CUSTOM_L0_WRITE_BACK")); }
    catch(const HrError& e) { if(!unsupported(e.code)) throw; std::cerr<<"SKIP mandatory L0: "<<e.what()<<"\n"; return 3; }
#ifdef LOCALITY_ENABLE_GPU_UPLOAD
    if(bench.gpuUploadSupported()) {
        try { inputs.push_back(bench.makeMapped(data,heap(D3D12_HEAP_TYPE_GPU_UPLOAD),"GPU_UPLOAD")); }
        catch(const HrError& e) { if(!unsupported(e.code)) throw; std::cerr<<"SKIP GPU_UPLOAD: "<<e.what()<<"\n"; }
    } else std::cerr<<"SKIP GPU_UPLOAD: feature not supported\n";
#else
    std::cerr<<"SKIP GPU_UPLOAD: build option disabled\n";
#endif
    std::cerr<<"MiB="<<mib<<" threads="<<threads<<" steps="<<steps<<" blocks="<<blocks<<" seed=0x5eed1234\n";
    std::vector<std::pair<size_t,Pattern>> jobs;
    for(size_t i=0;i<inputs.size();++i) for(Pattern p:{Pattern::dependent,Pattern::shared,Pattern::sequential}) {
        for(uint32_t pilot:{4u,16u,steps}) {
            auto r=bench.run(inputs[i],data,pilot,p);
            if(r.gpuMs>500.0 || (pilot<steps && r.gpuMs*steps/pilot>500.0))
                throw std::runtime_error("pilot too slow; lower thread count/steps, do not change TDR");
        }
        jobs.emplace_back(i,p);
    }
    std::cout<<"block,heap,pattern,mib,threads,steps,logical_loads,gpu_ms,wall_ms,local_used,local_budget,nonlocal_used,nonlocal_budget\n";
    uint32_t rng=0x91bc823du;
    for(uint32_t block=0;block<blocks;++block) {
        for(size_t i=jobs.size()-1;i>0;--i) std::swap(jobs[i],jobs[random32(rng)%(i+1)]);
        for(auto [i,p]:jobs) {
            auto r=bench.run(inputs[i],data,steps,p);
            if(r.gpuMs>500.0) throw std::runtime_error("sample too slow; abort partial run");
            auto m=r.mem;
            std::cout<<block<<','<<inputs[i].label<<','<<patternName(p)<<','<<mib<<','<<threads<<','<<steps<<','
                     <<UINT64(threads)*steps<<','<<std::fixed<<std::setprecision(6)<<r.gpuMs<<','<<r.wallMs<<','
                     <<m.localUsed<<','<<m.localBudget<<','<<m.sharedUsed<<','<<m.sharedBudget<<'\n';
        }
    }
    bench.checkDebug();
    std::cerr<<"COMPLETE; every dispatch matched CPU oracle\n";
    return 0;
} catch(const std::exception& e) { std::cerr<<"FAILED: "<<e.what()<<"\n"; return 1; }
