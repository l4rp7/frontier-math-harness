// Verification-gated C++17 polychromatic Z_q tabu searcher for Van der Waerden
// lower-bound constructions (3-colorings of Z_q with zero monochromatic k-APs
// and strictly polychromatic k-AP coverage).
//
// Author: Shlok Bendkule (l4rp7)
// ORCID: 0009-0004-8376-4387
// License: MIT

#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>

namespace {

struct AP {
    std::vector<int> pts;
};

struct SearchResult {
    bool found = false;
    bool strictly_polychromatic = false;
    int mono_violations = -1;
    int missing_color_aps = -1;
    int iterations = 0;
    int restarts = 0;
    double elapsed_ms = 0.0;
    std::vector<int> coloring;
};

// Build all distinct unordered non-constant k-term arithmetic progressions in Z_q.
// For prime q and k <= q, each step d in 1..(q-1)/2 generates q distinct k-APs.
std::vector<AP> build_aps(int q, int k) {
    std::vector<AP> aps;
    int half = (q - 1) / 2;
    aps.reserve(static_cast<size_t>(q) * static_cast<size_t>(half));
    for (int d = 1; d <= half; ++d) {
        for (int a = 0; a < q; ++a) {
            AP ap;
            ap.pts.resize(k);
            for (int j = 0; j < k; ++j) {
                ap.pts[j] = (a + j * d) % q;
            }
            aps.push_back(std::move(ap));
        }
    }
    return aps;
}

// Independent zero-tolerance verifier: checks ALL non-constant k-APs in Z_q
// (every a in 0..q-1 and every d in 1..q-1).
void verify_coloring(int q, int k, const std::vector<int>& col,
                     int& mono_count, int& non_poly_count) {
    mono_count = 0;
    non_poly_count = 0;
    for (int d = 1; d < q; ++d) {
        for (int a = 0; a < q; ++a) {
            int mask = 0;
            for (int j = 0; j < k; ++j) {
                int c = col[(a + j * d) % q];
                mask |= (1 << c);
            }
            if (mask == 1 || mask == 2 || mask == 4) {
                ++mono_count;
            }
            if (mask != 7) {
                ++non_poly_count;
            }
        }
    }
}

// Polychromatic tabu search over Z_q with 3 colors.
// Minimizes the number of k-APs missing at least one of the 3 colors
// (strictly polychromatic objective: 0 implies every k-AP hits all 3 colors,
// and in particular 0 monochromatic k-APs).
SearchResult run_polychromatic_tabu(int q, int k, uint64_t seed,
                                    int max_restarts = 40,
                                    int max_iters = 50000) {
    auto t0 = std::chrono::steady_clock::now();
    const int num_colors = 3;
    std::vector<AP> aps = build_aps(q, k);
    const int num_aps = static_cast<int>(aps.size());

    // Incidence list: for each vertex v in Z_q, which AP indices contain v.
    std::vector<std::vector<int>> inc(q);
    for (int idx = 0; idx < num_aps; ++idx) {
        for (int v : aps[idx].pts) {
            inc[v].push_back(idx);
        }
    }

    auto ap_penalty = [](int c0, int c1, int c2) -> int {
        int zeros = (c0 == 0) + (c1 == 0) + (c2 == 0);
        // Strongly penalize monochromatic APs (zeros == 2) and penalize 2-color APs (zeros == 1)
        return (zeros == 2) ? 10 : zeros;
    };

    std::mt19937_64 rng(seed);
    std::uniform_int_distribution<int> col_dist(0, num_colors - 1);
    std::uniform_int_distribution<int> tenure_dist(4, std::max(6, q / 3));

    SearchResult res;
    std::vector<int> best_col(q, 0);
    int global_best_energy = 1e9;

    for (int restart = 0; restart < max_restarts; ++restart) {
        std::vector<int> col(q);
        for (int v = 0; v < q; ++v) col[v] = col_dist(rng);

        // Per-AP color counts
        std::vector<int> cnt(num_aps * 3, 0);
        int energy = 0;
        for (int idx = 0; idx < num_aps; ++idx) {
            for (int v : aps[idx].pts) {
                ++cnt[idx * 3 + col[v]];
            }
            energy += ap_penalty(cnt[idx * 3], cnt[idx * 3 + 1], cnt[idx * 3 + 2]);
        }

        std::vector<int> tabu_until(q * 3, 0);
        int best_energy = energy;

        for (int iter = 1; iter <= max_iters; ++iter) {
            if (energy == 0) {
                auto t1 = std::chrono::steady_clock::now();
                res.found = true;
                res.strictly_polychromatic = true;
                res.iterations = iter;
                res.restarts = restart + 1;
                res.elapsed_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
                res.coloring = col;
                verify_coloring(q, k, res.coloring, res.mono_violations, res.missing_color_aps);
                return res;
            }

            int best_v = -1;
            int best_c = -1;
            int best_delta = 1e9;
            int tie_count = 0;

            for (int v = 0; v < q; ++v) {
                int old_c = col[v];
                for (int new_c = 0; new_c < num_colors; ++new_c) {
                    if (new_c == old_c) continue;
                    int delta = 0;
                    for (int idx : inc[v]) {
                        int c0 = cnt[idx * 3];
                        int c1 = cnt[idx * 3 + 1];
                        int c2 = cnt[idx * 3 + 2];
                        int before = ap_penalty(c0, c1, c2);
                        int nc[3] = {c0, c1, c2};
                        --nc[old_c];
                        ++nc[new_c];
                        int after = ap_penalty(nc[0], nc[1], nc[2]);
                        delta += (after - before);
                    }
                    bool is_tabu = (tabu_until[v * 3 + new_c] > iter);
                    bool aspiration = (energy + delta < best_energy);
                    if (is_tabu && !aspiration) continue;

                    if (delta < best_delta) {
                        best_delta = delta;
                        best_v = v;
                        best_c = new_c;
                        tie_count = 1;
                    } else if (delta == best_delta) {
                        ++tie_count;
                        if (static_cast<int>(rng() % tie_count) == 0) {
                            best_v = v;
                            best_c = new_c;
                        }
                    }
                }
            }

            if (best_v == -1) break;

            int old_c = col[best_v];
            col[best_v] = best_c;
            for (int idx : inc[best_v]) {
                --cnt[idx * 3 + old_c];
                ++cnt[idx * 3 + best_c];
            }
            energy += best_delta;
            tabu_until[best_v * 3 + old_c] = iter + tenure_dist(rng);

            if (energy < best_energy) {
                best_energy = energy;
                if (best_energy < global_best_energy) {
                    global_best_energy = best_energy;
                    best_col = col;
                }
            }
        }
    }

    auto t1 = std::chrono::steady_clock::now();
    res.coloring = best_col;
    res.elapsed_ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    res.restarts = max_restarts;
    verify_coloring(q, k, res.coloring, res.mono_violations, res.missing_color_aps);
    res.found = (res.mono_violations == 0);
    res.strictly_polychromatic = (res.missing_color_aps == 0);
    return res;
}

bool run_case(int q, int k, uint64_t seed) {
    SearchResult r = run_polychromatic_tabu(q, k, seed);
    std::string s;
    s.reserve(q);
    for (int c : r.coloring) s.push_back(static_cast<char>('0' + c));

    std::cout << "[Z_" << q << ", " << k << "-AP] "
              << (r.mono_violations == 0 ? "PASS" : "FAIL")
              << " | mono_APs=" << r.mono_violations
              << " | non_polychromatic_APs=" << r.missing_color_aps
              << " | restarts=" << r.restarts
              << " | iters=" << r.iterations
              << " | time=" << r.elapsed_ms << " ms\n"
              << "  coloring: " << s << "\n";
    return r.mono_violations == 0;
}

}  // namespace

int main(int argc, char** argv) {
    if (argc == 3 || argc == 4) {
        int q = std::stoi(argv[1]);
        int k = std::stoi(argv[2]);
        uint64_t seed = (argc == 4) ? std::stoull(argv[3]) : 20261206ULL;
        return run_case(q, k, seed) ? 0 : 1;
    }

    std::cout << "=== Van der Waerden Polychromatic Z_q Tabu Searcher ===\n";
    bool ok1 = run_case(19, 7, 20261206ULL);
    bool ok2 = run_case(43, 8, 20261207ULL);
    return (ok1 && ok2) ? 0 : 1;
}
