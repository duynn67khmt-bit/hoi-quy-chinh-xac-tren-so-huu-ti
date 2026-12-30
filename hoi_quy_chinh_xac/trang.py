"""Phần tính và nội dung các trang của giao diện. Không mở cửa sổ, nên Pytest kiểm được hết.

Một trang là list các dòng, một dòng là list các mảnh (chữ, kiểu).
giao_dien.py chỉ tô màu theo kiểu và chuyển phím bấm thành lệnh của Phien.
"""
import csv
import hashlib
import re
import subprocess
import sys
import threading
import time
import unicodedata
from collections import namedtuple
from decimal import Decimal
from fractions import Fraction
from functools import cached_property
from itertools import chain
from pathlib import Path

from hoi_quy_chinh_xac.chung_chi import du_hang_cot, kiem_chung
from hoi_quy_chinh_xac.doi_chieu_float import hoi_quy_float, vi_du_bac_ba
from hoi_quy_chinh_xac.giai_he import chia_hang, chon_chot, ghep, tru_hang
from hoi_quy_chinh_xac.hoi_quy import chuyen_vi, hoi_quy, ma_tran_X, tich_vo_huong, vector_y
from hoi_quy_chinh_xac.main import (
    THU_MUC, VI_DU_4_DIEM, _hien_thi, cac_tep_csv, so_gon, tong_binh_phuong_sai_so,
)
from hoi_quy_chinh_xac.nhap_du_lieu import doc, doc_so
from hoi_quy_chinh_xac.sinh_lean import DAT, chay_lean, sinh_lean
from hoi_quy_chinh_xac.sinh_smt2 import BON_DIEM, chay_z3, sinh_smt2

KIEU = ("thuong", "mo", "tieu_de", "truoc", "sau", "dung", "sai", "chot", "ke", "phim")
MAC = sys.platform == "darwin"   # trang các lệnh ghi đúng tên phím của máy đang dùng

LOI_DU_LIEU = (OSError, csv.Error, ValueError, ArithmeticError, AssertionError)
# Lỗi của Python viết bằng tiếng Anh, đổi sang câu người xem hiểu được. Lỗi con đứng trước lỗi cha.
CAU_LOI = (
    (FileNotFoundError, "không tìm thấy file"), (IsADirectoryError, "đây là thư mục, không phải file"),
    (PermissionError, "không có quyền đọc file này"), (csv.Error, "sai định dạng CSV"),
)


def bao_loi(thong_bao):
    raise ValueError(thong_bao)


def viet_loi(loi, tep=""):
    rieng = next(filter(lambda c: isinstance(loi, c[0]), CAU_LOI), (None, str(loi)))[1]
    return rieng.replace(f"{tep}, ", "")


# ---------- Phần tính ----------

Nghiem = namedtuple("Nghiem", "w sse du dung")   # du là Xᵀ(Xw − y), dung là kết quả kiem_chung
Buoc = namedtuple("Buoc", "loi M chot")          # chot là (hàng, cột), () khi chưa chọn


def phan_du(rows, w):
    """r = Xw − y, tính chính xác."""
    w = list(map(Fraction, w))
    return [tich_vo_huong(hang, w) - y for hang, y in zip(ma_tran_X(rows), vector_y(rows), strict=True)]


def danh_gia(rows, w):
    """Đánh giá đúng giá trị nhị phân của nghiệm, kể cả nghiệm float."""
    r = phan_du(rows, w)
    du = [tich_vo_huong(cot, r) for cot in chuyen_vi(ma_tran_X(rows))]
    return Nghiem(w, tong_binh_phuong_sai_so(rows, list(map(Fraction, w))), du, kiem_chung(rows, w))


def khu_tung_buoc(rows):
    """Chạy đúng các phép khử của giai(), giữ lại ma trận sau mỗi phép."""
    XT, y = chuyen_vi(ma_tran_X(rows)), vector_y(rows)
    M = ghep([[tich_vo_huong(u, v) for v in XT] for u in XT], [tich_vo_huong(u, y) for u in XT])
    n = len(M)
    buoc = [Buoc("Lập hệ (XᵀX)w = Xᵀy từ dữ liệu.", [*M], ())]
    for c in range(n):
        r = chon_chot(M, c)
        chot = M[r][c]
        M[c], M[r] = M[r], M[c]
        loi = f"Cột w{c} có số lớn nhất (trị tuyệt đối) ở hàng {r + 1}, nên đổi hàng {c + 1} với hàng {r + 1}."
        buoc += [Buoc(loi, [*M], (c, c))] * (r != c)
        M[c] = chia_hang(M[c], chot)
        buoc += [Buoc(f"Chia hàng {c + 1} cho {so_gon(chot)} để ô chốt bằng 1.", [*M], (c, c))] * (chot != 1)
        khac = [*range(c), *range(c + 1, n)]
        can_khu = any(M[i][c] for i in khac)
        for i in khac:
            M[i] = tru_hang(M[i], M[c], M[i][c])
        loi = f"Lấy các hàng khác trừ bội của hàng {c + 1}, cột w{c} chỉ còn ô chốt."
        buoc += [Buoc(loi, [*M], (c, c))] * can_khu
    return buoc


