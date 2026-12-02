// SPDX-License-Identifier: MIT
// Independent synthetic overlap-query experiment, no translator code.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>
#include <utility>
using U=uint64_t;
struct Range { U lo,hi,id; };
struct Query { U lo,hi; };
static void require(bool b){if(!b)throw std::runtime_error("validation failed");}
static U rng(U& x){x^=x<<13;x^=x>>7;x^=x<<17;return x;}
struct Index {
    std::vector<Range> sorted;
    std::vector<U> prefix, tree;
    size_t base=1;
    explicit Index(const std::vector<Range>& rs):sorted(rs){
        for(auto r:rs)require(r.lo<r.hi);
        std::sort(sorted.begin(),sorted.end(),[](auto a,auto b){return a.lo<b.lo;});
        while(base<sorted.size())base*=2;
        tree.assign(base*2,0);prefix.resize(sorted.size());
        U top=0;
        for(size_t i=0;i<sorted.size();++i){top=std::max(top,sorted[i].hi);prefix[i]=top;tree[base+i]=sorted[i].hi;}
        for(size_t i=base-1;i>0;--i)tree[i]=std::max(tree[2*i],tree[2*i+1]);
    }
    template<class F> void scan(Query q,F f)const{
        if(q.lo>=q.hi)return;
        size_t end=std::lower_bound(sorted.begin(),sorted.end(),q.hi,[](auto r,U hi){return r.lo<hi;})-sorted.begin();
        size_t begin=std::upper_bound(prefix.begin(),prefix.end(),q.lo)-prefix.begin();
        for(size_t i=begin;i<end;++i)if(sorted[i].hi>q.lo)f(sorted[i].id);
    }
    template<class F> void visit(size_t node,size_t left,size_t right,Query q,F& f)const{
        if(left>=sorted.size()||tree[node]<=q.lo||sorted[left].lo>=q.hi)return;
        if(right-left==1){f(sorted[left].id);return;}
        size_t mid=(left+right)/2;
        visit(node*2,left,mid,q,f);visit(node*2+1,mid,right,q,f);
    }
    template<class F> void search(Query q,F f)const{if(q.lo<q.hi)visit(1,0,base,q,f);}
};
template<class F> static void linear(const std::vector<Range>& rs,Query q,F f){if(q.lo<q.hi)for(auto r:rs)if(r.lo<q.hi&&r.hi>q.lo)f(r.id);}
static void exact(const std::vector<Range>& rs,const std::vector<Query>& qs){
    Index ix(rs);
    for(auto q:qs){std::vector<U>a,b,c;linear(rs,q,[&](U x){a.push_back(x);});ix.scan(q,[&](U x){b.push_back(x);});ix.search(q,[&](U x){c.push_back(x);});for(auto* v:{&a,&b,&c})std::sort(v->begin(),v->end());require(a==b&&a==c);}
}
struct Work {std::string name;std::vector<Range> rs;std::vector<Query> qs;};
static Work workload(int type,size_t n,size_t queries){
    Work w;w.name=std::vector<std::string>{"sparse","clustered","long-alias","broad"}.at(type);
    U seed=0x5eed1234+type;constexpr U stride=65536;
    for(size_t i=0;i<n;++i){U lo=type==1?(rng(seed)%64)*stride+(rng(seed)%4096):i*stride;U len=4096+rng(seed)%32768;if(type==2&&i%127==0)len=n*stride;w.rs.push_back({lo,lo+len,i+1});}
    for(size_t i=w.rs.size();i>1;--i)std::swap(w.rs[i-1],w.rs[rng(seed)%i]);
    U span=(type==1?64:n)*stride;
    for(size_t i=0;i<queries;++i){U lo=rng(seed)%span;U len=type==3?span/4:4096;w.qs.push_back({lo,lo+len});}
    return w;
}
static volatile U sink=0;
static double run(const Work& w,const Index& ix,int mode){
    auto t=std::chrono::steady_clock::now();U total=0;
    for(auto q:w.qs){auto emit=[&](U id){total+=id;};if(mode==0)linear(w.rs,q,emit);else if(mode==1)ix.scan(q,emit);else ix.search(q,emit);}
    sink=total;return std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-t).count();
}
struct Mutation { size_t index; Range value; };
struct Epoch { std::vector<Mutation> changes; std::vector<Query> qs; };
static std::vector<Epoch> epochs(const Work& initial,size_t queriesPerEpoch,size_t changesPerEpoch,int type){
    std::vector<Epoch> out; U seed=0x789abcde + type+queriesPerEpoch+changesPerEpoch;
    for(size_t begin=0;begin<initial.qs.size();begin+=queriesPerEpoch){
        Epoch ep;
        ep.qs.assign(initial.qs.begin()+begin,initial.qs.begin()+std::min(initial.qs.size(),begin+queriesPerEpoch));
        for(size_t j=0;j<changesPerEpoch;++j){
            size_t i=rng(seed)%initial.rs.size();U lo=(rng(seed)%initial.rs.size())*65536;
            U len=4096+rng(seed)%32768;
            if(type==2 && j%13==0)len=initial.rs.size()*65536;
            ep.changes.push_back({i,{lo,lo+len,initial.rs[i].id}});
        }
        out.push_back(std::move(ep));
    }
    return out;
}
static void mutate(std::vector<Range>& rs,const Epoch& ep){for(const auto& m:ep.changes)rs[m.index]=m.value;}
static double churn(const Work& w,const std::vector<Epoch>& es,int mode,U& checksum){
    auto rs=w.rs; U total=0;auto t=std::chrono::steady_clock::now();
    for(const auto& ep:es){
        mutate(rs,ep);
        if(mode==0){for(auto q:ep.qs)linear(rs,q,[&](U id){total+=id;});}
        else{
            Index ix(rs);
            for(auto q:ep.qs){auto emit=[&](U id){total+=id;};if(mode==1)ix.scan(q,emit);else ix.search(q,emit);}
        }
    }
    sink=total;checksum=total;return std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-t).count();
}
static int runChurn(){
    std::cout<<"workload,block,mode,ranges,queries,queries_per_epoch,mutations_per_epoch,total_us,checksum\n";
    size_t validated=0;
    for(int t:{0,2}){
        auto w=workload(t,4096,2048);
        for(size_t q:{16u,64u,256u,1024u})for(size_t changes:{1u,32u}){
            auto es=epochs(w,q,changes,t);auto rs=w.rs;
            for(const auto& ep:es){mutate(rs,ep);exact(rs,ep.qs);validated+=ep.qs.size();}
            U want=0,got=0;churn(w,es,0,want);
            for(int m:{1,2}){churn(w,es,m,got);require(got==want);}
            U seed=0xfedcbau+q+changes+t;
            for(int b=0;b<9;++b){int order[]={0,1,2};for(int i=2;i>0;--i)std::swap(order[i],order[rng(seed)%(i+1)]);
                for(int m:order){double us=churn(w,es,m,got);require(got==want);std::cout<<w.name<<','<<b<<','<<m<<','<<w.rs.size()<<','<<w.qs.size()<<','<<q<<','<<changes<<','<<us<<','<<got<<'\n';}
            }
        }
    }
    std::cerr<<validated<<" dynamic exact overlap checks passed\n";
    return 0;
}
int main(int argc,char** argv){
    if(argc==2&&std::string(argv[1])=="--churn")return runChurn();
    require(argc==1);
    exact({},{{0,1},{1,1}});exact({{0,1,1},{1,2,2},{0,2,3},{1,2,4},{std::numeric_limits<U>::max()-1,std::numeric_limits<U>::max(),5}},{{0,1},{1,2},{2,3},{1,1},{3,2},{0,std::numeric_limits<U>::max()},{std::numeric_limits<U>::max()-1,std::numeric_limits<U>::max()}});
    size_t validated=9;
    for(int t=0;t<4;++t)for(size_t n:{1u,7u,128u,4096u}){auto w=workload(t,n,200);exact(w.rs,w.qs);validated+=w.qs.size();}
    std::cerr<<validated<<" exact overlap checks passed\n";
    std::cout<<"workload,block,mode,ranges,queries,hits,query_us,build_us\n";
    for(int t=0;t<4;++t){auto w=workload(t,4096,2048);exact(w.rs,w.qs);U hits=0;for(auto q:w.qs)linear(w.rs,q,[&](U){++hits;});Index warm(w.rs);for(int m=0;m<3;++m)run(w,warm,m);U seed=0xabcdef+t;
        for(int b=0;b<11;++b){auto start=std::chrono::steady_clock::now();Index ix(w.rs);double build=std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count();int order[]={0,1,2};for(int i=2;i>0;--i)std::swap(order[i],order[rng(seed)%(i+1)]);for(int m:order){double us=run(w,ix,m);std::cout<<w.name<<','<<b<<','<<m<<','<<w.rs.size()<<','<<w.qs.size()<<','<<hits<<','<<us<<','<<build<<'\n';}}
    }
}
