// SPDX-License-Identifier: MIT
#include "oracle.hpp"
#include <iostream>
using namespace locality;
static void check(bool v) { if (!v) throw std::runtime_error("oracle test failed"); }
int main() {
    unsigned checks=0;
    for (uint32_t n : {64u,256u,4096u,65536u}) {
        auto a=cycle(n,0x5eed1234), b=cycle(n,0x5eed1234);
        check(a==b); ++checks;
        std::vector<bool> seen(n); uint32_t x=0;
        for (uint32_t i=0;i<n;++i) { check(x<n && !seen[x]); seen[x]=true; x=a[x]; }
        check(x==0); ++checks;
        for (uint32_t i=0;i<64;++i) { check(expected(a,i,64,n,Pattern::dependent)==((i*4099u)&(n-1))); ++checks; }
        for (uint32_t i=0;i<64;++i) { check(expected(a,i,64,31,Pattern::shared)==expected(a,0,64,31,Pattern::shared)); ++checks; }
    }
    std::vector<uint32_t> straight(64);
    for(uint32_t i=0;i<64;++i) straight[i]=(i+1)&63;
    check(expected(straight,1,64,7,Pattern::dependent)==10); ++checks;
    check(expected(straight,65,128,7,Pattern::shared)==10); ++checks;
    check(expected(straight,0,4,3,Pattern::sequential)==15); ++checks;
    bool threw=false; try { cycle(63,1); } catch(const std::invalid_argument&) { threw=true; }
    check(threw); ++checks;
    std::cout << checks << " checks passed\n";
}
