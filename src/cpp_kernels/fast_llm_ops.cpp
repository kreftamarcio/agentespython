#include <nanobind/nanobind.h>
#include <nanobind/stl/vector.h>
#include <vector>
#include <cmath>
#include <numeric>
#include <algorithm>
#include <stdexcept>

namespace nb = nanobind;

// 1. Vector Dot Product (AVX2/FMA auto-vectorizable)
float dot_product_cpp(const std::vector<float>& a, const std::vector<float>& b) {
    if (a.size() != b.size()) {
        throw std::invalid_argument("Vectors must have equal length for dot product");
    }
    float sum = 0.0f;
    const size_t n = a.size();
    const float* a_ptr = a.data();
    const float* b_ptr = b.data();
    #pragma GCC ivdep
    for (size_t i = 0; i < n; ++i) {
        sum += a_ptr[i] * b_ptr[i];
    }
    return sum;
}

// 2. Numerically Stable Softmax
std::vector<float> fast_softmax_cpp(const std::vector<float>& input) {
    if (input.empty()) return {};
    float max_val = *std::max_element(input.begin(), input.end());
    std::vector<float> result(input.size());
    float sum_exp = 0.0f;
    const size_t n = input.size();
    const float* in_ptr = input.data();
    float* out_ptr = result.data();

    #pragma GCC ivdep
    for (size_t i = 0; i < n; ++i) {
        float e = std::exp(in_ptr[i] - max_val);
        out_ptr[i] = e;
        sum_exp += e;
    }
    float inv_sum = 1.0f / (sum_exp > 0.0f ? sum_exp : 1.0f);
    #pragma GCC ivdep
    for (size_t i = 0; i < n; ++i) {
        out_ptr[i] *= inv_sum;
    }
    return result;
}

// 3. Root Mean Square Layer Normalization (RMSNorm - LLaMA / DeepSeek / Mistral)
std::vector<float> fast_rmsnorm_cpp(const std::vector<float>& x, const std::vector<float>& weight, float eps) {
    size_t n = x.size();
    if (n != weight.size() || n == 0) {
        throw std::invalid_argument("Size mismatch or empty vector for RMSNorm");
    }
    const float* x_ptr = x.data();
    const float* w_ptr = weight.data();
    float sum_sq = 0.0f;
    #pragma GCC ivdep
    for (size_t i = 0; i < n; ++i) {
        sum_sq += x_ptr[i] * x_ptr[i];
    }
    float rms = 1.0f / std::sqrt((sum_sq / static_cast<float>(n)) + eps);
    std::vector<float> out(n);
    float* out_ptr = out.data();
    #pragma GCC ivdep
    for (size_t i = 0; i < n; ++i) {
        out_ptr[i] = x_ptr[i] * rms * w_ptr[i];
    }
    return out;
}

// 4. SwiGLU Gated Activation (LLaMA / Mistral / DeepSeek MLP)
std::vector<float> fast_swiglu_cpp(const std::vector<float>& gate, const std::vector<float>& up) {
    if (gate.size() != up.size()) {
        throw std::invalid_argument("Size mismatch in SwiGLU inputs");
    }
    size_t n = gate.size();
    const float* g_ptr = gate.data();
    const float* u_ptr = up.data();
    std::vector<float> out(n);
    float* o_ptr = out.data();

    #pragma GCC ivdep
    for (size_t i = 0; i < n; ++i) {
        float g = g_ptr[i];
        float silu = g / (1.0f + std::exp(-g));
        o_ptr[i] = silu * u_ptr[i];
    }
    return out;
}

// 5. Rotary Positional Embeddings (RoPE)
std::vector<float> fast_rope_cpp(const std::vector<float>& x, const std::vector<float>& cos_freq, const std::vector<float>& sin_freq) {
    size_t n = x.size();
    if (n % 2 != 0 || n != cos_freq.size() || n != sin_freq.size()) {
        throw std::invalid_argument("Invalid dimensions for RoPE (must be even length and match freq sizes)");
    }
    const float* x_ptr = x.data();
    const float* c_ptr = cos_freq.data();
    const float* s_ptr = sin_freq.data();
    std::vector<float> out(n);
    float* o_ptr = out.data();

    for (size_t i = 0; i < n; i += 2) {
        float x0 = x_ptr[i];
        float x1 = x_ptr[i + 1];
        float c0 = c_ptr[i];
        float s0 = s_ptr[i];
        o_ptr[i]     = x0 * c0 - x1 * s0;
        o_ptr[i + 1] = x0 * s0 + x1 * c0;
    }
    return out;
}

NB_MODULE(fast_llm_ops, m) {
    m.doc() = "High-Performance C++ LLM Inference Kernels via Nanobind (AVX2/FMA Optimized)";
    m.def("dot_product", &dot_product_cpp, "Compute fast dot product in C++");
    m.def("fast_softmax", &fast_softmax_cpp, "Compute numerically stable Softmax in C++");
    m.def("fast_rmsnorm", &fast_rmsnorm_cpp, "Compute fast RMSNorm in C++ (Llama/DeepSeek)",
          nb::arg("x"), nb::arg("weight"), nb::arg("eps") = 1e-6f);
    m.def("fast_swiglu", &fast_swiglu_cpp, "Compute SwiGLU activation in C++ (LLaMA/Mistral)",
          nb::arg("gate"), nb::arg("up"));
    m.def("fast_rope", &fast_rope_cpp, "Compute Rotary Positional Embeddings in C++",
          nb::arg("x"), nb::arg("cos_freq"), nb::arg("sin_freq"));
}