class Bo:
    """Một bộ dữ liệu. Kết quả chỉ tính khi cần tới, và chỉ tính một lần."""

    def __init__(self, ten, rows):
        self.ten, self.rows = ten, rows
        self.lan_chay = [None, None]   # lần chạy gần nhất của Z3 và của Lean

    @cached_property
    def sau(self):
        """Nghiệm của thư viện, tính bằng Fraction."""
        return danh_gia(self.rows, hoi_quy(self.rows))

    @cached_property
    def r(self):
        """Phần dư r = Xw − y. Giữ lại vì trang chứng minh vẽ lại mỗi giây trong lúc chờ Z3 và Lean."""
        return phan_du(self.rows, self.sau.w)

    @cached_property
    def loi_float(self):
        """Lý do float không giải được, rỗng khi giải được."""
        try:
            hoi_quy_float(self.rows)
            return ""
        except (ArithmeticError, ValueError) as loi:
            return str(loi).rstrip(".")

    @cached_property
    def truoc(self):
        """Nghiệm giải cùng hệ phương trình bằng float, None khi float không giải được."""
        return not self.loi_float and danh_gia(self.rows, hoi_quy_float(self.rows)) or None

    @cached_property
    def cac_buoc(self):
        return khu_tung_buoc(self.rows)

    @cached_property
    def smt2(self):
        return sinh_smt2(self.rows, self.sau.w)

    @cached_property
    def lean(self):
        return sinh_lean(self.rows, self.sau.w)

    def dang_chay(self):
        return any(lan and not lan.xong for lan in self.lan_chay)

    def chay(self, so):
        """Cho Z3 (so = 0) hoặc Lean (so = 1) kiểm bộ này. Lần trước chưa xong thì không chạy chồng."""
        cu = self.lan_chay[so]
        self.lan_chay[so] = cu and not cu.xong and cu or LanChay(MAY_KIEM[so], self)


def doc_bo(tep):
    """Đọc một CSV thành Bo. File không dùng được thì ném ValueError có lời giải thích."""
    rows = doc(tep) or bao_loi("không có hàng dữ liệu nào sau tiêu đề")
    du_hang_cot(rows) or bao_loi("các cột phụ thuộc nhau nên không có nghiệm duy nhất")
    return Bo(Path(tep).stem, rows)


def vi_du_co_san():
    bon_diem = [list(map(Fraction, dong.split(","))) for dong in VI_DU_4_DIEM.split()[1:]]
    return [
        Bo("Ví dụ 4 điểm", bon_diem),
        Bo("Bậc 3 theo năm", vi_du_bac_ba()),
        Bo("x lớn thêm 10⁹", [[10**9 + x, y] for x, y in bon_diem]),
    ]


# ---------- Cách viết số ----------

def vua(q, rong):
    """Viết đủ phân số khi vừa `rong` ký tự, không thì làm tròn và đánh dấu ≈."""
    q = Fraction(q)
    ngan = ("≈" + _hien_thi(q, k) for k in range(15, 0, -1))
    # Chật quá thì viết dạng 7e-6, vì 0.000007 còn dài hơn.
    ngan_nhat = "≈" + format(Decimal(q.numerator) / Decimal(q.denominator), ".0e")
    return next(filter(lambda chu: len(chu) <= rong, chain([so_gon(q)], ngan)), ngan_nhat)


def bang(q, rong=24):
    """'= 7/10' khi viết được đủ, '≈ 0.123' khi phải làm tròn."""
    so = vua(q, rong)
    return ["= ", "≈ "][so.startswith("≈")] + so.removeprefix("≈")


def phan_tram(ti_le):
    """Ba chữ số có nghĩa. Từ 100% tới dưới một tỉ thì viết số nguyên thay vì dạng 1.01e+2."""
    q = 100 * Fraction(ti_le)
    return [_hien_thi(q, 3), str(round(q))][100 <= q < 10**9] + " %"


def vua_dong(muc, rong, noi=", "):
    """Nối các mục, hết chỗ thì bỏ hẳn các mục cuối và ghi …, không cắt giữa chừng một mục nào."""
    viet = lambda k: noi.join(muc[:k] + ["…"] * (k < len(muc)))
    return viet(max(filter(lambda k: len(viet(k)) <= rong, range(len(muc) + 1)), default=0))


