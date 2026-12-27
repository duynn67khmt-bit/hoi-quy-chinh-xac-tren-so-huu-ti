"""Đọc file CSV thành các hàng số hữu tỉ (Fraction).

Dòng đầu của file là tiêu đề (ví dụ: x,y) và bị bỏ qua.
Mỗi dòng sau là một hàng dữ liệu: x₁, …, xₖ, y (cột cuối là y).
"""
import csv
from fractions import Fraction


def doc(tep):
    """Đọc file CSV `tep`, trả list các hàng, mỗi hàng là list Fraction.

    Ví dụ file:
        x,y
        0.1,1/3
        2,-3
    → [[Fraction(1, 10), Fraction(1, 3)], [Fraction(2, 1), Fraction(-3, 1)]]
    """
    ket_qua = []

    # Bước 1: mở file (encoding="utf-8", newline="") và tạo bộ đọc CSV.
    with open(tep, mode="r", encoding="utf-8", newline="") as f:
        bo_doc = csv.reader(f)

        # Bước 2: bỏ dòng tiêu đề (dùng default=None để không lỗi nếu file rỗng).
        next(bo_doc, None)

        # Bước 3: bỏ các dòng trống (giữ lại hàng có ít nhất một ô khác khoảng trắng).
        for hang in filter(lambda h: any(o.strip() for o in h), bo_doc):
            # Bước 4: đổi từng ô thành Fraction thẳng từ chuỗi, không qua float.
            ket_qua.append([Fraction(o.strip()) for o in hang])

    # Bước 5: trả về list các hàng.
    return ket_qua