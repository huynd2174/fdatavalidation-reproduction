"""Gộp an toàn chịu được bên mất kết nối, phần nhiễu chịu được bên vắng mặt hoặc thông đồng, và kết luận khi thiếu bên.
1. Party, Server : giao thức hai lớp mặt nạ của Bonawitz et al. 2017 (mô hình trung thực nhưng tò mò). Khoá cặp: X25519; mặt nạ: ChaCha20; chia bí mật: Shamir.
2. share_noise   : mỗi bên góp NB(1/h) thay vì NB(1/P); chỉ cần h bên trung thực có mặt là đủ một nhiễu eps.
3. loss          : mức riêng tư thật khi chỉ còn r phần nhiễu (tính số), để kiểm chứng mệnh đề của mục 2.
4. bounds        : khoảng chắc chắn chứa giá trị trên hợp đầy đủ khi vài bên vắng có tổng cộng không quá m dòng; kết luận ba giá trị.
"""
import hashlib, json, math, secrets
from collections import Counter, defaultdict

import numpy as np
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305
from dsvplus import CMP

Q = 2 ** 521 - 1                                          # số nguyên tố Mersenne, lớn hơn mọi bí mật 256 bit


# ---------------------------------------------------------------- 1. gộp an toàn
def split(secret, t, xs):
    """Shamir: t phần bất kỳ dựng lại được bí mật, t - 1 phần không cho biết gì."""
    c = [int.from_bytes(secret, "big")] + [secrets.randbelow(Q) for _ in range(t - 1)]; out = {}
    for x in xs:
        y = 0
        for a in reversed(c): y = (y * x + a) % Q
        out[x] = y
    return out


def join(shares):
    s = 0
    for i, yi in shares.items():
        a = b = 1
        for j in shares:
            if j != i: a = a * j % Q; b = b * (j - i) % Q
        s = (s + yi * a * pow(b, -1, Q)) % Q
    return s.to_bytes(66, "big")[-32:]


def prg(seed, m): return np.frombuffer(Cipher(algorithms.ChaCha20(seed, bytes(16)), None).encryptor().update(bytes(8 * m)), dtype="<u8")
def agree(sk, pk, tag): return hashlib.sha256(tag + sk.exchange(X25519PublicKey.from_public_bytes(pk))).digest()


class Party:
    """i: số thứ tự từ 1; t: ngưỡng dựng lại; need: số bên tối thiểu phải có mặt thì mới chịu mở mặt nạ."""
    def __init__(self, i, t, need=None):
        self.i, self.t, self.need = i, t, max(t, need or t); self.sk, self.ck = X25519PrivateKey.generate(), X25519PrivateKey.generate()
        self.b = secrets.token_bytes(32); self.opened = False

    def keys(self): return self.sk.public_key().public_bytes_raw(), self.ck.public_key().public_bytes_raw()

    def share(self, pks):
        """Vòng 1: chia khoá cặp và hạt giống riêng cho mọi bên; máy chủ chỉ chuyển tiếp bản mã."""
        self.pks = pks; a, b = split(self.sk.private_bytes_raw(), self.t, pks), split(self.b, self.t, pks)
        return {j: ChaCha20Poly1305(agree(self.ck, pks[j][1], b"enc")).encrypt(b"%06d%06d" % (self.i, j), a[j].to_bytes(66, "big") + b[j].to_bytes(66, "big"), None) for j in pks if j != self.i} | {self.i: (a[self.i], b[self.i])}

    def receive(self, box):
        self.box = {}
        for j, c in box.items():
            if j != self.i: p = ChaCha20Poly1305(agree(self.ck, self.pks[j][1], b"enc")).decrypt(b"%06d%06d" % (j, self.i), c, None); c = (int.from_bytes(p[:66], "big"), int.from_bytes(p[66:], "big"))
            self.box[j] = c

    def masked(self, v):
        """Vòng 2: y = v + PRG(b_i) + tổng (dấu) PRG(s_ij) trên Z_2^64."""
        y = np.asarray(v, dtype=np.int64).astype(np.uint64) + prg(self.b, len(v))
        for j in self.box:
            if j != self.i: r = prg(agree(self.sk, self.pks[j][0], b"mask"), len(v)); y = y + r if self.i < j else y - r
        return y

    def unmask(self, alive):
        """Vòng 3: với bên còn: đưa mảnh của b; với bên mất: đưa mảnh của khoá cặp. Không bao giờ đưa cả hai, và chỉ mở một lần."""
        if self.opened or len(alive) < self.need: raise PermissionError(f"chỉ còn {len(alive)} bên, cần {self.need}")
        self.opened = True; return {j: (s[1] if j in alive else s[0]) for j, s in self.box.items()}


