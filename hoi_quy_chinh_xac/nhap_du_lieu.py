"""Đọc file CSV thành các hàng số hữu tỉ (Fraction).

Dòng không trống đầu tiên là tiêu đề (ví dụ: x,y) và xác định số cột.
Mỗi dòng sau là một hàng dữ liệu: x₁, …, xₖ, y (cột cuối là y).
"""
import csv
from fractions import Fraction


def _bao_loi_so_cot(tep, dong, thuc_te, can):
    raise ValueError(f"{tep}, dòng {dong} có {thuc_te} cột, cần {can} cột theo tiêu đề")


def doc(tep):
    """Đọc file CSV `tep`, trả list các hàng, mỗi hàng là list Fraction.

    Ví dụ file:
        x,y
        0.1,1/3
        2,-3
    → [[Fraction(1, 10), Fraction(1, 3)], [Fraction(2, 1), Fraction(-3, 1)]]
    """
    ket_qua = []

    with open(tep, encoding="utf-8-sig", newline="") as f:
        bo_doc = csv.reader(f, strict=True)
        # Lọc một lần cho cả tiêu đề và dữ liệu. line_num vẫn đếm các dòng đã bỏ.
        cac_hang = filter(lambda h: any(o.strip() for o in h), bo_doc)
        so_cot = len(next(cac_hang, ()))
        for hang in cac_hang:
            len(hang) != so_cot and _bao_loi_so_cot(tep, bo_doc.line_num, len(hang), so_cot)
            ket_qua.append([Fraction(o.strip()) for o in hang])

    return ket_qua
