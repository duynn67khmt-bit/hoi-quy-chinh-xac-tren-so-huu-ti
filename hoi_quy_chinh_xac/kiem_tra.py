"""Test riêng của nhóm. Chạy: python3 kiem_tra.py (trong thư mục hoi_quy_chinh_xac)."""
from fractions import Fraction as F

from giai_he import giai
from hoi_quy import hoi_quy

def nhan(A, w):
    """Tính A·w, để thay nghiệm ngược lại vào hệ."""
    return [sum(a * x for a, x in zip(hang, w)) for hang in A]

# ---------- giai_he.py ----------

# 1) Hệ 2x2, biết trước đáp án
assert giai([[F(4), F(6)], [F(6), F(14)]], [F(9), F(18)]) == [F(9, 10), F(9, 10)], "giai: hệ 2x2 sai"

# 2) Hệ cần đổi hàng
assert giai(
    [[F(0), F(1)], [F(1), F(0)]],
    [F(2), F(3)]
) == [F(3), F(2)], "giai: đổi hàng sai"

# 3) Hệ 3x3: thay nghiệm ngược lại
A = [
    [F(2), F(1), F(-1)],
    [F(-3), F(-1), F(2)],
    [F(-2), F(1), F(2)]
]
b = [F(8), F(-11), F(-3)]

assert nhan(A, giai(A, b)) == b, "giai: hệ 3x3 sai"

# 4) Ma trận suy biến phải ném ZeroDivisionError
try:
    giai([[F(1), F(2)], [F(2), F(4)]], [F(3), F(6)])
    raise AssertionError("giai: ma trận suy biến phải ném ZeroDivisionError")
except ZeroDivisionError:
    pass

# ---------- hoi_quy.py ----------

# 5) 4 điểm (0,1), (1,2), (2,2), (3,4)
assert hoi_quy([
    [F(0), F(1)],
    [F(1), F(2)],
    [F(2), F(2)],
    [F(3), F(4)]
]) == [F(9, 10), F(9, 10)], "hoi_quy: 4 điểm sai"

# 6) y = 1 + 2*x1 - 3*x2
assert hoi_quy([
    [F(0), F(0), F(1)],
    [F(1), F(0), F(3)],
    [F(0), F(1), F(-2)],
    [F(2), F(3), F(-4)],
    [F(5), F(1), F(8)]
]) == [F(1), F(2), F(-3)], "hoi_quy: hồi quy nhiều biến sai"

# 7) Dữ liệu dạng chuỗi vẫn chính xác
assert hoi_quy([
    ["0", "0.1"],
    ["1", "0.3"],
    ["2", "0.5"]
]) == [F(1, 10), F(1, 5)], "hoi_quy: đọc chuỗi sai"

print("kiem_tra: tất cả đều đạt")