def unseal(ys, pks, answers, t):
    """Máy chủ: ys = {bên còn: véc-tơ đã che}; answers = {bên trả lời: mảnh}. Trả về đúng tổng của các bên còn."""
    if len(answers) < t: raise ValueError(f"{len(answers)} bên trả lời, cần {t}")
    some = dict(list(answers.items())[:t]); m = len(next(iter(ys.values()))); z = np.zeros(m, np.uint64)
    for y in ys.values(): z = z + y
    for j in some[next(iter(some))]:
        s = join({i: a[j] for i, a in some.items()})
        if j in ys: z = z - prg(s, m); continue
        sk = X25519PrivateKey.from_private_bytes(s)       # bên mất: gỡ phần mặt nạ cặp mà các bên còn đã cộng
        for i in ys: r = prg(agree(sk, pks[i][0], b"mask"), m); z = z - r if i < j else z + r
    return z.astype(np.int64)


def federate(vectors, t, lost_before=(), lost_after=(), need=None):
    """Chạy trọn giao thức. lost_before: mất trước khi gửi véc-tơ; lost_after: gửi rồi mới mất. vectors: {bên: véc-tơ}."""
    P = {i: Party(i, t, need) for i in vectors}; pks = {i: p.keys() for i, p in P.items()}; out = {i: p.share(pks) for i, p in P.items()}
    for i, p in P.items(): p.receive({j: out[j][i] for j in out})
    ys = {i: p.masked(vectors[i]) for i, p in P.items() if i not in lost_before}
    return unseal(ys, pks, {i: P[i].unmask(set(ys)) for i in ys if i not in lost_after}, t)


# ---------------------------------------------------------------- 2, 3. nhiễu
def share_noise(rng, eps, h, size):
    """Phần nhiễu của một bên khi cần h phần là đủ. h = số bên cho lại đúng bản cũ (noise_share)."""
    p = 1 - math.exp(-eps); return rng.negative_binomial(1 / h, p, size) - rng.negative_binomial(1 / h, p, size)


