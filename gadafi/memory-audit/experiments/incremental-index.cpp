// SPDX-License-Identifier: MIT
// Synthetic dynamic range index; no external runtime source.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using U=uint64_t;
struct Range { U lo,hi; size_t id; };
struct Query { U lo,hi; };
static void req(bool x){if(!x)throw std::runtime_error("validation failed");}
static U rnd(U& s){s^=s<<13;s^=s>>7;s^=s<<17;return s;}
static bool less(Range a,Range b){return a.lo<b.lo||(a.lo==b.lo&&a.id<b.id);}
// Stable node IDs; 0 sentinel; erase old key before changing it.
struct Treap {
    struct Node {Range r{};size_t l=0,rgt=0;U pri=0,maxHi=0;};
    std::vector<Node> n;size_t root=0;
    explicit Treap(const std::vector<Range>& rs):n(rs.size()+1){
        U seed=0x5eed1234;
        for(auto r:rs){auto i=r.id;req(i>0&&i<n.size()&&n[i].pri==0&&r.lo<r.hi);n[i].r=r;n[i].pri=rnd(seed);n[i].maxHi=r.hi;root=insert(root,i);}
    }
    void fix(size_t x){auto& a=n[x];a.maxHi=std::max({a.r.hi,n[a.l].maxHi,n[a.rgt].maxHi});}
    bool higher(size_t a,size_t b)const{return n[a].pri>n[b].pri||(n[a].pri==n[b].pri&&a>b);}
    size_t rotateRight(size_t x){size_t y=n[x].l;n[x].l=n[y].rgt;n[y].rgt=x;fix(x);fix(y);return y;}
    size_t rotateLeft(size_t x){size_t y=n[x].rgt;n[x].rgt=n[y].l;n[y].l=x;fix(x);fix(y);return y;}
    size_t insert(size_t x,size_t i){if(!x)return i;if(less(n[i].r,n[x].r)){n[x].l=insert(n[x].l,i);if(higher(n[x].l,x))return rotateRight(x);}else{n[x].rgt=insert(n[x].rgt,i);if(higher(n[x].rgt,x))return rotateLeft(x);}fix(x);return x;}
    size_t merge(size_t a,size_t b){if(!a||!b)return a?a:b;if(higher(a,b)){n[a].rgt=merge(n[a].rgt,b);fix(a);return a;}n[b].l=merge(a,n[b].l);fix(b);return b;}
    size_t erase(size_t x,size_t i){req(x!=0);if(x==i)return merge(n[x].l,n[x].rgt);if(less(n[i].r,n[x].r))n[x].l=erase(n[x].l,i);else n[x].rgt=erase(n[x].rgt,i);fix(x);return x;}
    void update(Range r){auto i=r.id;req(i>0&&i<n.size()&&r.lo<r.hi);root=erase(root,i);n[i].r=r;n[i].l=n[i].rgt=0;n[i].maxHi=r.hi;root=insert(root,i);}
    template<class F> void visit(size_t x,Query q,F& f)const{if(!x||n[x].maxHi<=q.lo)return;const auto& a=n[x];visit(a.l,q,f);if(a.r.lo>=q.hi)return;if(a.r.hi>q.lo)f(a.r.id);visit(a.rgt,q,f);}
    template<class F> void search(Query q,F f)const{if(q.lo<q.hi)visit(root,q,f);}
    U audit(size_t x,const Range* lo,const Range* hi,std::vector<bool>& seen)const{if(!x)return 0;req(x<n.size()&&!seen[x]);seen[x]=true;const auto& a=n[x];req(a.r.id==x&&(!lo||less(*lo,a.r))&&(!hi||less(a.r,*hi)));if(a.l)req(higher(x,a.l));if(a.rgt)req(higher(x,a.rgt));U m=std::max({a.r.hi,audit(a.l,lo,&a.r,seen),audit(a.rgt,&a.r,hi,seen)});req(m==a.maxHi);return m;}
    void audit()const{std::vector<bool> seen(n.size());audit(root,nullptr,nullptr,seen);req(std::count(seen.begin(),seen.end(),true)==static_cast<ptrdiff_t>(n.size()-1));}
};
struct Sorted {
    std::vector<Range> rs;std::vector<U> mx;size_t base=1;
    explicit Sorted(const std::vector<Range>& r):rs(r){std::sort(rs.begin(),rs.end(),less);while(base<rs.size())base*=2;mx.resize(2*base);for(size_t i=0;i<rs.size();++i)mx[base+i]=rs[i].hi;for(size_t i=base-1;i;i--)mx[i]=std::max(mx[i*2],mx[i*2+1]);}
    template<class F> void visit(size_t x,size_t l,size_t r,Query q,F& f)const{if(l>=rs.size()||mx[x]<=q.lo||rs[l].lo>=q.hi)return;if(r-l==1){f(rs[l].id);return;}size_t m=(l+r)/2;visit(x*2,l,m,q,f);visit(x*2+1,m,r,q,f);}
    template<class F> void search(Query q,F f)const{if(q.lo<q.hi)visit(1,0,base,q,f);}
};
template<class F> void linear(const std::vector<Range>& rs,Query q,F f){if(q.lo<q.hi)for(auto r:rs)if(r.lo<q.hi&&r.hi>q.lo)f(r.id);}
struct Epoch {std::vector<Range> changes;std::vector<Query> queries;};
struct Work {std::vector<Range> rs;std::vector<Epoch> epochs;};
static Work make(int type,size_t per,size_t mutations){
    constexpr size_t N=4096,Q=2048;constexpr U stride=65536;U seed=0x12345678u+type*100000+per*100+mutations;Work w;
    auto range=[&](size_t id){U lo=type==1?(rnd(seed)%64)*stride+rnd(seed)%4096:(rnd(seed)%N)*stride;U len=4096+rnd(seed)%32768;if(type==2&&id%127==0)len=N*stride;return Range{lo,lo+len,id};};
    for(size_t id=1;id<=N;++id)w.rs.push_back(range(id));
    for(size_t i=0;i<Q;i+=per){Epoch e;for(size_t j=0;j<mutations;j++)e.changes.push_back(range(1+rnd(seed)%N));for(size_t j=0;j<per;j++){U lo=rnd(seed)%((type==1?64:N)*stride);e.queries.push_back({lo,lo+4096});}w.epochs.push_back(std::move(e));}return w;
}
static size_t validate(const Work& w){auto rs=w.rs;Treap t(rs);t.audit();size_t checks=0;for(auto& e:w.epochs){for(auto r:e.changes){rs[r.id-1]=r;t.update(r);}t.audit();Sorted s(rs);for(auto q:e.queries){std::vector<size_t>a,b,c;linear(rs,q,[&](size_t i){a.push_back(i);});s.search(q,[&](size_t i){b.push_back(i);});t.search(q,[&](size_t i){c.push_back(i);});for(auto* v:{&a,&b,&c})std::sort(v->begin(),v->end());req(a==b&&a==c);++checks;}}return checks;}
static volatile U sink;
static double run(const Work& w,int mode,U& sum){auto rs=w.rs;sum=0;auto start=std::chrono::steady_clock::now();auto emit=[&](size_t id){sum+=id;};
    if(mode==2){Treap t(rs);for(auto& e:w.epochs){for(auto r:e.changes)t.update(r);for(auto q:e.queries)t.search(q,emit);}}
    else for(auto& e:w.epochs){for(auto r:e.changes)rs[r.id-1]=r;if(mode==1){Sorted s(rs);for(auto q:e.queries)s.search(q,emit);}else for(auto q:e.queries)linear(rs,q,emit);}
    sink=sum;return std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count();}
