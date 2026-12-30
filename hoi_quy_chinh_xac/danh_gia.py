"""Đánh giá mô hình và chọn bậc đa thức. Mọi điểm số đều tính bằng phân số.

    python3 -m hoi_quy_chinh_xac.danh_gia [a.csv b.csv ...]

Dữ liệu được chia theo số thứ tự của điểm, không bốc ngẫu nhiên, nên lần nào chạy cũng ra cùng kết quả.
"""
import math
import sys
from fractions import Fraction
from itertools import groupby
from pathlib import Path

from hoi_quy_chinh_xac.doi_chieu_float import _in_so, bao_loi, chay, hoi_quy_float
from hoi_quy_chinh_xac.giai_he import phan_so
from hoi_quy_chinh_xac.hoi_quy import hoi_quy, vector_y
from hoi_quy_chinh_xac.main import _hien_thi, ghi_vi_du, tong_binh_phuong_sai_so

SO_PHAN = 5    # chia dữ liệu làm 5 phần, cả khi để dành tập kiểm tra lẫn khi kiểm chéo
BAC_MAX = 12   # bậc cao nhất đem thử


def vi_du_cong():
    """26 năm từ 2000, y sinh từ đa thức bậc 3 có nhiễu, nên bậc đúng là 3."""
    # Nguồn: g = random.Random(2027), t = nam − 2000, lần lượt lấy
    # "%.2f" % (50 + 0.8*t - 0.006*(t - 12)**3 + g.uniform(-2, 2)).
    y = """
        58.80 58.64 55.65 56.06 55.90 57.68 54.83 55.07 57.17
        56.47 58.80 57.11 60.24 59.60 60.17 62.84 64.16 64.28
        62.81 62.06 63.86 61.78 60.98 59.29 58.65 55.47
    """.split()
    return [[nam, gia_tri] for nam, gia_tri in zip(range(2000, 2026), y, strict=True)]


# ---------- Chấm điểm một nghiệm ----------

def mse(rows, w):
    """MSE = SSE / số điểm. Nghiệm float cũng được chấm bằng phân số nên không mất chữ số nào."""
    return tong_binh_phuong_sai_so(rows, list(map(phan_so, w))) / len(rows)


def r2(rows, w):
    """R² = 1 − SSE / SST, với SST = Σ(y − trung bình)². Bằng 1 khi mô hình đi qua mọi điểm."""
    y = vector_y(rows)
    trung_binh = sum(y) / len(y)
    sst = sum((v - trung_binh) ** 2 for v in y)
    sst == 0 and bao_loi("không xác định vì mọi y bằng nhau")
    return 1 - len(y) * mse(rows, w) / sst


# ---------- Chia dữ liệu và kiểm chéo ----------

def chia_tap(rows, k, phan):
    """Chia k phần theo số thứ tự i (đếm từ 0). Trả (tập huấn luyện, tập kiểm tra), i mod k = phan thì vào tập kiểm tra."""
    2 <= k <= len(rows) or bao_loi(f"số phần phải từ 2 tới số điểm ({len(rows)})")
    0 <= phan < k or bao_loi(f"phần phải từ 0 tới {k - 1}")
    huan_luyen = list(rows)
    del huan_luyen[phan::k]
    return huan_luyen, rows[phan::k]


def mse_kiem_cheo(rows, k, giai=hoi_quy):
    """Kiểm chéo k phần: mỗi điểm được đoán đúng một lần, bởi nghiệm không học từ điểm đó."""
    tong = Fraction(0)
    for phan in range(k):
        huan_luyen, kiem_tra = chia_tap(rows, k, phan)
        tong += len(kiem_tra) * mse(kiem_tra, giai(huan_luyen))
    return tong / len(rows)


def cham_float(rows, k):
    """Giải bằng float, chấm bằng phân số. Có phần float không giải được thì coi như sai vô hạn."""
    try:
        return mse_kiem_cheo(rows, k, hoi_quy_float)
    except (ArithmeticError, ValueError):
        return math.inf


# ---------- Chọn bậc đa thức ----------

def them_bac(rows, bac):
    """Đổi các hàng x, y thành x, x², …, x^bac, y."""
    return [[phan_so(x) ** j for j in range(1, bac + 1)] + [y] for x, y in rows]


def lay_x_y(rows):
    """Ngược với them_bac: rút các hàng x, x², …, y về x, y."""
    len(rows[0]) >= 2 or bao_loi("cần ít nhất một biến x")
    x_y = [[phan_so(hang[0]), hang[-1]] for hang in rows]
    du = [[*map(Fraction, hang[:-1]), hang[-1]] for hang in rows]
    them_bac(x_y, len(rows[0]) - 1) == du or bao_loi("các biến không phải luỹ thừa của cùng một x")
    return x_y


def bac_toi_da(rows, k):
    """Bậc d cần ít nhất d + 1 giá trị x khác nhau trong mỗi tập huấn luyện thì nghiệm mới duy nhất."""
    cac_tap = [chia_tap(rows, k, phan)[0] for phan in range(k)]
    return min(len(list(groupby(sorted(Fraction(x) for x, _ in tap)))) for tap in cac_tap) - 1