def loss(eps, r, K=None):
    """eps thật của nhiễu X - Y, X, Y ~ NB(r, 1 - e^-eps): max_k |ln P(k)/P(k+1)|, tính trực tiếp từ hàm khối."""
    from scipy.stats import nbinom
    K = K or int(60 / eps) + 50; f = nbinom.pmf(np.arange(2 * K), r, 1 - math.exp(-eps)); g = np.array([f[k:] @ f[:len(f) - k] for k in range(K // 2)])
    return float(np.abs(np.diff(np.log(g))).max())


def gap(eps, r, beta=.05):
    """Khoảng cách nhỏ nhất (số dòng, một phía) để nhiễu của r = m/h phần đẩy số đếm qua ngưỡng với xác suất <= beta. r = 1: đúng một nhiễu."""
    from scipy.stats import nbinom
    K = int(80 / eps) + 50; f = nbinom.pmf(np.arange(K), r, 1 - math.exp(-eps)); tail = np.array([f[k:] @ f[:K - k] for k in range(K)])[::-1].cumsum()[::-1]
    return int(np.argmax(tail <= beta))


# ---------------------------------------------------------------- 4. kết luận khi thiếu bên
def bounds(plan, st, m, cells=None):
    """{chính sách: (thấp nhất, cao nhất)} của giá trị trên hợp đầy đủ, biết các bên vắng có tổng cộng 0..m dòng. cells: {bộ cột: số ô trong miền công khai}."""
    n, out = st["n"], {}
    for s in plan.specs:
        if s["kind"] == "nonnull_pct": c = st["nn|" + s["attr"]]; out[s["id"]] = (100 * c / (n + m), 100 * (c + m) / (n + m))
        elif s["kind"] == "rows": c = st["all|" + json.dumps(s["cons"])]; out[s["id"]] = (c, c + m)
        else: raise NotImplementedError(s["kind"])
    hs = defaultdict(dict)
    for key, c in st.items():
        if key.startswith("h|") and c: k, x, y = json.loads(key[2:]); hs[tuple(k[0]), k[1]][tuple(x), y] = c
    for s in plan.hs:
        h, name = hs[plan._key(s)], s["metric"]; gx = defaultdict(Counter)
        for (x, y), c in h.items(): gx[x][y] += c
        if name == "KAnonymity":
            lo = min(sum(g.values()) for g in gx.values()); full = cells is not None and len(gx) == cells.get(tuple(s["x"]))
            out[s["id"]] = (lo if full or not m else min(lo, 1), lo + m)      # nhóm chưa thấy có thể xuất hiện với 1 người
        elif name == "DemographicParity":
            iv = [(a / (b + m), (a + m) / (b + m)) for g in gx.values() for a, b in [(sum(c for y, c in g.items() if y is not None and float(y) == 1), sum(g.values()))]]
            full = cells is not None and len(gx) == cells.get(tuple(s["x"])); out[s["id"]] = (max(0, max(i[0] for i in iv) - min(i[1] for i in iv)), max(i[1] for i in iv) - min(i[0] for i in iv) if full or not m else 1.0)
        elif name == "AttributeInferenceAdvantage":
            tot = Counter()
            for g in gx.values(): tot.update(g)
            a = sum(max(g.values()) for g in gx.values()) - max(tot.values()); out[s["id"]] = (max(0, 100 * (a - m) / (n + m)) if m else 100 * a / n, 100 * (a + m) / (n + m))
        else: raise NotImplementedError(name)
    return out


def whole(op, x, lo, hi):
    """Ràng buộc 'giá trị op x' đúng trên cả đoạn [lo, hi] (True), sai trên cả đoạn (False), hay chưa rõ (None). Riêng 'khác' phải xét cả bên trong đoạn."""
    if op in ("eq", "neq"): same = False if x < lo or x > hi else True if lo == hi else None; return same if op == "eq" or same is None else not same
    a, b = CMP[op](lo, x), CMP[op](hi, x); return a if a == b else None


def decide(plan, st, m, cells=None):
    """True / False chỉ khi đúng với MỌI dữ liệu có thể có ở bên vắng; None là chưa đủ căn cứ."""
    r = {}
    for s in plan.specs + plan.hs:
        lo, hi = bounds(plan, st, m, cells)[s["id"]]
        if s["kind"] == "rows": r[s["id"]] = False if lo > 0 else True if hi == 0 else None; continue
        t = [whole(o, x, lo, hi) for o, x in s["cons"]]; r[s["id"]] = False if False in t else None if None in t else True
    return r


def release(s):
    """Cách công bố theo khoảng cách lật (số bệnh nhân tối thiểu phải thêm hay bớt để kết luận đổi). Chính sách mà một người lật được thì mọi cơ chế DP
    đều sai với xác suất >= 1/(1+e^eps), nên gộp chính xác và chỉ công bố kết luận (kết luận đó KHÔNG được DP bảo vệ)."""
    return "chính xác" if s["kind"] in ("rows", "allnull", "is_string") or s.get("metric") in ("KAnonymity", "FDError", "Uniqueness") else "một nhiễu"