def vec(ds, rong):
    """(a, b, c, …) vừa trong `rong` ký tự."""
    # Mỗi số chiếm ít nhất 3 ký tự kể cả dấu phẩy, nên các số sau đó chắc chắn không hiện, khỏi viết ra.
    return "(" + vua_dong([vua(x, 14) for x in ds[:rong // 3 + 1]], rong - 2) + ")"


def so_chu_so_dung(x, q):
    """Số chữ số có nghĩa của float x còn đúng khi so với số chính xác q."""
    x, q = Fraction(x), Fraction(q)
    tron = lambda v, k: Decimal(format(Decimal(v.numerator) / Decimal(v.denominator), f".{k}g"))
    return max(filter(lambda k: tron(x, k) == tron(q, k), range(1, 18)), default=0)


def tach_chu_so(x, q):
    """Cắt cách viết của float x thành (phần đúng, phần sai) so với số chính xác q."""
    dinh_tri, mu = re.fullmatch(r"([^e]*)(.*)", repr(x)).groups()
    dau = re.match(rf"-?[0.]*(?:\d\.?){{0,{so_chu_so_dung(x, q)}}}", dinh_tri).end()
    phan_dung, phan_sai = dinh_tri[:dau], dinh_tri[dau:]
    # "0." đứng một mình ở phần sai trông như số thập phân cụt, nên trả dấu chấm về phần đúng khi cả hai cùng đúng.
    return [(phan_dung + mu, ""), (phan_dung.rstrip("."), "." * phan_dung.endswith(".") + phan_sai + mu)][bool(phan_sai)]


# ---------- Z3 và Lean kiểm lại bộ đang xem ----------

MayKiem = namedtuple("MayKiem", "lenh ten tieu_de cau_hoi cach_doc dat giay viet chay")
# chay_z3 và chay_lean được gọi qua lambda để test thay được bằng bản giả.
MAY_KIEM = (
    MayKiem(
        "z3", "Z3", "Z3 kiểm lại", "Có nghiệm v khác w nào mà SSE(v) ≤ SSE(w) không?",
        "unsat là không có nghiệm nào như vậy, nên w tốt nhất và duy nhất.",
        "unsat", 30, lambda bo: bo.smt2, lambda *viec: chay_z3(*viec),
    ),
    MayKiem(
        "lean", "Lean", "Lean 4 kiểm lại", "Với mọi nghiệm v, SSE(v) ≥ SSE(w), dấu bằng chỉ khi v = w.",
        "Biên dịch được mà không dùng sorryAx là chứng minh đã đủ.",
        DAT, 300, lambda bo: bo.lean, lambda *viec: chay_lean(*viec),
    ),
)
# Vì sao chưa kiểm được. Lỗi con đứng trước lỗi cha.
VI_SAO = (
    (FileNotFoundError, "máy này chưa cài {0.ten}"), (OSError, "máy này không cho chạy {0.ten}"),
    (subprocess.TimeoutExpired, "{0.ten} chạy quá {0.giay} giây"),
    (UnicodeError, "{0.ten} báo lỗi"), (ValueError, "bộ này có số quá dài nên không viết ra được"),
    (Exception, "{0.ten} báo lỗi"),
)


def _tra_loi(may, tra_loi, ban, luc):
    """Chỉ câu may.dat mới là chứng minh thành công. Câu khác, như sat, hiện màu đỏ."""
    return f"{tra_loi}, bản {ban.removeprefix('Z3 version ')}, {luc}", ["sai", "dung"][tra_loi == may.dat]


class LanChay:
    """Một lần chạy Z3 hoặc Lean ở luồng riêng, để cửa sổ vẫn bấm được trong lúc chờ."""

    def __init__(self, may, bo):
        self.may, self.bo, self.bat_dau = may, bo, time.monotonic()
        self.ket_qua, self.ly_do, self.xong = (), "", False
        threading.Thread(target=self._chay, daemon=True).start()

    def _chay(self):
        may = self.may
        try:
            tra_loi, ban, *_ = may.chay(may.viet(self.bo), may.giay)
            self.ket_qua = _tra_loi(may, tra_loi, ban, f"vừa chạy hết {time.monotonic() - self.bat_dau:.1f} giây")
        except Exception as loi:   # lỗi nào cũng phải có câu trả lời, không thì trang ghi đang chạy mãi
            self.ly_do = next(filter(lambda v: isinstance(loi, v[0]), VI_SAO))[1].format(may)
        self.xong = True   # đặt sau cùng, vì cửa sổ thấy xong là đọc kết quả ngay

    def hien_tai(self):
        """Số giây đã chạy, hoặc kết quả khi đã xong. Rỗng là chạy không được, lúc đó `ly_do` nói vì sao."""
        dang_chay = f"đang chạy, {int(time.monotonic() - self.bat_dau)} giây", "thuong"
        return [dang_chay, self.ket_qua][self.xong]


def ma_sha256(van_ban):
    """Cùng cách tính với ket_qua.txt, để so được mã trên màn hình với mã đã lưu."""
    return hashlib.sha256(van_ban.encode("utf-8")).hexdigest()


def ket_qua_da_luu(bo, so):
    """Kết quả nhóm lưu sẵn cho ví dụ 4 điểm, None khi là bộ khác hoặc mã SHA-256 không còn khớp."""
    may = MAY_KIEM[so]
    try:
        dong = (Path(THU_MUC) / may.lenh / "ket_qua.txt").read_text(encoding="utf-8").splitlines()
        _, ma, ban, ngay, tra_loi = [d.partition(": ")[2] for d in dong]
    except (OSError, ValueError):
        return None
    khop = bo.rows == BON_DIEM and ma_sha256(may.viet(bo)) == ma
    return khop and _tra_loi(may, tra_loi, ban, f"chạy ngày {ngay}") or None


def trang_thai(bo, so):
    """(câu, kiểu): đang chạy, vừa chạy xong, kết quả đã lưu, hoặc vì sao chưa kiểm."""
    lan = bo.lan_chay[so]
    # Nối bằng `or` nên lý do chỉ được đọc sau khi biết chắc là đã chạy xong.
    return lan and lan.hien_tai() or ket_qua_da_luu(bo, so) or (
        "chưa kiểm, " + (lan and lan.ly_do or f"gõ {MAY_KIEM[so].lenh} để chạy"), "mo")


def _vi_sao_dung_ban_luu(lan, cau):
    """Máy này không chạy được mà vẫn hiện kết quả đã lưu thì phải nói rõ, để không ai tưởng là vừa chạy."""
    ly_do = lan and lan.ly_do or ""
    return [[(f" Đây là kết quả đã lưu, vì {ly_do}.", "thuong")]] * (bool(ly_do) and ", chạy ngày " in cau)


# ---------- Các trang ----------

def cong_thuc(k):
    """y = w0 + w1·x1 + … cho mô hình có k biến."""
    so_hang = ["w0", *(f"w{i}·x{i}" for i in range(1, k + 1))]
    return "y = " + " + ".join([so_hang, [*so_hang[:2], "…", so_hang[-1]]][k > 3])


def chu(trang):
    """Bỏ kiểu, nối trang thành chữ thường."""
    return "\n".join("".join(manh for manh, _ in dong).rstrip() for dong in trang) + "\n"


def dem(manh, rong):
    """Thêm khoảng trắng cho một cột đủ `rong` ký tự."""
    return [*manh, (" " * max(0, rong - sum(len(c) for c, _ in manh)), "thuong")]


def dong_bang(nhan, cac_o, rong_o):
    cot = [manh for o, r in zip(cac_o, rong_o, strict=True) for manh in dem(o, r)]
    return [*dem([(" " + nhan, "thuong")], 14), *cot]


def trang_truoc_sau(bo, rong):
    """Nghiệm float đặt cạnh nghiệm của thư viện, phần sai của float được tô riêng."""
    rong_o = (25, 27, 12)
    sau, truoc = bo.sau, bo.truoc
    n = len(sau.w)
    diem = vua_dong(["(" + ", ".join(vua(x, 12) for x in hang) + ")" for hang in bo.rows], rong - 26 - len(cong_thuc(n - 1)))
    diem = [diem, f"{len(bo.rows)} điểm dữ liệu"][diem == "…"]
    o_sau = [[(so_gon(q), "sau")] for q in (*sau.w, sau.sse)]
    o_truoc = [[("không giải được", "sai")]] * (n + 1)
    lech = [[]] * (n + 1)
    ket = [[(" Float: " + bo.loi_float + ".", "sai")]]
    try:
        o_truoc = [[(a, "truoc"), (b, "sai")] for a, b in map(tach_chu_so, truoc.w, sau.w)]
        o_truoc += [[(so_gon(truoc.sse), "truoc")]]
        lech_so = lambda x, q: [(q and phan_tram(abs(Fraction(x) - q) / abs(q)) or "", "mo")]
        lech = list(map(lech_so, (*truoc.w, truoc.sse), (*sau.w, sau.sse)))
        dung = min(map(so_chu_so_dung, truoc.w, sau.w))
        cau = [f"Hệ số tệ nhất chỉ đúng {dung} chữ số.", "Có hệ số không đúng chữ số nào."][dung == 0]
        ket = [
            [[(" Chữ màu này", "sai"), (" là chữ số sai của float. ", "mo"), (cau, "thuong")]],
            [[(" Với bộ này float cũng ra đúng tuyệt đối, không lệch chút nào.", "thuong")]],
        ][truoc.dung]
    except AttributeError:   # truoc là None: float không giải được, giữ các ô mặc định ở trên
        pass
    kiem = [("không có gì để kiểm", "mo")]
    du, ket_luan = [kiem, kiem], [[("SAI", "sai")], [("ĐÚNG", "dung")]]
    lon_nhat = lambda ng: max(map(abs, ng.du))
    viet_du = lambda ng: [[("khác 0, tới " + vua(lon_nhat(ng), 10), "sai")], [("bằng 0 ở mọi dòng", "dung")]][ng.dung]
    o_du = [truoc and viet_du(truoc) or du[0], viet_du(sau)]
    o_kiem = [truoc and ket_luan[truoc.dung] or du[0], ket_luan[sau.dung]]
    bang = [
        dong_bang(nhan, (t, s, l), rong_o)
        for nhan, t, s, l in zip([f"w{i}" for i in range(n)] + ["SSE"], o_truoc, o_sau, lech, strict=True)
    ]
    return [
        [(" Trước và sau", "tieu_de")],
        [(" Tìm ", "mo"), (cong_thuc(n - 1), "thuong"), (" khớp nhất với ", "mo"), (diem, "thuong")],
        [(" Hai bên cùng giải (XᵀX)w = Xᵀy, chỉ khác kiểu số.", "mo")],
        [],
        dong_bang("", ([("Trước: float", "truoc")], [("Sau: thư viện của nhóm", "sau")], [("float lệch", "mo")]), rong_o),
        [(" " + "─" * min(rong - 2, 76), "ke")],
        *bang,
        [(" " + "─" * min(rong - 2, 76), "ke")],
        dong_bang("Xᵀ(Xw − y)", (o_du[0], o_du[1], []), rong_o),
        dong_bang("Kiểm chứng", (o_kiem[0], o_kiem[1], []), rong_o),
        [],
        *ket,
    ]


def chon_vung(tong, giua, toi_da):
    """Các hàng hoặc cột được vẽ. Quá nhiều thì chỉ giữ hai đầu và quanh ô chốt."""
    gan = (0, giua - 1, giua, giua + 1, tong - 2, tong - 1)
    return [list(range(tong)), list(filter(lambda i: i in gan, range(tong)))][tong > toi_da]


def ve_ma_tran(M, chot, rong):
    """Vẽ [A | b] bằng phân số, cột nào bị bỏ bớt thì thay bằng …"""
    n = len(M)
    hang_chot, cot_chot = (*chot, 0, 0)[:2]
    cot = chon_vung(n + 1, cot_chot, max(6, (rong - 12) // 14))
    hang = chon_vung(n, hang_chot, 14)
    rong_so = min(24, max(8, (rong - 12) // len(cot) - 4))   # 8 ký tự mỗi số là 6 cột vừa cửa sổ hẹp nhất
    ten = [*(f"w{j}" for j in range(n)), "vế phải"]
    o = [[vua(M[i][j], rong_so) for j in cot] for i in hang]
    be = [max(map(len, [ten[j], *(d[k] for d in o)])) for k, j in enumerate(cot)]
    ho = [[" … ", "   "][j == t + 1 or t < 0] for t, j in zip([-1, *cot], cot)]
    ngan = ["│" * (j == n) for j in cot]
    kieu = lambda i, j: ["thuong", "chot"][(i, j) == tuple(chot)]
    ve_dong = lambda i, d: [
        ("   │", "ke"),
        *(m for k, j in enumerate(cot) for m in ((ho[k], "ke"), (ngan[k] + "  " * (j == n), "ke"), (d[k].rjust(be[k]), kieu(i, j)))),
        ("  │", "ke"),
    ]
    than = [ve_dong(i, d) for i, d in zip(hang, o)]
    trong = sum(len(c) for c, _ in than[0]) - 5
    dau = [("    ", "ke"), *(m for k, j in enumerate(cot) for m in ((" " * len(ho[k] + ngan[k] + "  " * (j == n)), "ke"), (ten[j].rjust(be[k]), "mo")))]
    chen = [[("   │", "ke"), ("   …", "ke")]] * (len(hang) < n)
    return [dau, [("   ┌" + " " * trong + "┐", "ke")], *than, *chen, [("   └" + " " * trong + "┘", "ke")]]


def trang_tung_buoc(bo, k, rong):
    """Một bước khử Gauss-Jordan trên ma trận [XᵀX | Xᵀy]."""
    buoc = bo.cac_buoc[k]
    cuoi = k == len(bo.cac_buoc) - 1
    nghiem = vua_dong([f"w{i} {bang(q)}" for i, q in enumerate(bo.sau.w)], rong - 2, "   ")
    ket = [
        [],
        [(" Bên trái còn ma trận đơn vị, nên cột cuối là nghiệm.", "thuong")],
        [(" " + nghiem, "sau")],
    ]
    return [
        [(" Từng bước", "tieu_de")],
        [(" Khử Gauss-Jordan bằng phân số, không làm tròn ở bước nào.", "mo")],
        [],
        [(f" {buoc.loi}", "thuong")],
        [],
        *ve_ma_tran(buoc.M, buoc.chot, rong),
        *ket * cuoi,
    ]


def _nguyen_van(may, bo):
    """Chữ đưa cho máy kiểm. Rỗng khi bộ có số dài hơn mức Python chịu viết ra."""
    try:
        return may.viet(bo)
    except ValueError:
        return ""


def trang_may_kiem(bo, so, rong):
    """Kết quả máy kiểm cho bộ đang xem, rồi tới nguyên văn đã đưa cho nó."""
    may, ket_qua = MAY_KIEM[so], trang_thai(bo, so)
    van_ban = _nguyen_van(may, bo)
    dong = van_ban.splitlines()   # dòng dài thì cửa sổ tự xuống dòng, cắt đi là không còn nguyên văn
    return [
        [(" " + may.tieu_de, "tieu_de")],
        [(" " + may.cau_hoi, "thuong")],
        [],
        [(" Kết quả  ", "mo"), ket_qua],
        *_vi_sao_dung_ban_luu(bo.lan_chay[so], ket_qua[0]),
        [(" " + may.cach_doc, "mo")],
        [],
        [(f" Nguyên văn đưa cho {may.ten}, {len(dong)} dòng", "mo")],
        *[[(" SHA-256 " + ma_sha256(van_ban), "mo")]] * bool(dong),
        [(" " + "─" * min(rong - 2, 76), "ke")],
        *([(" " + d, "thuong")] for d in dong),
    ]


def trang_chung_minh(bo, rong):
    """Vì sao w là nghiệm tốt nhất và duy nhất, với đúng các số của bộ đang xem."""
    xt_r = lambda nghiem: "Xᵀr = " + vec(nghiem.du, rong - 44)
    cot = 18 + max(len(xt_r(nghiem)) for nghiem in filter(None, (bo.sau, bo.truoc)))   # hai kết luận thẳng cột
    # Dữ liệu dễ thì float có khi ra đúng tuyệt đối, lúc đó không được nói là sai.
    ket_float = lambda ng: [("sai", "khác 0, dừng ở đây"), ("dung", "bằng 0, bộ này float cũng đúng")][ng.dung]
    dong_float = bo.truoc and [
        *dem([("    Của float ", "mo"), (xt_r(bo.truoc), ["sai", "truoc"][bo.truoc.dung])], cot), ket_float(bo.truoc)[::-1],
    ] or [("    Của float ", "mo"), ("không giải được nên không có nghiệm để kiểm", "sai")]
    return [
        [(" Chứng minh", "tieu_de")],
        [(" w là nghiệm tốt nhất, và không nghiệm nào khác tốt bằng.", "mo")],
        [],
        [(" 1  Phần dư r = Xw − y", "thuong")],
        [("    r = " + vec(bo.r, rong - 10), "sau")],
        [(" 2  Nhân với Xᵀ", "thuong")],
        [*dem([("    Của nhóm  ", "mo"), (xt_r(bo.sau), "sau")], cot), ("bằng 0, đi tiếp", "dung")],
        dong_float,
        [(" 3  Lấy nghiệm v bất kỳ, đặt d = v − w. Khi đó Xv − y = Xd + r, nên", "thuong")],
        [("    SSE(v) = |Xd|² + 2·dᵀ(Xᵀr) + |r|²", "thuong"), ("      |u|² là tổng bình phương của u", "mo")],
        [("           = |Xd|² + SSE(w)  ≥  SSE(w) ", "thuong"), (bang(bo.sau.sse), "sau")],
        [(" 4  Dấu bằng chỉ xảy ra khi Xd = 0. X đủ hạng cột nên d = 0, tức là v = w.", "thuong")],
        [("    Vậy w là nghiệm tốt nhất và duy nhất.", "dung")],
        [],
        [(" Hai chương trình khác kiểm lại đúng bộ này", "thuong")],
        *([("    " + may.lenh.ljust(6), "phim"), trang_thai(bo, so)] for so, may in enumerate(MAY_KIEM)),
        [],
        [(" Gõ ", "mo"), ("thu " + " ".join(["1"] * len(bo.sau.w)), "phim"), (" để thử một nghiệm khác xem có hơn được w không.", "mo")],
    ]


def trang_thu(bo, v, rong):
    """So một nghiệm v do người xem đưa ra với w."""
    w = bo.sau.w
    d = [a - b for a, b in zip(v, w, strict=True)]
    sse_v = tong_binh_phuong_sai_so(bo.rows, v)
    xd = sum(tich_vo_huong(hang, d) ** 2 for hang in ma_tran_X(bo.rows))
    ket = [
        [(" Nghiệm của bạn chính là w.", "dung")],
        [(" SSE của bạn lớn hơn SSE của w đúng một lượng |Xd|² " + bang(xd) + ".", "thuong")],
    ][any(d)]
    return [
        [(" Thử nghiệm của bạn", "tieu_de")],
        [(" Chọn số nào cũng được, SSE không thể nhỏ hơn SSE của w.", "mo")],
        [],
        [("    v       = " + vec(v, rong - 16), "truoc")],
        [("    w       = " + vec(w, rong - 16), "sau")],
        [("    d = v−w = " + vec(d, rong - 16), "thuong")],
        [],
        [("    SSE(v)  ", "mo"), (bang(sse_v), "truoc")],
        [("    SSE(w)  ", "mo"), (bang(bo.sau.sse), "sau")],
        [("    |Xd|²   ", "mo"), (bang(xd), "thuong")],
        [],
        [("    SSE(v) = SSE(w) + |Xd|²   ", "thuong"), [("SAI", "sai"), ("ĐÚNG", "dung")][sse_v == bo.sau.sse + xd]],
        ket,
    ]


def trang_giup(rong):
    muc = (
        ("Enter", "bước kế, hết bước thì sang trang kế"),
        ("lui", "quay lại một bước (hoặc mũi tên trái)"),
        ("1  2  3", "trước và sau, từng bước, chứng minh"),
        ("bo", "đổi bộ dữ liệu (hoặc phím Tab), bo 2 là bộ thứ hai"),
        ("mo", "chọn một file CSV, cột cuối là y"),
        ("thu 1 1", "thử một nghiệm khác, mỗi hệ số một số"),
        ("z3  lean", "cho Z3 hoặc Lean kiểm lại bộ đang xem"),
        (["Ctrl + và −", "Cmd + và −"][MAC], "phóng to, thu nhỏ chữ"),
        (["F11", "Ctrl Cmd F"][MAC], "toàn màn hình"),
        ("thoat", "đóng cửa sổ"),
    )
    return [
        [(" Các lệnh", "tieu_de")],
        [(" Gõ có dấu hay không dấu đều được.", "mo")],
        [],
        *([*dem([("    " + ten, "phim")], 20), (nghia[:rong - 20], "thuong")] for ten, nghia in muc),
    ]


# ---------- Lệnh ----------

def khong_dau(dong):
    """'Thử' thành 'thu', để bộ gõ tiếng Việt đang bật vẫn gõ lệnh được."""
    tach = unicodedata.normalize("NFD", dong.lower().replace("đ", "d"))
    return "".join(filter(lambda k: not unicodedata.combining(k), tach))


class Phien:
    """Trạng thái đang xem. Cửa sổ gọi các hàm này rồi vẽ lại, không tự giữ gì về nội dung."""

    def __init__(self, cac_bo=None):
        self.thong_bao = []
        self.vi_tri, self.trang, self.buoc, self.v, self.trang_cu = 0, 1, 0, [], 1
        self.xong = self.can_mo_tep = False
        self.cac_bo = list(cac_bo or vi_du_co_san())
        loi = []
        for tep in not cac_bo and cac_tep_csv(THU_MUC) or []:
            self._them(tep) or loi.extend(self.thong_bao)
        self.thong_bao = loi

    @property
    def bo(self):
        return self.cac_bo[self.vi_tri]

    def ve(self, rong):
        """Nội dung trang hiện tại, vừa với `rong` cột."""
        return [
            lambda: trang_truoc_sau(self.bo, rong),
            lambda: trang_tung_buoc(self.bo, self.buoc, rong),
            lambda: trang_chung_minh(self.bo, rong),
            lambda: trang_thu(self.bo, self.v, rong),
            lambda: trang_giup(rong),
            lambda: trang_may_kiem(self.bo, 0, rong),
            lambda: trang_may_kiem(self.bo, 1, rong),
        ][self.trang - 1]()

    def dau_trang(self, rong):
        bo = self.bo
        trai = [(f" {bo.ten}", "tieu_de"), (f"   {len(bo.rows)} điểm, {len(bo.sau.w)} hệ số", "mo")]
        buoc = f", bước {self.buoc + 1}/{len(bo.cac_buoc)}" * (self.trang == 2)
        phai = ["trang 1/3", "trang 2/3" + buoc, "trang 3/3", "thử nghiệm", "các lệnh", "Z3", "Lean 4"][self.trang - 1]
        return [*dem(trai, rong - len(phai) - 1), (phai, "mo")]

    def goi_y(self):
        con = len(self.bo.cac_buoc) - 1 - self.buoc
        enter = ["từng bước", ["sang chứng minh", "bước kế"][con > 0], "", "về chứng minh", "đóng", "về chứng minh", "về chứng minh"][self.trang - 1]
        viec = [("Enter", enter)] * bool(enter) + [("1 2 3", "đổi trang"), ("Tab", "đổi bộ"), ("giup", "các lệnh")]
        return [m for phim, nghia in viec for m in ((" " + phim, "phim"), (f" {nghia}  ", "mo"))]

    # Mỗi trang có một việc riêng khi bấm Enter hoặc lùi.

    def _den(self, trang, buoc=0):
        self.trang, self.buoc = trang, buoc

    def _bao(self, chu, kieu="sai"):
        self.thong_bao = [(" " + chu, kieu)]

    def tiep(self):
        self.thong_bao = []
        cuoi = self.buoc >= len(self.bo.cac_buoc) - 1
        [
            lambda: self._den(2),
            lambda: self._den([2, 3][cuoi], [self.buoc + 1, 0][cuoi]),
            lambda: self._bao("Hết ba trang. Bấm Tab để xem bộ khác, 1 để về đầu.", "mo"),
            lambda: self._den(3),
            lambda: self._den(self.trang_cu, self.buoc),
            lambda: self._den(3),
            lambda: self._den(3),
        ][self.trang - 1]()

    def lui(self):
        self.thong_bao = []
        dau = self.buoc == 0
        [
            lambda: None,
            lambda: self._den([2, 1][dau], [self.buoc - 1, 0][dau]),
            lambda: self._den(2, len(self.bo.cac_buoc) - 1),
            lambda: self._den(3),
            lambda: self._den(self.trang_cu, self.buoc),
            lambda: self._den(3),
            lambda: self._den(3),
        ][self.trang - 1]()

    def doi_trang(self, so):
        self.thong_bao = []
        self._den(so)

    def doi_bo(self, buoc=1):
        self._chon_bo((self.vi_tri + buoc) % len(self.cac_bo))

    def _chon_bo(self, vi_tri):
        self.thong_bao, self.vi_tri = [], vi_tri
        # Số hệ số có thể khác, nên nghiệm v đang thử không còn dùng được, kể cả khi trang các lệnh đang che trang thử.
        self.trang_cu = [self.trang_cu, 3][self.trang_cu == 4]
        self._den([self.trang, 3][self.trang == 4])

    def _them(self, tep):
        """Đọc thêm một CSV. Trả True khi dùng được."""
        try:
            self.cac_bo.append(doc_bo(tep))
            return True
        except LOI_DU_LIEU as loi:
            self._bao(f"Không mở được {Path(tep).name}: {viet_loi(loi, tep)}.")
            return False

    def mo(self, duong_dan):
        self.thong_bao, self.can_mo_tep = [], False
        self._them(duong_dan) and (self._chon_bo(len(self.cac_bo) - 1), self._den(1))

    # Lệnh gõ ở dòng nhắc.

    def lenh(self, dong):
        self.thong_bao = []
        ten, _, con_lai = dong.strip().partition(" ")
        cac_lenh = (
            ("", lambda: self.tiep()), ("tiep", lambda: self.tiep()), ("lui", lambda: self.lui()),
            ("1", lambda: self.doi_trang(1)), ("2", lambda: self.doi_trang(2)), ("3", lambda: self.doi_trang(3)),
            ("bo", lambda: self._lenh_bo(con_lai.strip())), ("mo", lambda: self._lenh_mo(con_lai.strip().strip('"'))),
            ("z3", lambda: self._lenh_may(0)), ("lean", lambda: self._lenh_may(1)),
            ("thu", lambda: self._lenh_thu(con_lai.split())), ("giup", self._lenh_giup), ("?", self._lenh_giup),
            ("thoat", self._lenh_thoat),
        )
        khong_co = ("", lambda: self._bao(f"Không có lệnh {ten}. Gõ giup để xem các lệnh."))
        next(filter(lambda l: l[0] == khong_dau(ten), cac_lenh), khong_co)[1]()

    def _lenh_may(self, so):
        self._den(6 + so)
        self.bo.chay(so)

    def dang_chay(self):
        """Z3 hoặc Lean còn đang chạy cho bộ đang xem."""
        return self.bo.dang_chay()

    def cau_tu_doi(self):
        """Các câu trên trang này tự đổi mà không cần ai bấm phím: trạng thái của Z3 và Lean."""
        return [trang_thai(self.bo, so) for so in [(), (), (0, 1), (), (), (0,), (1,)][self.trang - 1]]

    def _lenh_mo(self, duong_dan):
        self.can_mo_tep = not duong_dan
        duong_dan and self.mo(duong_dan)

    def _lenh_bo(self, chon):
        so_ten = [(str(i + 1), khong_dau(bo.ten)) for i, bo in enumerate(self.cac_bo)]
        hop = list(filter(lambda i: chon == so_ten[i][0] or khong_dau(chon) in so_ten[i][1] and not chon.isdigit(), range(len(so_ten))))
        ke = (self.vi_tri + 1) % len(self.cac_bo)
        ten = ", ".join(f"{i + 1} {bo.ten}" for i, bo in enumerate(self.cac_bo))
        khong_co = lambda: self._bao(f"Không có bộ {chon}. Hiện có: {ten}.")
        [lambda: self._chon_bo(ke), lambda: self._chon_bo(hop[0]), khong_co][bool(chon) + (bool(chon) and not hop)]()

    def _lenh_thu(self, cac_so):
        can = len(self.bo.sau.w)
        try:
            v = [doc_so(so.replace(",", ".")) for so in cac_so]
            len(v) == can or bao_loi(f"Cần {can} số cho w0 tới w{can - 1}. Ví dụ: thu " + " ".join(["1"] * can))
            self.v = v
            self._den(4, self.buoc)
        except ValueError as loi:
            cau = str(loi)
            self._bao(cau[:1].upper() + cau[1:])

    def _lenh_giup(self):
        self.trang_cu = [self.trang, self.trang_cu][self.trang == 5]
        self.trang = 5

    def _lenh_thoat(self):
        self.xong = True
