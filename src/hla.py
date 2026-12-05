"""Second-order Higher-order Linear Attention (arXiv 2510.27258v3), reimplemented from the paper's equations.

Variants of the decayed masked state update:
  paper          serial: G_t = g G_{t-1} + k k^T C_{t-1}       (Section 4.3, Algorithm 1)
                 concat: G = rB GA + GB + SB (rB CA)            (Section 4.3, decayed semidirect product)
  serial_matched concat: G = rB GA + GB + SB CA                 (the concat whose single-token case is the paper serial update)
  corrected      serial: G_t = g^2 G_{t-1} + g k k^T C_{t-1}
                 concat: G = rB^2 GA + GB + rB SB CA
The same rule applies to h with m in place of C. At g = 1 all three coincide with Theorem 1.
"""
import numpy as np

VARIANTS = ("paper", "serial_matched", "corrected")


def make_inputs(seed, n, d, dv, dtype=np.float64):
    rng = np.random.default_rng(seed)
    q = rng.standard_normal((n, d)) / np.sqrt(d)
    k = rng.standard_normal((n, d)) / np.sqrt(d)
    v = rng.standard_normal((n, dv))
    return q.astype(dtype), k.astype(dtype), v.astype(dtype)


def dense_masked_theorem1(q, k, v):
    """Row t of ((W W^T) Hadamard L) V with W = L Hadamard (Q K^T), L lower triangular with diagonal."""
    w = np.tril(q @ k.T)
    return np.tril(w @ w.T) @ v


def dense_decayed_reference(q, k, v, gamma):
    """o_t = q_t^T sum_{i<=j<=t} g^(t-i) g^(t-j) k_i k_i^T q_j v_j^T.

    This is the decayed unmasked operator q_t^T S_t C_t restricted to the pairs i <= j that Theorem 1 keeps.
    The paper does not write a decayed dense target; this one is our choice and reduces to Theorem 1 at g = 1.
    """
    n = q.shape[0]
    kq = q @ k.T
    m_ij = np.triu(k @ q.T)
    out = np.zeros((n, v.shape[1]), dtype=q.dtype)
    for t in range(n):
        idx = np.arange(t + 1)
        decay = gamma ** (t - idx)
        a = decay * kq[t, : t + 1]
        r = a @ m_ij[: t + 1, : t + 1]
        out[t] = (r * decay) @ v[: t + 1]
    return out


def token_segment(qt, kt, vt, gamma):
    d, dv = qt.shape[0], vt.shape[0]
    return (np.outer(kt, kt), np.outer(qt, vt), qt.copy(), np.zeros((d, dv), qt.dtype), np.zeros(d, qt.dtype), gamma)


def identity_segment(d, dv, dtype=np.float64):
    return (np.zeros((d, d), dtype), np.zeros((d, dv), dtype), np.zeros(d, dtype),
            np.zeros((d, dv), dtype), np.zeros(d, dtype), 1.0)


def combine(a, b, variant):
    sa, ca, ma, ga, ha, ra = a
    sb, cb, mb, gb, hb, rb = b
    s = rb * sa + sb
    c = rb * ca + cb
    m = rb * ma + mb
    if variant == "paper":
        g = rb * ga + gb + sb @ (rb * ca)
        h = rb * ha + hb + sb @ (rb * ma)
    elif variant == "serial_matched":
        g = rb * ga + gb + sb @ ca
        h = rb * ha + hb + sb @ ma
    elif variant == "corrected":
        g = rb * rb * ga + gb + rb * (sb @ ca)
        h = rb * rb * ha + hb + rb * (sb @ ma)
    else:
        raise ValueError(variant)
    return (s, c, m, g, h, ra * rb)


def output(qt, state, normalize=False, eps=1e-6):
    s, c, m, g, h, _ = state
    num = qt @ (s @ c - g)
    if not normalize:
        return num
    return num / (qt @ (s @ m - h) + eps)