def chon_bac(rows, k, bac_max, cham=mse_kiem_cheo):
    """Thử bậc 1 tới bac_max. Trả (bậc có MSE kiểm chéo nhỏ nhất, bảng các cặp (MSE, bậc))."""
    gioi_han = bac_toi_da(rows, k)
    1 <= bac_max <= gioi_han or bao_loi(f"bậc tối đa phải từ 1 tới {gioi_han}")
    bang = [(cham(them_bac(rows, bac), k), bac) for bac in range(1, bac_max + 1)]
    # MSE bằng nhau thì min so tiếp tới bậc, nên bậc nhỏ hơn thắng.
    return min(bang)[1], bang


# ---------- In kết quả ----------

def _in_hoac_ly_do(ten, ham, *tham_so):
    try:
        _in_so(ten, ham(*tham_so))
    except (ArithmeticError, ValueError) as loi:
        print(f"  {ten}: {loi}")


def _o_bang(diem):
    return diem == math.inf and "không giải được" or _hien_thi(Fraction(diem))


def _tach_tap(rows):
    """Để dành phần cuối làm tập kiểm tra. Báo lỗi khi bộ dữ liệu không hợp để chọn bậc."""
    x_y = lay_x_y(rows)
    len(x_y) >= 2 * SO_PHAN or bao_loi(f"cần ít nhất {2 * SO_PHAN} điểm")
    huan_luyen, kiem_tra = chia_tap(x_y, SO_PHAN, SO_PHAN - 1)
    bac_max = min(BAC_MAX, bac_toi_da(huan_luyen, SO_PHAN))
    bac_max >= 1 or bao_loi("có tập huấn luyện mà mọi x bằng nhau")
    return huan_luyen, kiem_tra, bac_max


def in_chon_bac(rows):
    """Chọn bậc bằng kiểm chéo trên tập huấn luyện. Tập kiểm tra để dành chỉ dùng để chấm một lần ở cuối."""
    try:
        huan_luyen, kiem_tra, bac_max = _tach_tap(rows)
    except ValueError as loi:
        print(f"  Không chọn bậc: {loi}")
        return
    print(f"  Để dành {len(kiem_tra)} điểm làm tập kiểm tra.")
    print(f"  Kiểm chéo {SO_PHAN} phần trên {len(huan_luyen)} điểm còn lại:")
    bac, bang = chon_bac(huan_luyen, SO_PHAN, bac_max)
    bac_float, bang_float = chon_bac(huan_luyen, SO_PHAN, bac_max, cham_float)
    print(f"  {'Bậc':>5} {'MSE, giải bằng Fraction':>25} {'MSE, giải bằng float':>25}")
    for (diem, b), (diem_float, _) in zip(bang, bang_float, strict=True):
        print(f"  {b:>5} {_o_bang(diem):>25} {_o_bang(diem_float):>25}")
    float_giai_duoc = min(bang_float)[0] < math.inf
    ket_luan = ["không giải được bậc nào", f"chọn bậc {bac_float}"][float_giai_duoc]
    print(f"  Fraction chọn bậc {bac}, float {ket_luan}.")
    print("  Giải lại trên cả tập huấn luyện rồi chấm trên tập kiểm tra:")
    _in_kiem_tra("Fraction", hoi_quy, bac, huan_luyen, kiem_tra)
    float_giai_duoc and _in_kiem_tra("float", hoi_quy_float, bac_float, huan_luyen, kiem_tra)


def _in_kiem_tra(ten, giai, bac, huan_luyen, kiem_tra):
    rows = them_bac(kiem_tra, bac)
    try:
        w = giai(them_bac(huan_luyen, bac))
    except (ArithmeticError, ValueError) as loi:
        print(f"  {ten} bậc {bac} không giải được. {loi}")
        return
    _in_so(f"{ten} bậc {bac}: MSE", mse(rows, w))
    _in_hoac_ly_do(f"{ten} bậc {bac}: R²", r2, rows, w)


def in_danh_gia(rows):
    """Chấm mô hình đã cho trên cả bộ, rồi chọn bậc khi các biến là luỹ thừa của cùng một x."""
    w = hoi_quy(rows)
    k = min(SO_PHAN, len(rows))
    _in_so("SSE", tong_binh_phuong_sai_so(rows, w))
    _in_so("MSE", mse(rows, w))
    _in_hoac_ly_do("R²", r2, rows, w)
    _in_hoac_ly_do(f"MSE kiểm chéo {k} phần", mse_kiem_cheo, rows, k)
    in_chon_bac(rows)


def ghi_vi_du_danh_gia(tm):
    """Hai bộ có sẵn: bốn điểm của main.py và 26 năm sinh từ đa thức bậc 3."""
    tep = ghi_vi_du(tm)
    print("Thêm ví dụ 26 năm, y sinh từ đa thức bậc 3 có nhiễu.")
    duong_dan = Path(tm) / "cong_theo_nam.csv"
    duong_dan.write_text("nam,y\n" + "".join(f"{nam},{y}\n" for nam, y in vi_du_cong()), encoding="utf-8")
    return [*tep, duong_dan]


__name__ == "__main__" and sys.exit(chay(in_danh_gia, ghi_vi_du_danh_gia))
