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