def serial(q, k, v, gamma, variant, normalize=False):
    """Token-by-token recurrence. 'paper' follows Section 4.3; 'corrected' squares the decay on G and h."""
    n, d = q.shape
    dv = v.shape[1]
    s = np.zeros((d, d), q.dtype)
    c = np.zeros((d, dv), q.dtype)
    m = np.zeros(d, q.dtype)
    g = np.zeros((d, dv), q.dtype)
    h = np.zeros(d, q.dtype)
    out = np.zeros((n, dv), q.dtype)
    for t in range(n):
        kk = np.outer(k[t], k[t])
        if variant in ("paper", "serial_matched"):
            g = gamma * g + kk @ c
            h = gamma * h + kk @ m
        elif variant == "corrected":
            g = gamma * gamma * g + gamma * (kk @ c)
            h = gamma * gamma * h + gamma * (kk @ m)
        else:
            raise ValueError(variant)
        s = gamma * s + kk
        c = gamma * c + np.outer(q[t], v[t])
        m = gamma * m + q[t]
        out[t] = output(q[t], (s, c, m, g, h, None), normalize)
    return out


def left_fold(q, k, v, gamma, variant, normalize=False):
    """Inclusive states by folding single-token segments left to right with combine()."""
    n, d = q.shape
    dv = v.shape[1]
    state = identity_segment(d, dv, q.dtype)
    out = np.zeros((n, dv), q.dtype)
    for t in range(n):
        state = combine(state, token_segment(q[t], k[t], v[t], gamma), variant)
        out[t] = output(q[t], state, normalize)
    return out


def blelloch(q, k, v, gamma, variant, normalize=False):
    """Exclusive Blelloch scan over single-token segments, then the local inclusive step (Theorem 2)."""
    n, d = q.shape
    dv = v.shape[1]
    if n & (n - 1):
        raise ValueError("n must be a power of two")
    tokens = [token_segment(q[t], k[t], v[t], gamma) for t in range(n)]
    a = list(tokens)
    step = 1
    while step < n:
        for i in range(0, n, 2 * step):
            a[i + 2 * step - 1] = combine(a[i + step - 1], a[i + 2 * step - 1], variant)
        step *= 2
    a[n - 1] = identity_segment(d, dv, q.dtype)
    step = n // 2
    while step >= 1:
        for i in range(0, n, 2 * step):
            left, right = i + step - 1, i + 2 * step - 1
            left_sum = a[left]
            a[left] = a[right]
            a[right] = combine(a[right], left_sum, variant)
        step //= 2
    out = np.zeros((n, dv), q.dtype)
    for t in range(n):
        out[t] = output(q[t], combine(a[t], tokens[t], variant), normalize)
    return out


def chunked(q, k, v, gamma, variant, width, normalize=False):
    """Two-level scheme: fold tokens inside each chunk, carry chunk summaries left to right."""
    n, d = q.shape
    dv = v.shape[1]
    carry = identity_segment(d, dv, q.dtype)
    out = np.zeros((n, dv), q.dtype)
    for start in range(0, n, width):
        local = identity_segment(d, dv, q.dtype)
        for t in range(start, min(start + width, n)):
            local = combine(local, token_segment(q[t], k[t], v[t], gamma), variant)
            out[t] = output(q[t], combine(carry, local, variant), normalize)
        carry = combine(carry, local, variant)
    return out


def rel_err(x, ref):
    """max_t ||x_t - ref_t|| / max_t ||ref_t||."""
    return float(np.max(np.linalg.norm(x - ref, axis=1)) / np.max(np.linalg.norm(ref, axis=1)))


def associativity_residual(seed, d, dv, gamma, variant, lengths=(3, 5, 4)):
    """Relative gap between (A+B)+C and A+(B+C) for three random multi-token segments."""
    rng = np.random.default_rng(seed)
    segs = []
    for length in lengths:
        q = rng.standard_normal((length, d)) / np.sqrt(d)
        k = rng.standard_normal((length, d)) / np.sqrt(d)
        v = rng.standard_normal((length, dv))
        seg = identity_segment(d, dv)
        for t in range(length):
            seg = combine(seg, token_segment(q[t], k[t], v[t], gamma), variant)
        segs.append(seg)
    a, b, c = segs
    left = combine(combine(a, b, variant), c, variant)
    right = combine(a, combine(b, c, variant), variant)
    return float(np.linalg.norm(left[3] - right[3]) / np.linalg.norm(left[3]))
