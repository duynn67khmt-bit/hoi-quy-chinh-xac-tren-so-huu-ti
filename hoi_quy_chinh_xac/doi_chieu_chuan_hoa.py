"""So sánh hồi quy trước và sau khi đưa từng biến x về khoảng [0, 1].

    python3 -m hoi_quy_chinh_xac.doi_chieu_chuan_hoa [a.csv b.csv ...]
"""
import math
import sys
from fractions import Fraction

from hoi_quy_chinh_xac.doi_chieu_float import (
    bao_loi, chay, hoi_quy_float, in_doi_chieu, in_moc, sang_float, so_gon, thu_float,
)
from hoi_quy_chinh_xac.giai_he import phan_so
from hoi_quy_chinh_xac.hoi_quy import chuyen_vi, hoi_quy


def chuan_hoa(rows, kieu=Fraction):
    """Đổi zⱼ = (xⱼ − minⱼ) / (maxⱼ − minⱼ) trong kiểu số đã chọn. Giữ nguyên y."""
    (not rows or not rows[0]) and bao_loi("Cần ít nhất một hàng có cột y")
    du_lieu = [[kieu(phan_so(x)) for x in hang] for hang in rows]
    cac_x = chuyen_vi(du_lieu)[:-1]
    moc = [min(cot) for cot in cac_x]
    khoang = [max(cot) - a for cot, a in zip(cac_x, moc, strict=True)]
    for j, s in enumerate(khoang, start=1):
        s == 0 and bao_loi(f"Biến x{j} có khoảng biến thiên bằng 0 khi dùng {kieu.__name__}")

    ket_qua = [
        [(x - a) / s for x, a, s in zip(hang[:-1], moc, khoang, strict=True)] + [hang[-1]]
        for hang in du_lieu
    ]
    return ket_qua, moc, khoang


def ve_thang_goc(w, moc, khoang):
    """Thay zⱼ vào mô hình, chia từng hệ số cho khoảng và điều chỉnh hệ số chặn."""
    he_so = [b / s for b, s in zip(w[1:], khoang, strict=True)]
    # sum(float) đổi thuật toán từ Python 3.12. Giữ tổng Fraction hoàn toàn chính xác.
    tong = isinstance(w[0], float) and math.fsum or sum
    chan = w[0] - tong(a * b for a, b in zip(moc, he_so, strict=True))
    return [chan, *he_so]


def _float_chuan_hoa(rows):
    """Tính cả mốc, khoảng, nghiệm và phép quy đổi bằng float."""
    z_f, moc_f, khoang_f = chuan_hoa(sang_float(rows), float)
    w = ve_thang_goc(hoi_quy_float(z_f), moc_f, khoang_f)
    all(map(math.isfinite, w)) or bao_loi("Hệ số float không hữu hạn sau quy đổi")
    return w


def doi_chieu_chuan_hoa(rows):
    """So từng nghiệm với cùng một mốc Fraction trên thang gốc."""
    goc = in_moc(rows)
    z, moc, khoang = chuan_hoa(rows)
    for j, (a, s) in enumerate(zip(moc, khoang, strict=True), start=1):
        print(f"  z{j} = (x{j} − ({so_gon(a)})) / ({so_gon(s)})")

    quy_doi = ve_thang_goc(hoi_quy(z), moc, khoang)
    in_doi_chieu(rows, goc, quy_doi, "Fraction", "Fraction sau chuẩn hóa")
    goc != quy_doi and bao_loi("Hệ số Fraction sau quy đổi không trùng với nghiệm gốc")
    print("  Fraction trùng tuyệt đối.")

    thu_float(rows, goc, hoi_quy_float, "float thô")
    thu_float(rows, goc, _float_chuan_hoa, "float sau chuẩn hóa")


__name__ == "__main__" and sys.exit(chay(doi_chieu_chuan_hoa))
