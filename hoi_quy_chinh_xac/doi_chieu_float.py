"""Đối chiếu hồi quy bằng Fraction và float trên cùng các hàng x₁, …, xₖ, y.

    python3 -m hoi_quy_chinh_xac.doi_chieu_float [a.csv b.csv ...]
"""
import csv
import math
import sys
import tempfile
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

from hoi_quy_chinh_xac.chung_chi import du_hang_cot
from hoi_quy_chinh_xac.giai_he import chia_hang, chon_chot, tru_hang
from hoi_quy_chinh_xac.hoi_quy import chuyen_vi, hoi_quy, ma_tran_X, tich_vo_huong
from hoi_quy_chinh_xac.main import THU_MUC, ghi_vi_du, tong_binh_phuong_sai_so
from hoi_quy_chinh_xac.nhap_du_lieu import doc


def bao_loi(thong_bao):
    raise ValueError(thong_bao)


def hoi_quy_float(rows):
    """Nhận các hàng số như doc() trả về. Tính hệ phương trình chuẩn và giải bằng float."""
    (not rows or not rows[0]) and bao_loi("Cần ít nhất một hàng có cột y")
    # Cột 1 là hệ số chặn. Cột cuối y tạo vế phải Xᵀy trong [XᵀX | Xᵀy].
    cot = chuyen_vi([[1.0, *map(float, hang)] for hang in rows])
    M = [
        [math.fsum(a * b for a, b in zip(u, v, strict=True)) for v in cot]
        for u in cot[:-1]
    ]
    all(math.isfinite(x) for hang in M for x in hang) or bao_loi("Tràn số khi lập hệ bằng float")

    # giai() chuyển đầu vào về Fraction nên chỉ dùng lại các phép biến đổi hàng.
    n = len(M)
    for c in range(n):
        r = chon_chot(M, c)
        M[c], M[r] = M[r], M[c]
        try:
            M[c] = chia_hang(M[c], M[c][c])
        except ZeroDivisionError:
            raise ArithmeticError("Hệ phương trình chuẩn có chốt bằng 0 khi tính bằng float") from None
        for i in [*range(c), *range(c + 1, n)]:
            M[i] = tru_hang(M[i], M[c], M[i][c])
    w = [hang[-1] for hang in M]
    all(map(math.isfinite, w)) or bao_loi("Hệ số float không hữu hạn")
    return w


def do_lech(rows, trai, phai):
    """Độ lệch tuyệt đối từng hệ số, dự đoán lệch nhất và độ lệch SSE trên dữ liệu gốc."""
    # Fraction(float) giữ đúng giá trị nhị phân. Ép cả hai về float trước khi
    # trừ sẽ làm mất cả sai số giữa 1/10 và 0.1.
    a, b = list(map(Fraction, trai)), list(map(Fraction, phai))
    hieu = [x - y for x, y in zip(a, b, strict=True)]
    lech_du_doan = max(abs(tich_vo_huong(hang, hieu)) for hang in ma_tran_X(rows))
    lech_sse = abs(tong_binh_phuong_sai_so(rows, a) - tong_binh_phuong_sai_so(rows, b))
    return list(map(abs, hieu)), lech_du_doan, lech_sse


def _hien_thi(q):
    """Chỉ làm tròn khi in. Decimal tránh in nhầm số rất nhỏ thành 0."""
    return format(Decimal(q.numerator) / Decimal(q.denominator), ".7g")


def in_doi_chieu(rows, trai, phai, ten_trai, ten_phai):
    """In hai bộ hệ số trên cùng thang đo và chênh lệch giữa hai mô hình."""
    lech, du_doan, sse = do_lech(rows, trai, phai)
    print(f"  {'Hệ số':<7} {ten_trai:>22} {ten_phai:>22} {'Lệch tuyệt đối':>16}")
    for i, (x, y, d) in enumerate(zip(trai, phai, lech, strict=True)):
        print(f"  w{i:<6} {str(x):>22} {str(y):>22} {_hien_thi(d):>16}")
    print(f"  Độ lệch hệ số lớn nhất     = {_hien_thi(max(lech))}")
    print(f"  Độ lệch dự đoán lớn nhất   = {_hien_thi(du_doan)}")
    print(f"  Độ lệch SSE                = {_hien_thi(sse)}")


def doi_chieu_float(rows):
    """Chạy hai phép hồi quy độc lập trên cùng dữ liệu."""
    in_doi_chieu(rows, hoi_quy(rows), hoi_quy_float(rows), "Fraction", "float")


def _chay_mot_tep(tep, doi_chieu):
    print(f"Bộ dữ liệu: {Path(tep).name}")
    try:
        rows = doc(tep) or bao_loi("Không có hàng dữ liệu sau tiêu đề")
        du_hang = du_hang_cot(rows)
        du_hang and doi_chieu(rows)
        not du_hang and print("  Thiếu hạng, không có bộ hệ số duy nhất để đối chiếu.")
        return True
    except (OSError, csv.Error, ValueError, ArithmeticError) as loi:
        print(f"  Không thể đối chiếu {Path(tep).name}: {loi}", file=sys.stderr)
        return False


def chay(doi_chieu):
    """Hai chương trình dùng chung cách chọn file và ví dụ 4 điểm của main.py."""
    for luong in (sys.stdout, sys.stderr):
        hasattr(luong, "reconfigure") and luong.reconfigure(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tm:
        tep_csv = sys.argv[1:] or sorted((Path(THU_MUC) / "du_lieu").glob("*.csv")) or ghi_vi_du(tm)
        ket_qua = [_chay_mot_tep(tep, doi_chieu) for tep in tep_csv]
    return int(not all(ket_qua))


__name__ == "__main__" and sys.exit(chay(doi_chieu_float))
