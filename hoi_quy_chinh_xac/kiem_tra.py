"""Test riêng của nhóm, chạy bằng Pytest.

Cài một lần (ở thư mục gốc repo):  python3 -m pip install -e ".[test]"
Chạy test:                         python3 -m pytest

Pytest tự tìm mọi hàm tên test_... trong file này và chạy từng hàm.
Test nào sai thì chỉ test đó báo đỏ, các test còn lại vẫn chạy tiếp.
"""
import subprocess
import sys
from fractions import Fraction as F

from hoi_quy_chinh_xac.giai_he import giai
from hoi_quy_chinh_xac.hoi_quy import hoi_quy
from hoi_quy_chinh_xac.chung_chi import kiem_chung
from hoi_quy_chinh_xac.nhap_du_lieu import doc
from hoi_quy_chinh_xac.kiem_rang_buoc import kiem_tra_tep

# 4 điểm (0,1), (1,2), (2,2), (3,4): nghiệm đúng là [9/10, 9/10]
BON_DIEM = [
    [F(0), F(1)],
    [F(1), F(2)],
    [F(2), F(2)],
    [F(3), F(4)]
]


def nhan(A, w):
    """Tính A·w, để thay nghiệm ngược lại vào hệ."""
    return [sum(a * x for a, x in zip(hang, w)) for hang in A]


def nem_loi(loai_loi, ham, *tham_so):
    """True nếu gọi ham(*tham_so) ném đúng loại lỗi loai_loi, False nếu chạy êm."""
    try:
        ham(*tham_so)
    except loai_loi:
        return True
    return False


# ---------- giai_he.py ----------

# 1) Hệ 2x2, biết trước đáp án
def test_giai_he_2x2():
    assert giai([[F(4), F(6)], [F(6), F(14)]], [F(9), F(18)]) == [F(9, 10), F(9, 10)], "giai: hệ 2x2 sai"


# 2) Hệ cần đổi hàng
def test_giai_can_doi_hang():
    assert giai(
        [[F(0), F(1)], [F(1), F(0)]],
        [F(2), F(3)]
    ) == [F(3), F(2)], "giai: đổi hàng sai"


# 3) Hệ 3x3: thay nghiệm ngược lại
def test_giai_he_3x3():
    A = [
        [F(2), F(1), F(-1)],
        [F(-3), F(-1), F(2)],
        [F(-2), F(1), F(2)]
    ]
    b = [F(8), F(-11), F(-3)]
    assert nhan(A, giai(A, b)) == b, "giai: hệ 3x3 sai"


# 4) Ma trận suy biến phải ném ZeroDivisionError
def test_giai_ma_tran_suy_bien():
    assert nem_loi(
        ZeroDivisionError, giai, [[F(1), F(2)], [F(2), F(4)]], [F(3), F(6)]
    ), "giai: ma trận suy biến phải ném ZeroDivisionError"


# ---------- hoi_quy.py ----------

# 5) 4 điểm (0,1), (1,2), (2,2), (3,4)
def test_hoi_quy_4_diem():
    assert hoi_quy(BON_DIEM) == [F(9, 10), F(9, 10)], "hoi_quy: 4 điểm sai"


# 6) y = 1 + 2*x1 - 3*x2
def test_hoi_quy_nhieu_bien():
    assert hoi_quy([
        [F(0), F(0), F(1)],
        [F(1), F(0), F(3)],
        [F(0), F(1), F(-2)],
        [F(2), F(3), F(-4)],
        [F(5), F(1), F(8)]
    ]) == [F(1), F(2), F(-3)], "hoi_quy: hồi quy nhiều biến sai"


# 7) Dữ liệu dạng chuỗi vẫn chính xác
def test_hoi_quy_du_lieu_chuoi():
    assert hoi_quy([
        ["0", "0.1"],
        ["1", "0.3"],
        ["2", "0.5"]
    ]) == [F(1, 10), F(1, 5)], "hoi_quy: đọc chuỗi sai"


# ---------- chung_chi.py ----------

# 8) Nghiệm đúng của 4 điểm phải trả True
def test_kiem_chung_nghiem_dung():
    assert kiem_chung(BON_DIEM, [F(9, 10), F(9, 10)]) is True, "kiem_chung: nghiệm đúng phải trả True"


# 9) Cùng dữ liệu, nghiệm lệch 1/1000 phải trả False
def test_kiem_chung_nghiem_lech():
    assert kiem_chung(BON_DIEM, [F(9, 10) + F(1, 1000), F(9, 10)]) is False, \
        "kiem_chung: nghiệm lệch 1/1000 phải trả False"


# 10) Nghiệm float gần đúng phải trả False, sai số làm tròn không được che phần dư.
#     Giữ y là F(-4, 3): viết -4/3 sẽ ra float bằng đúng w[0], test không còn tác dụng.
def test_kiem_chung_nghiem_float():
    assert kiem_chung(
        [[F(4), F(-4, 3)], [F(-1), F(-4, 3)]],
        [-1.3333333333333333, 0.0]
    ) is False, "kiem_chung: nghiệm float gần đúng phải trả False"


# 11) w thừa phần tử phải báo lỗi, không được âm thầm bỏ phần thừa
def test_kiem_chung_w_thua_phan_tu():
    assert nem_loi(
        AssertionError, kiem_chung, BON_DIEM, [F(9, 10), F(9, 10), F(5)]
    ), "kiem_chung: w thừa phần tử phải báo lỗi"


# ---------- nhap_du_lieu.py ----------
# tmp_path là thư mục tạm Pytest tự tạo riêng cho từng test, chỉ cần ghi tên nó làm tham số.

# 12) Đọc file mẫu: bỏ tiêu đề, ra đúng các số Fraction
def test_doc_file_mau(tmp_path):
    tep = tmp_path / "a.csv"
    tep.write_text("x,y\n0.1,1/3\n2,-3\n", encoding="utf-8")
    assert doc(tep) == [[F(1, 10), F(1, 3)], [F(2), F(-3)]], "doc: đọc file mẫu sai"


# 13) Dòng trống và dòng chỉ có dấu phẩy phải bị bỏ qua
def test_doc_bo_dong_trong(tmp_path):
    tep = tmp_path / "a.csv"
    tep.write_text("x,y\n0.1,1/3\n\n,\n2,-3\n", encoding="utf-8")
    assert doc(tep) == [[F(1, 10), F(1, 3)], [F(2), F(-3)]], "doc: không bỏ dòng trống"


# ---------- kiem_rang_buoc.py ----------

# 14) File có if phải bị bắt, đúng số dòng
def test_kiem_tra_tep_bat_if(tmp_path):
    tep = tmp_path / "co_if.py"
    tep.write_text("x = 1\nif x:\n    x = 2\n", encoding="utf-8")
    assert kiem_tra_tep(tep) == ["dòng 2: if/elif/else"], "kiem_tra_tep: không bắt được if"


# 15) File sạch phải trả list rỗng
def test_kiem_tra_tep_file_sach(tmp_path):
    tep = tmp_path / "sach.py"
    tep.write_text("x = [1, 2]\nprint(sum(x))\n", encoding="utf-8")
    assert kiem_tra_tep(tep) == [], "kiem_tra_tep: file sạch mà vẫn báo vi phạm"


# Gõ `python3 kiem_tra.py` vẫn được: dòng này gọi Pytest chạy chính file này.
__name__ == "__main__" and sys.exit(subprocess.call([sys.executable, "-m", "pytest", __file__]))
