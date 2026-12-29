"""So bậc đa thức mà mỗi cách giải chọn. Chỉ để lấy kết quả cho báo cáo, không thuộc repo của nhóm. Không in hàng số liệu nào của NIST."""
import collections, math, multiprocessing, os, platform, random, re, statistics, sys, time, warnings
from decimal import Decimal, localcontext
from fractions import Fraction as F
import numpy as np, sklearn
from sklearn.linear_model import LinearRegression
from hoi_quy_chinh_xac import danh_gia as dg, doi_nist as nist
from hoi_quy_chinh_xac.doi_chieu_chuan_hoa import _float_chuan_hoa
from hoi_quy_chinh_xac.doi_chieu_float import hoi_quy_float
from hoi_quy_chinh_xac.hoi_quy import hoi_quy
from hoi_quy_chinh_xac.nhap_du_lieu import doc
warnings.simplefilter("ignore")

def mang(rows): return np.array([[1.0, *map(float, h[:-1])] for h in rows]), np.array([float(h[-1]) for h in rows])
def lst(rows): A, y = mang(rows); return np.linalg.lstsq(A, y, rcond=None)[0].tolist()
def qr(rows): A, y = mang(rows); Q, R = np.linalg.qr(A); return np.linalg.solve(R, Q.T @ y).tolist()
def skl(rows): A, y = mang(rows); m = LinearRegression().fit(A[:, 1:], y); return [float(m.intercept_), *map(float, m.coef_)]
CACH = [("Phân số (nhóm)", hoi_quy), ("PT chuẩn, float", hoi_quy_float), ("Chuẩn hoá, float", _float_chuan_hoa), ("numpy lstsq", lst), ("numpy QR", qr), ("scikit-learn", skl)]
def cham(giai): 
    def f(rows, k):
        try: return dg.mse_kiem_cheo(rows, k, giai)
        except (ArithmeticError, ValueError, np.linalg.LinAlgError): return math.inf
    return f
def mse_fit(hoc, thu, b):        # numpy.polynomial.Polynomial.fit: đưa x về [-1, 1] trước khi giải
    c = np.polynomial.Polynomial.fit([float(x) for x, _ in hoc], [float(y) for _, y in hoc], b)
    return sum((F(float(c(float(x)))) - F(y)) ** 2 for x, y in thu) / len(thu)
def chay(d, bm):
    hoc, thu = dg.chia_tap(d, 5, 4); bm = min(bm, dg.bac_toi_da(hoc, 5)); ra = []
    for ten, g in CACH:
        t = time.perf_counter(); b, bang = dg.chon_bac(hoc, 5, bm, cham(g)); t = time.perf_counter() - t
        ra.append((ten, b, float(dg.mse(dg.them_bac(thu, b), g(dg.them_bac(hoc, b)))), t, [float(m) for m, _ in bang]))
    t = time.perf_counter(); bang = []
    for b in range(1, bm + 1):
        s = F(0)
        for p in range(5): h, q = dg.chia_tap(hoc, 5, p); s += len(q) * mse_fit(h, q, b)
        bang.append((s / len(hoc), b))
    b = min(bang)[1]; ra.append(("Polynomial.fit", b, float(mse_fit(hoc, thu, b)), time.perf_counter() - t, [float(m) for m, _ in bang])); return ra
def sinh(s):
    g = random.Random(s); return [[2000 + t, "%.2f" % (50 + 0.8 * t - 0.006 * (t - 12) ** 3 + g.uniform(-2, 2))] for t in range(26)]
def mot(s): return [r[1:3] for r in chay(sinh(s), 12)]

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print("MÁY", platform.platform(), "| Python", platform.python_version(), "|", os.cpu_count(), "nhân | numpy", np.__version__, "| scikit-learn", sklearn.__version__)
    for ten, _, ma in nist.BO_NIST:
        rows = doc(nist.DU_LIEU / f"{ten.lower()}.csv"); w = hoi_quy(rows); r = dg.r2(rows, w)
        muc = "\n".join(nist.trich_muc(nist.doc_goc(nist.DU_LIEU / "goc" / f"{ten}.dat", ma), "Certified Values")); chuan, = re.findall(r"^[ \t]*R-Squared[ \t]+(\S+)", muc, re.M)
        with localcontext() as c: c.prec = 15; tron = Decimal(r.numerator) / Decimal(r.denominator)
        print(f"R² {ten}: nhóm {tron} | NIST {chuan} | khớp 15 chữ số: {tron == Decimal(chuan)}")
        for t2, g in CACH[1:]:
            v = float(dg.r2(rows, g(rows))); print(f"    {t2}: R² {v:.15g}")
    assert dg.vi_du_cong() == sinh(2027)
    for ten, d in (("26 năm", dg.vi_du_cong()), ("Norris", dg.lay_x_y(doc(nist.DU_LIEU / "norris.csv"))), ("Filip", dg.lay_x_y(doc(nist.DU_LIEU / "filip.csv")))):
        print(f"\n== {ten}: {len(d)} điểm")
        for t2, b, m, t, bang in chay(d, 12): print(f"  {t2:<18} chọn bậc {b:>2} | MSE kiểm tra {m:.7g} | {t:.3f} s | MSE kiểm chéo bậc 1.. {[f'{x:.4g}' for x in bang]}")
    N = int(sys.argv[1]); t = time.time()
    with multiprocessing.Pool() as p: kq = p.map(mot, range(N), chunksize=10)
    print(f"\n== {N} bộ ngẫu nhiên, seed 0 tới {N - 1}, bậc đúng là 3 ({time.time() - t:.0f} s)")
    for i, ten in enumerate([t2 for t2, _ in CACH] + ["Polynomial.fit"]):
        b = [r[i][0] for r in kq]; m = [r[i][1] for r in kq]
        print(f"  {ten:<18} đúng bậc 3: {sum(x == 3 for x in b):>4} | cùng bậc với phân số: {sum(r[i][0] == r[0][0] for r in kq):>4} | MSE kiểm tra trung vị {statistics.median(m):.3f}, trung bình {statistics.mean(m):.3f}, lớn nhất {max(m):.4g} | không hơn phân số: {sum(r[i][1] <= r[0][1] for r in kq):>4} | bậc {sorted(collections.Counter(b).items())}")
