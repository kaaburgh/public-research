// SPDX-License-Identifier: MIT
#pragma once
#include <cstdint>
#include <stdexcept>
#include <vector>
#include <numeric>
#include <algorithm>
namespace locality {
constexpr uint32_t group_size = 64;
enum class Pattern : uint32_t { dependent = 0, shared = 1, sequential = 2 };
inline bool power2(uint32_t n) { return n && !(n & (n-1)); }
inline uint32_t random32(uint32_t& s) { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
inline std::vector<uint32_t> cycle(uint32_t words, uint32_t seed) {
    if (!power2(words) || words < 64 || words > (1u<<24) || !seed) throw std::invalid_argument("invalid cycle");
    std::vector<uint32_t> order(words), next(words);
    std::iota(order.begin(), order.end(), 0u);
    for (uint32_t i=words-1; i>0; --i) std::swap(order[i], order[random32(seed) % (i+1)]);
    for (uint32_t i=0; i<words; ++i) next[order[i]]=order[(i+1)&(words-1)];
    return next;
}
inline uint32_t expected(const std::vector<uint32_t>& next, uint32_t lane, uint32_t threads, uint32_t steps, Pattern pattern) {
    const uint32_t mask=static_cast<uint32_t>(next.size()-1);
    if (pattern==Pattern::sequential) {
        uint32_t sum=0;
        for (uint32_t i=0;i<steps;++i) sum+=next[(lane+i*threads)&mask];
        return sum;
    }
    uint32_t x=((pattern==Pattern::shared ? lane/group_size : lane)*4099u)&mask;
    for (uint32_t i=0;i<steps;++i) x=next[x];
    return x;
}
}
