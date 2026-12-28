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

from hoi_quy_chinh_xac.chung_chi import du_hang_cot, kiem_chung
from hoi_quy_chinh_xac.giai_he import chia_hang, chon_chot, tru_hang
from hoi_quy_chinh_xac.hoi_quy import chuyen_vi, hoi_quy, ma_tran_X, tich_vo_huong
from hoi_quy_chinh_xac.main import THU_MUC, ghi_vi_du, tong_binh_phuong_sai_so
from hoi_quy_chinh_xac.nhap_du_lieu import doc


def bao_loi(thong_bao):
    raise ValueError(thong_bao)


def vi_du_bac_ba():
    """Dữ liệu có nhiễu của kế hoạch M6, mỗi năm một hàng từ 2000 đến 2025."""
    # Nguồn: g = random.Random(2027), lần lượt lấy
    # "%.2f" % (50 + 0.8*(nam - 2000) + g.uniform(-2, 2)).
    # Giữ cố định các chuỗi thập phân để đọc chính xác bằng Fraction.
    y = """
        48.43 50.66 49.65 51.69 52.82 55.62 53.53 54.32 56.78
        56.31 58.75 57.11 60.24 59.61 60.22 63.01 64.54 65.03
        64.10 64.11 66.94 66.15 66.98 67.28 69.02 68.66
    """.split()
    return [
        [nam, nam**2, nam**3, Fraction(gia_tri)]
        for nam, gia_tri in zip(range(2000, 2026), y, strict=True)
    ]


def _ghi_vi_du(tm):
    tep = ghi_vi_du(tm)
    print("Thêm ví dụ bậc 3 theo năm có nhiễu và ví dụ 4 điểm dịch x thêm 10⁹.")
    x_lon = [[10**9 + x, y] for x, y in doc(tep[0])]
    for ten, tieu_de, rows in (
        ("bac_3_theo_nam.csv", ("nam", "nam^2", "nam^3", "y"), vi_du_bac_ba()),
        ("x_lon.csv", ("x", "y"), x_lon),
    ):
        duong_dan = Path(tm) / ten
        with duong_dan.open("w", encoding="utf-8", newline="") as f:
            ghi = csv.writer(f)
            ghi.writerow(tieu_de)
            ghi.writerows(rows)
        tep.append(duong_dan)
    return tep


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
            raise ArithmeticError("Hệ phương trình chuẩn có chốt bằng 0.") from None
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
    try:
        hieu = [x - y for x, y in zip(a, b, strict=True)]
    except ValueError:
        raise ValueError(f"Hai nghiệm có số hệ số khác nhau ({len(a)} và {len(b)})") from None
    lech_du_doan = max(abs(tich_vo_huong(hang, hieu)) for hang in ma_tran_X(rows))
    lech_sse = abs(tong_binh_phuong_sai_so(rows, a) - tong_binh_phuong_sai_so(rows, b))
    return list(map(abs, hieu)), lech_du_doan, lech_sse


def _hien_thi(q, chu_so=7):
    """Chỉ làm tròn khi in. Decimal tránh in nhầm số rất nhỏ thành 0."""
    return format(Decimal(q.numerator) / Decimal(q.denominator), f".{chu_so}g")


def so_gon(x):
    """Giữ nguyên số ngắn, đánh dấu ≈ khi phải rút gọn phân số dài."""
    try:
        chuoi = str(x)
    except ValueError:  # Python giới hạn số chữ số khi in số nguyên rất lớn.
        chuoi = ""
    return chuoi and len(chuoi) <= 24 and chuoi or "≈" + _hien_thi(Fraction(x), 15)


def _in_so(ten, x):
    gia_tri = so_gon(x)
    dau = gia_tri.startswith("≈") and "≈" or "="
    print(f"  {ten} {dau} {gia_tri.removeprefix('≈')}")


def _in_chat_luong(rows, w):
    # Đánh giá đúng giá trị nhị phân của nghiệm float trên các hàng gốc.
    sse = tong_binh_phuong_sai_so(rows, list(map(Fraction, w)))
    _in_so("SSE", sse)
    print(f"  kiem_chung = {kiem_chung(rows, w)}")


def in_moc(rows):
    """In nghiệm chính xác ngay cả khi phép giải bằng float sau đó mất chốt."""
    w = hoi_quy(rows)
    print("Fraction (mốc chính xác)")
    for i, x in enumerate(w):
        _in_so(f"w{i}", x)
    _in_chat_luong(rows, w)
    return w


def in_doi_chieu(rows, trai, phai, ten_trai, ten_phai):
    """In nghiệm bên phải và đo độ lệch so với nghiệm bên trái làm mốc."""
    lech, du_doan, sse = do_lech(rows, trai, phai)
    print(f"\n{ten_phai} so với {ten_trai}")
    print(f"  {'Hệ số':<6} {'Giá trị':>24} {'Lệch tuyệt đối':>16} {'Lệch tương đối':>17}")
    for i, (x, y, d) in enumerate(zip(map(Fraction, trai), phai, lech, strict=True)):
        phan_tram = x and _hien_thi(100 * d / abs(x)) + "%" or "không xác định"
        print(f"  w{i:<5} {so_gon(y):>24} {_hien_thi(d):>16} {phan_tram:>17}")
    _in_chat_luong(rows, phai)
    print(f"  Độ lệch hệ số lớn nhất     = {_hien_thi(max(lech))}")
    print(f"  Độ lệch dự đoán lớn nhất   = {_hien_thi(du_doan)}")
    print(f"  Độ lệch SSE                = {_hien_thi(sse)}")


def thu_float(rows, moc, giai, ten):
    """Một phép giải float có thể thất bại dù X đủ hạng trong số học chính xác."""
    try:
        w = giai(rows)
    except (ArithmeticError, ValueError) as loi:
        print(f"{ten} không giải được. {loi}")
        return
    in_doi_chieu(rows, moc, w, "Fraction", ten)


def doi_chieu_float(rows):
    """Chạy hai phép hồi quy độc lập trên cùng dữ liệu."""
    moc = in_moc(rows)
    thu_float(rows, moc, hoi_quy_float, "float thô")


def _chay_mot_tep(tep, doi_chieu):
    print(f"\nBộ dữ liệu: {Path(tep).name}")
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
    """Ưu tiên đường dẫn đã cho, rồi tới du_lieu/ và cuối cùng là ba ví dụ."""
    for luong in (sys.stdout, sys.stderr):
        hasattr(luong, "reconfigure") and luong.reconfigure(encoding="utf-8")
    with tempfile.TemporaryDirectory() as tm:
        tep_csv = sys.argv[1:] or sorted((Path(THU_MUC) / "du_lieu").glob("*.csv")) or _ghi_vi_du(tm)
        ket_qua = [_chay_mot_tep(tep, doi_chieu) for tep in tep_csv]
    return int(not all(ket_qua))


__name__ == "__main__" and sys.exit(chay(doi_chieu_float))