int main(int argc,char** argv){bool validateOnly=argc==2&&std::string(argv[1])=="--validate";req(argc==1||validateOnly);size_t checks=0;
    // Half-open endpoints, duplicate ranges, and moving a node to a duplicate key.
    std::vector<Range> edge{{0,1,1},{1,2,2},{1,2,3}};Treap t(edge);t.audit();t.update({0,1,3});t.audit();std::vector<size_t> hits;t.search({1,2},[&](size_t id){hits.push_back(id);});req(hits==std::vector<size_t>{2});
    if(!validateOnly)std::cout<<"workload,queries_per_epoch,mutations_per_epoch,block,mode,total_us,checksum\n";
    for(int type=0;type<3;++type)for(size_t per:{16u,64u,256u,1024u})for(size_t mut:{1u,32u,256u}){auto w=make(type,per,mut);checks+=validate(w);if(validateOnly)continue;U want=0,got=0;run(w,0,want);for(int m:{1,2}){run(w,m,got);req(want==got);}U seed=0xfedcbau+type+per+mut;for(int b=0;b<9;b++){int order[]={0,1,2};for(int i=2;i>0;--i)std::swap(order[i],order[rnd(seed)%(i+1)]);for(int m:order){double us=run(w,m,got);req(got==want);std::cout<<type<<','<<per<<','<<mut<<','<<b<<','<<m<<','<<us<<','<<got<<'\n';}}}
    std::cerr<<checks<<" exact dynamic query checks passed; tree invariants checked after every epoch\n";
}
