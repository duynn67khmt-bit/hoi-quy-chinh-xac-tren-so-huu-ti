"""Test riêng của nhóm, chạy bằng Pytest.

Cài một lần (ở thư mục gốc repo):  python3 -m pip install -e ".[test]"
Chạy test:                         python3 -m pytest

Pytest tự tìm mọi hàm tên test_... trong file này và chạy từng hàm.
Test nào sai thì chỉ test đó báo đỏ, các test còn lại vẫn chạy tiếp.
"""
import csv
import hashlib
import math
import random
import re
import subprocess
import sys
import unittest
from decimal import Decimal, localcontext
from fractions import Fraction as F

from hoi_quy_chinh_xac import main
from hoi_quy_chinh_xac import sinh_smt2 as smt
from hoi_quy_chinh_xac import doi_nist as nist
from hoi_quy_chinh_xac import doi_chieu_float as dc
from hoi_quy_chinh_xac import doi_chieu_chuan_hoa as ch
from hoi_quy_chinh_xac import danh_gia as dg
from hoi_quy_chinh_xac.doi_chieu_float import do_lech, hoi_quy_float
from hoi_quy_chinh_xac.doi_chieu_chuan_hoa import chuan_hoa, ve_thang_goc
from hoi_quy_chinh_xac.giai_he import giai
from hoi_quy_chinh_xac.hoi_quy import hoi_quy
from hoi_quy_chinh_xac.chung_chi import du_hang_cot, kiem_chung
from hoi_quy_chinh_xac.nhap_du_lieu import doc, doc_so
from hoi_quy_chinh_xac.kiem_rang_buoc import kiem_tra_tep
from hoi_quy_chinh_xac.sinh_lean import sinh_lean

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


def _bo_qua(ly_do):
    raise unittest.SkipTest(ly_do)


def bat_loi(ham, *tham_so):
    """Gọi ham(*tham_so), trả về lỗi mà nó ném ra, hoặc None nếu chạy êm."""
    try:
        ham(*tham_so)
    except Exception as loi:
        return loi
    return None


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
    loi = bat_loi(giai, [[F(1), F(2)], [F(2), F(4)]], [F(3), F(6)])
    assert isinstance(loi, ZeroDivisionError), "giai: ma trận suy biến phải ném ZeroDivisionError"


# A không vuông hoặc b thiếu phần tử thì phải báo lỗi, không được âm thầm bỏ bớt số
def test_giai_sai_kich_thuoc():
    for A, b in (
        ([[F(1), F(2), F(3)], [F(4), F(5), F(6)]], [F(7), F(8)]),
        ([[F(1), F(0)], [F(0), F(1)]], [F(5)]),
    ):
        assert isinstance(bat_loi(giai, A, b), AssertionError), "giai: sai kích thước phải ném AssertionError"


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


# Không có hàng nào thì báo rõ là dữ liệu rỗng
def test_hoi_quy_du_lieu_rong():
    loi = bat_loi(hoi_quy, [])
    assert isinstance(loi, AssertionError) and "rỗng" in str(loi), "hoi_quy: dữ liệu rỗng phải báo rõ"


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
    loi = bat_loi(kiem_chung, BON_DIEM, [F(9, 10), F(9, 10), F(5)])
    assert isinstance(loi, AssertionError), "kiem_chung: w thừa phần tử phải báo lỗi"


def test_kiem_chung_w_thieu_phan_tu():
    for w in ([], [F(9, 10)]):
        assert isinstance(bat_loi(kiem_chung, BON_DIEM, w), AssertionError)


def test_kiem_chung_chuoi_va_so_bieu_dien_chinh_xac():
    rows = [["0", "1/2"], ["1", "0.75"], ["2", "1"]]
    assert kiem_chung(rows, ["0.5", "1/4"]) is True
    assert kiem_chung(rows, [0.5, 0.25]) is True


def test_kiem_chung_chi_co_he_so_chan():
    # Khi không có biến giải thích, nghiệm là trung bình của y.
    rows = [[1], [2], [4]]
    assert kiem_chung(rows, [F(7, 3)]) is True
    assert kiem_chung(rows, [2]) is False


def test_kiem_chung_tung_cot_khi_co_nhieu_bien():
    # y = 1 + 2·x1 − 3·x2 + x1·x2. Phần dư khác 0 nhưng trực giao với cả ba cột.
    rows = [[-1, -1, 3], [-1, 1, -5], [1, -1, 5], [1, 1, 1]]
    assert kiem_chung(rows, [1, 2, -3]) is True

    # Ba cột trực giao nên mỗi lần đổi một hệ số chỉ một phần tử của Xᵀe khác 0.
    lech = F(1, 10**30)
    assert kiem_chung(rows, [1 + lech, 2, -3]) is False
    assert kiem_chung(rows, [1, 2 + lech, -3]) is False
    assert kiem_chung(rows, [1, 2, -3 + lech]) is False
    # Xᵀe = [4·lech, −4·lech, 0]. Tổng bằng 0 nhưng hai thành phần khác 0.
    assert kiem_chung(rows, [1 + lech, 2 - lech, -3]) is False


# 12) Hai nghiệm khác nhau cùng tối ưu khi x trùng với cột hệ số chặn
def test_hai_nghiem_cung_toi_uu():
    trung_cot = [[1, 2], [1, 4]]
    assert kiem_chung(trung_cot, [3, 0]) is True, "kiem_chung: [3, 0] cũng là nghiệm tối ưu"
    assert kiem_chung(trung_cot, [2, 1]) is True, "kiem_chung: [2, 1] cũng là nghiệm tối ưu"
    assert kiem_chung(trung_cot, [2, 0]) is False, "kiem_chung: dự đoán 2 khác trung bình 3"
    assert du_hang_cot(trung_cot) is False, "du_hang_cot: nghiệm không duy nhất phải trả False"


# 13) Thiếu hạng: một cột là bội của cột khác, hoặc ít hàng hơn số cột (kể cả cột 1)
def test_du_hang_cot_thieu_hang():
    assert du_hang_cot([[1, 2, 3], [2, 4, 7], [3, 6, 8]]) is False, "du_hang_cot: x2 = 2·x1 phải trả False"
    assert du_hang_cot([[0, 1, 3], [1, 0, 4]]) is False, "du_hang_cot: hai hàng, ba cột phải trả False"


# 14) Đủ hạng, kể cả khi hai cột chỉ lệch nhau 1/10^30
def test_du_hang_cot_du_hang():
    assert du_hang_cot(BON_DIEM) is True, "du_hang_cot: 4 điểm phải trả True"
    assert du_hang_cot([[0, 0, 1], [1, 1, 2], [2, 2 + F(1, 10**30), 3]]) is True, \
        "du_hang_cot: hai cột lệch 1/10^30 vẫn là đủ hạng"


# 15) Dữ liệu truyền trực tiếp cũng phải có số cột đồng nhất
def test_hang_lech_so_cot():
    for lech_cot in ([[0, 1], [1, 999, 3], [2, 5]], [[0, 1], [3], [2, 5]]):
        assert isinstance(bat_loi(hoi_quy, lech_cot), ValueError), "hoi_quy: hàng lệch số cột phải báo lỗi"
        assert isinstance(bat_loi(kiem_chung, lech_cot, [1, 2]), ValueError), \
            "kiem_chung: hàng lệch số cột phải báo lỗi"
        assert isinstance(bat_loi(du_hang_cot, lech_cot), ValueError), "du_hang_cot: hàng lệch số cột phải báo lỗi"


class So64(int):
    """Số nguyên 64 bit như np.int64: kết quả quá cỡ thì mất phần trên mà không báo. Test không được import numpy."""
    numerator = property(lambda so: so)
    denominator = property(lambda so: So64(1))
    cat = staticmethod(lambda so: So64((so + 2**63) % 2**64 - 2**63))
    __mul__ = __rmul__ = lambda a, b: So64.cat(int(a) * int(b))
    __add__ = __radd__ = lambda a, b: So64.cat(int(a) + int(b))
    __sub__ = lambda a, b: So64.cat(int(a) - int(b))
    __rsub__ = lambda a, b: So64.cat(int(b) - int(a))
    __floordiv__ = lambda a, b: So64.cat(int(a) // int(b))


def test_mang_so_nguyen_64_bit_khong_lam_tran_so():
    bo = [[46, 36, 11, 74], [54, 80, 34, 87], [19, 24, 7, 23], [93, 43, 69, 37], [76, 34, 86, 71]]
    bo_64 = [[So64(x) for x in hang] for hang in bo]
    w = hoi_quy(bo)
    assert hoi_quy(bo_64) == w and kiem_chung(bo_64, w) is True
    lon = 3 * 10**9
    assert giai([[So64(lon), So64(1)], [So64(1), So64(lon)]], [So64(lon), So64(0)]) == giai([[lon, 1], [1, lon]], [lon, 0])
    assert kiem_chung([[0, lon], [lon, 0]], [So64(lon), So64(-1)]) is True


# ---------- nhap_du_lieu.py ----------
# tmp_path là thư mục tạm Pytest tự tạo riêng cho từng test, chỉ cần ghi tên nó làm tham số.

# 16) Đọc file mẫu: bỏ tiêu đề, ra đúng các số Fraction
def test_doc_file_mau(tmp_path):
    tep = tmp_path / "a.csv"
    tep.write_text("x,y\n0.1,1/3\n2,-3\n", encoding="utf-8")
    assert doc(tep) == [[F(1, 10), F(1, 3)], [F(2), F(-3)]], "doc: đọc file mẫu sai"


# 17) Dòng trống và dòng chỉ có dấu phẩy phải bị bỏ qua
def test_doc_bo_dong_trong(tmp_path):
    tep = tmp_path / "a.csv"
    tep.write_text("x,y\n0.1,1/3\n\n,\n2,-3\n", encoding="utf-8")
    assert doc(tep) == [[F(1, 10), F(1, 3)], [F(2), F(-3)]], "doc: không bỏ dòng trống"


def test_doc_dong_trong_truoc_tieu_de(tmp_path):
    tep = tmp_path / "a.csv"
    noi_dung = "\n  \t\n,,\nx,y\n0,1/3\n"
    tep.write_text(noi_dung, encoding="utf-8-sig")
    assert doc(tep) == [[F(0), F(1, 3)]]

    tep.write_text(noi_dung + "1,999,3\n", encoding="utf-8-sig")
    loi = bat_loi(doc, tep)
    assert isinstance(loi, ValueError) and "dòng 6" in str(loi)


# 18) Hàng thừa cột phải báo lỗi kèm đúng số dòng, tính cả dòng trống
def test_doc_hang_thua_cot(tmp_path):
    tep = tmp_path / "a.csv"
    tep.write_text("x,y\n0,1\n\n1,999,3\n2,5\n", encoding="utf-8")
    loi = bat_loi(doc, tep)
    assert isinstance(loi, ValueError) and "dòng 4" in str(loi), "doc: hàng thừa cột phải báo lỗi ở dòng 4"


# 19) Hàng đầu thiếu cột so với tiêu đề cũng phải báo lỗi
def test_doc_hang_thieu_cot(tmp_path):
    tep = tmp_path / "a.csv"
    tep.write_text("x,y\n1\n", encoding="utf-8")
    loi = bat_loi(doc, tep)
    assert isinstance(loi, ValueError) and "dòng 2" in str(loi), "doc: hàng thiếu cột phải báo lỗi ở dòng 2"


# File thiếu dòng tiêu đề mà vẫn nhận thì điểm đầu tiên mất, và nghiệm sai vẫn được báo ĐÚNG
def test_doc_thieu_tieu_de(tmp_path):
    tep = tmp_path / "a.csv"
    for noi_dung, dong in (("0,1\n1,2\n2,2\n3,4\n", 1), ("\n1/2, -3e2\n1,2\n", 2), ("5\n6\n", 1)):
        tep.write_text(noi_dung, encoding="utf-8")
        loi = bat_loi(doc, tep)
        assert isinstance(loi, ValueError) and "tiêu đề" in str(loi) and f"dòng {dong}" in str(loi), noi_dung
    tep.write_text("2000,y\n1,2\n", encoding="utf-8")   # có một ô chữ thì vẫn là tiêu đề
    assert doc(tep) == [[F(1), F(2)]]


def test_doc_so_tu_choi_so_mu_qua_lon():
    # 1e999999999 có một tỉ chữ số, tính ra thì treo máy.
    for so in ("1E+1000", "-2.5e-1000", "1e0001000", " 1e99999 ", "1e999999999", "1e" + "9" * 5000):
        loi = bat_loi(doc_so, so)
        assert isinstance(loi, ValueError) and "số mũ" in str(loi) and len(str(loi)) < 200, so[:20]
    assert doc_so(" 1e999 ") == F(10**999) and doc_so("-1e-0999") == F(-1, 10**999)
    assert [doc_so(so) for so in ("0.1", "1/3", "-3", "2.5E-4", "+7")] == [F(1, 10), F(1, 3), -3, F(1, 4000), 7]
    for so in ("1_000", "1e1_000", "1/2/3", "--1", ""):   # Python 3.10 không hiểu 1_000, nên bản nào cũng từ chối
        assert "không đọc được số" in str(bat_loi(doc_so, so)), so


def test_doc_o_khong_phai_so_thi_bao_dung_dong(tmp_path):
    tep = tmp_path / "a.csv"
    for o, can in (("", "không đọc được số ''"), ("abc", "không đọc được số 'abc'"), ("1/0", "mẫu bằng 0"),
                   ("nan", "không đọc được số 'nan'"), ("1e5000", "số mũ")):
        tep.write_text(f"x,y\n1,2\n\n3,{o}\n", encoding="utf-8")
        loi = bat_loi(doc, tep)
        assert isinstance(loi, ValueError) and "dòng 4" in str(loi) and can in str(loi), o


def test_doc_dau_cham_phay_thi_chi_cach_sua(tmp_path):
    tep = tmp_path / "a.csv"
    tep.write_text("x;y\n0,1;1\n1,5;2\n", encoding="utf-8")
    loi = bat_loi(doc, tep)
    assert isinstance(loi, ValueError) and "dấu chấm phẩy" in str(loi)


# ---------- kiem_rang_buoc.py ----------

# 20) File có if phải bị bắt, đúng số dòng, kể cả if viết trên một dòng
def test_kiem_tra_tep_bat_if(tmp_path):
    tep = tmp_path / "co_if.py"
    tep.write_text("x = 1\nif x:\n    x = 2\n", encoding="utf-8")
    assert kiem_tra_tep(tep) == ["dòng 2: if/elif/else"], "kiem_tra_tep: không bắt được if"
    tep.write_text("if x: print(x)", encoding="utf-8")
    assert kiem_tra_tep(tep) == ["dòng 1: if/elif/else"], "kiem_tra_tep: không bắt được if một dòng"


# 21) Import thư viện ngoài, hoặc import file của nhóm bằng tên trần, đều là vi phạm
def test_kiem_tra_tep_bat_import_sai(tmp_path):
    tep = tmp_path / "import_sai.py"
    for lenh in ("import numpy", "from giai_he import giai"):
        tep.write_text(lenh, encoding="utf-8")
        assert len(kiem_tra_tep(tep)) == 1, f"kiem_tra_tep: không bắt được `{lenh}`"


# 22) File sạch phải trả list rỗng: thư viện chuẩn (kể cả json) và gói nội bộ đều được import
def test_kiem_tra_tep_file_sach(tmp_path):
    tep = tmp_path / "sach.py"
    tep.write_text(
        "import json\n"
        "from rational_regression import fit_linear\n"
        "from hoi_quy_chinh_xac.giai_he import giai\n"
        "print(sum([1, 2]))\n", encoding="utf-8")
    assert kiem_tra_tep(tep) == [], "kiem_tra_tep: file sạch mà vẫn báo vi phạm"


def test_kiem_tra_tep_import_tuong_doi_va_import_dong(tmp_path):
    tep = tmp_path / "import_sai.py"
    for ma in (
        "from . import giai_he",
        "exec('import numpy')",
        "from ..ngoai import ham",
        "import csv, pytest as pt",
        "__import__('numpy.linalg')",
        "from importlib import __import__ as nap\nnap('pytest')",
        "import importlib as il\nil.import_module('giai_he')",
        "from importlib import import_module as nap\nnap(name='pytest')",
        "nap = __import__\nnap(ten_chua_biet)",
    ):
        tep.write_text(ma, encoding="utf-8")
        loi = kiem_tra_tep(tep)
        assert len(loi) == 1 and loi[0].startswith(f"dòng {len(ma.splitlines())}:"), ma


def test_kiem_tra_tep_ham_cam_qua_bi_danh(tmp_path):
    tep = tmp_path / "bi_danh.py"
    for ma in (
        "import builtins as b\nb.dict()",
        "from builtins import set as S\nS()",
        "D: type = dict\nD()",
        "S, F = set, frozenset\nF()",
        "dict.fromkeys('abc')",
        "import builtins as b\nvars(b)['set']()",
        "eval('frozenset()')",
        "__builtins__['dict']()",
        "getattr(__import__('builtins'), 'set')()",
        "(tao := set)()",
    ):
        tep.write_text(ma, encoding="utf-8")
        assert len(kiem_tra_tep(tep)) == 1, ma


def test_kiem_tra_tep_khong_bat_nham_ten(tmp_path):
    tep = tmp_path / "sach.py"
    tep.write_text(
        "import builtins as b\n"
        "from importlib import import_module as nap\n"
        "nap('fractions')\n"
        "def dat(b):\n    b.set()\n"
        "tao = dict\ntao = list\ntao()\n"
        "b.hash('dict()')  # import pytest\n", encoding="utf-8")
    assert kiem_tra_tep(tep) == []


def test_kiem_tra_tep_bi_danh_khi_gan_co_dau_sao(tmp_path):
    tep = tmp_path / "sao.py"
    for gan in ("D, *con = dict, 1, 2", "*con, D = 1, 2, dict", "a, *con, D = 1, 2, 3, dict", "[D, *con] = [dict]", "x = D, *con = dict, 1"):
        tep.write_text(f"{gan}\nD()\n", encoding="utf-8")
        assert kiem_tra_tep(tep) == ["dòng 2: gọi dict()"], gan
    # Biến có dấu * là list, và gán lại thì bí danh cũ hết hiệu lực.
    for ma in ("a, *D = 1, dict\nD()", "D = dict\nD, x = f()\nD()", "D = dict\n*D, x = 1, 2\nD()", "D = (dict, set)\nD()"):
        tep.write_text(ma + "\n", encoding="utf-8")
        assert kiem_tra_tep(tep) == [], ma


def test_kiem_tra_tep_bao_dung_dong_va_thu_tu(tmp_path):
    tep = tmp_path / "nhieu_loi.py"
    tep.write_text(
        "for x in xs:\n    pass\nelse:\n    elsewhere = 1\n"
        "try:\n    pass\nexcept ValueError:\n    pass\nelse:\n    pass\n"
        "s = [x for x in xs if x]\n"
        "match s:\n    case _: pass\n", encoding="utf-8")
    assert [loi.split(":")[0] for loi in kiem_tra_tep(tep)] == ["dòng 3", "dòng 9", "dòng 11", "dòng 12"]


# ---------- main.py ----------
# capsys và monkeypatch cũng có sẵn trong Pytest: capsys đọc lại những gì chương trình đã in,
# monkeypatch thay tạm một hàm trong lúc test.

# 23) Một file CSV đi trọn quy trình: đọc, giải, kiểm chứng, in đúng kết quả
def test_main_chay_tron_mot_file(tmp_path, capsys):
    tep = tmp_path / "bon_diem.csv"
    tep.write_text(main.VI_DU_4_DIEM, encoding="utf-8")
    assert main.chay_mot_tep(tep) is True, "main: ví dụ 4 điểm phải đạt"
    da_in = capsys.readouterr().out
    for dong in ("Số điểm    : 4", "y = 9/10 + (9/10)·x1", "SSE        : 7/10", "= 0 ĐÚNG"):
        assert dong in da_in, f"main: thiếu dòng `{dong}`"


# 24) File hỏng bị báo lỗi, nhưng file sau nó vẫn được giải
def test_main_file_hong_khong_lam_dung(tmp_path, capsys):
    hong, tot = tmp_path / "hong.csv", tmp_path / "tot.csv"
    tot.write_text("x1,x2,y\n0,0,1\n1,0,3\n0,1,-2\n2,3,-4\n5,1,8\n", encoding="utf-8")
    for noi_dung in ("x,y\n1,abc\n", "x,y\n1,2,3\n", "x,y\n1,1/0\n", "x,y\n", ""):
        hong.write_text(noi_dung, encoding="utf-8")
        chua_dat = main.chay([hong, tot])
        assert "hong.csv" in chua_dat, f"main: không báo lỗi với file {noi_dung!r}"
        assert "tot.csv" not in chua_dat and "[1, 2, -3]" in capsys.readouterr().out, "main: file sau phải được giải"


def test_main_csv_o_qua_dai(tmp_path, capsys):
    hong, tot = tmp_path / "hong.csv", tmp_path / "tot.csv"
    hong.write_text("x,y\n1,123456789\n", encoding="utf-8")
    tot.write_text(main.VI_DU_4_DIEM, encoding="utf-8")
    gioi_han_cu = csv.field_size_limit(8)
    try:
        assert main.chay([hong, tot]) == ["hong.csv"]
    finally:
        csv.field_size_limit(gioi_han_cu)
    assert "[9/10, 9/10]" in capsys.readouterr().out


def _chay_main(thu_muc, *cac_tep):
    """Chạy main() ở tiến trình riêng như người dùng, chỉ khác là file cho Z3 và Lean ghi vào thư mục tạm."""
    lenh = "import sys; from hoi_quy_chinh_xac import main; main.THU_MUC = sys.argv.pop(1); main.main()"
    return subprocess.run([sys.executable, "-c", lenh, str(thu_muc), *map(str, cac_tep)],
                          capture_output=True, encoding="utf-8", timeout=30, cwd=f"{main.THU_MUC}/..")


def test_main_in_duoc_khi_dau_ra_khong_phai_utf8(tmp_path, monkeypatch):
    monkeypatch.setenv("PYTHONIOENCODING", "cp1252")
    tep = tmp_path / "bon_diem.csv"
    tep.write_text(main.VI_DU_4_DIEM, encoding="utf-8")
    kq = _chay_main(tmp_path, tep)
    assert kq.returncode == 0, kq.stderr
    assert "KẾT LUẬN: mọi phần đã chạy đều đạt" in kq.stdout.splitlines()
    assert (tmp_path / "chung_minh" / "bon_diem.smt2").is_file(), "main phải ghi file cho Z3 mà không cần thêm lệnh nào"


def test_main_csv_thieu_ngoac_kep(tmp_path):
    hong, tot = tmp_path / "hong.csv", tmp_path / "tot.csv"
    hong.write_text('x,y\n0,1\n1,"2\n', encoding="utf-8")
    tot.write_text(main.VI_DU_4_DIEM, encoding="utf-8")
    kq = _chay_main(tmp_path, hong, tot)
    assert kq.returncode == 1 and "hong.csv" in kq.stderr and "tot.csv" not in kq.stderr
    assert "[9/10, 9/10]" in kq.stdout and "Traceback" not in kq.stderr


def test_main_loi_dinh_dang_khong_in_do_nghiem(tmp_path, capsys, monkeypatch):
    def so_qua_dai(w):
        raise ValueError("Số quá dài")

    tep = tmp_path / "a.csv"
    tep.write_text(main.VI_DU_4_DIEM, encoding="utf-8")
    monkeypatch.setattr(main, "mo_ta_mo_hinh", so_qua_dai)
    assert main.chay_mot_tep(tep) is False
    da_in = capsys.readouterr().out
    assert "Số quá dài" in da_in and "Nghiệm w" not in da_in


# 25) Bộ thiếu hạng không phải lỗi, nhưng không được in nghiệm
def test_main_thieu_hang(tmp_path, capsys):
    tep = tmp_path / "trung_cot.csv"
    tep.write_text("x,y\n1,2\n1,4\n", encoding="utf-8")
    assert main.chay_mot_tep(tep) is True, "main: thiếu hạng không phải lỗi"
    da_in = capsys.readouterr().out
    assert "Thiếu hạng" in da_in and "Nghiệm w" not in da_in, "main: thiếu hạng thì không in nghiệm"


# 26) Nghiệm không qua kiểm chứng thì main phải báo chưa đạt
def test_main_bao_khi_kiem_chung_sai(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "kiem_chung", lambda rows, w: False)
    tep = tmp_path / "bon_diem.csv"
    tep.write_text(main.VI_DU_4_DIEM, encoding="utf-8")
    assert main.chay_mot_tep(tep, tmp_path / "chung_minh") is False, "main: kiểm chứng sai mà vẫn báo đạt"
    assert not (tmp_path / "chung_minh").exists(), "main: nghiệm sai thì không có gì để đưa cho Z3 và Lean"


# 27) Mỗi bộ có thêm một bài toán cho Z3 và một chứng minh cho Lean
def test_main_ghi_file_cho_z3_va_lean(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(main, "THU_MUC", str(tmp_path))
    bon_diem, trung_cot = tmp_path / "bon_diem.csv", tmp_path / "trung_cot.csv"
    bon_diem.write_text(main.VI_DU_4_DIEM, encoding="utf-8")
    trung_cot.write_text("x,y\n1,2\n1,4\n", encoding="utf-8")
    assert main.chay([bon_diem, trung_cot], tmp_path / "chung_minh") == []
    ghi = sorted((tmp_path / "chung_minh").iterdir())
    assert [t.name for t in ghi] == ["bon_diem.lean", "bon_diem.smt2"], "bộ thiếu hạng không có nghiệm duy nhất để chứng minh"
    w = hoi_quy(BON_DIEM)
    assert ghi[0].read_bytes().decode("utf-8") == sinh_lean(BON_DIEM, w)
    assert ghi[1].read_bytes().decode("utf-8") == smt.sinh_smt2(BON_DIEM, w)
    assert "bon_diem.smt2" in capsys.readouterr().out
    assert main.chay([bon_diem]) == [] and "bon_diem.smt2" not in capsys.readouterr().out, "chỉ ghi khi được yêu cầu"


def test_main_hai_tep_trung_ten_khong_ghi_de_nhau(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "kiem_quy_tac_du_an", lambda: True)
    tep = []
    for thu_muc, ten, y in (("a", "so.csv", 101), ("b", "So.csv", 202), ("c", "so_2.csv", 303), ("d", "so.csv", 404)):
        (tmp_path / thu_muc).mkdir()
        tep.append(tmp_path / thu_muc / ten)
        tep[-1].write_text(f"x,y\n0,{y}\n1,2\n2,5\n", encoding="utf-8")
    assert main.chay(tep, tmp_path / "ra") == []
    cac_file = sorted((tmp_path / "ra").glob("*.smt2"))
    ten_thuong = [p.name.lower() for p in cac_file]
    assert len(cac_file) == 4 and all(ten_thuong.count(ten) == 1 for ten in ten_thuong)   # Windows và macOS không phân biệt hoa thường
    assert sorted(re.search(r"binh_phuong \(- .* (\d+)\)\)", p.read_text(encoding="utf-8"))[1] for p in cac_file) == ["101", "202", "303", "404"]


def test_main_khong_ghi_duoc_file_thi_chi_bao(tmp_path, capsys):
    """Nghiệm vẫn đúng dù thư mục không cho ghi, nên không được tính là chưa đạt."""
    tep, cho_ghi = tmp_path / "bon_diem.csv", tmp_path / "chung_minh"
    tep.write_text(main.VI_DU_4_DIEM, encoding="utf-8")
    cho_ghi.write_text("đây là file chứ không phải thư mục", encoding="utf-8")
    assert main.chay_mot_tep(tep, cho_ghi) is True
    da_in = capsys.readouterr().out
    assert "[9/10, 9/10]" in da_in and "không ghi được" in da_in
    tep.write_text(f"x,y\n1/1{'0' * 3000},1\n1,2\n2,3\n", encoding="utf-8")
    assert main.chay_mot_tep(tep, tmp_path / "moi") is True and not (tmp_path / "moi").exists()
    assert "có số quá dài" in capsys.readouterr().out, "Python không viết số nguyên dài hơn 4.300 chữ số"


# ---------- M6: đối chiếu số học và chuẩn hóa ----------

def test_float_giai_doc_lap_tren_bon_diem():
    w = hoi_quy(BON_DIEM)
    wf = hoi_quy_float(BON_DIEM)
    assert all(isinstance(v, float) for v in wf)
    # Ép nghiệm chính xác sang float ở cuối sẽ không cho kết quả này.
    assert wf != list(map(float, w))
    lech, du_doan, sse = do_lech(BON_DIEM, w, wf)
    assert 0 < max(lech) < F(1, 10**12)
    assert 0 < du_doan < F(1, 10**12)
    assert sse > 0 and kiem_chung(BON_DIEM, wf) is False


def test_do_lech_khong_lam_tron_mat_sai_so():
    # Cùng in là 0.1, nhưng giá trị nhị phân của float lớn hơn 1/10 đúng 1 / (5·2^55).
    q = F(1, 10)
    d = F(1, 5 * 2**55)
    assert do_lech([[q]], [q], [0.1]) == ([d], d, d**2)
    assert do_lech([[q]], [0.1], [q]) == ([d], d, d**2)


def test_chuan_hoa_nhieu_bien_co_moc_khac_khong():
    # y = 1 + 2·x1 − 3·x2. Mỗi biến có mốc và khoảng riêng.
    rows = [[-2, F(1, 2), F(-9, 2)], [4, F(1, 2), F(15, 2)], [-2, 2, -9], [4, 2, 3], [-1, 1, -4]]
    z, moc, khoang = chuan_hoa(rows)
    assert moc == [-2, F(1, 2)] and khoang == [6, F(3, 2)]
    assert z[-1] == [F(1, 6), F(1, 3), -4]
    assert [hang[-1] for hang in z] == [hang[-1] for hang in rows]
    w = ve_thang_goc(hoi_quy(z), moc, khoang)
    assert all(isinstance(v, F) for v in w)
    assert w == hoi_quy(rows) == [1, 2, -3]
    assert max(abs(a - b) for a, b in zip(hoi_quy_float(rows), w, strict=True)) < 1e-14
    assert kiem_chung(rows, w) is True


def test_chuan_hoa_bon_diem_phan_so_trung_float_lech():
    z, moc, khoang = chuan_hoa(BON_DIEM)
    w = ve_thang_goc(hoi_quy(z), moc, khoang)
    assert w == hoi_quy(BON_DIEM) == [F(9, 10), F(9, 10)]
    assert do_lech(BON_DIEM, w, hoi_quy(BON_DIEM)) == ([0, 0], 0, 0)
    zf, mf, sf = chuan_hoa(BON_DIEM, float)
    wf = ve_thang_goc(hoi_quy_float(zf), mf, sf)
    lech, du_doan, sse = do_lech(BON_DIEM, hoi_quy_float(BON_DIEM), wf)
    assert max(lech) > 0 and du_doan > 0 and sse > 0


def test_chuan_hoa_float_co_the_trung():
    rows = [[-1, -1], [1, 3]]
    z, moc, khoang = chuan_hoa(rows, float)
    w = ve_thang_goc(hoi_quy_float(z), moc, khoang)
    assert w == hoi_quy_float(rows) == [1.0, 2.0]
    assert do_lech(rows, w, hoi_quy(rows)) == ([0, 0], 0, 0)


def test_chuan_hoa_float_mat_phan_biet_giua_cac_diem():
    # Sau khi dịch x, cả bốn giá trị đều thành cùng một số khi đổi sang float.
    rows = [[2**58 + x, y] for x, y in BON_DIEM]
    z, moc, khoang = chuan_hoa(rows)
    assert ve_thang_goc(hoi_quy(z), moc, khoang) == hoi_quy(rows)
    assert isinstance(bat_loi(chuan_hoa, rows, float), ValueError)
    assert isinstance(bat_loi(hoi_quy_float, rows), ArithmeticError)


def test_float_bao_tran_khi_binh_phuong_x():
    rows = [[-10**155, 1], [10**155, 2]]
    assert isinstance(bat_loi(hoi_quy_float, rows), ValueError)


def test_float_bao_tran_khi_so_qua_lon():
    for giai_float in (hoi_quy_float, ch._float_chuan_hoa):
        loi = bat_loi(giai_float, [[F(10**400), F(1)], [F(1), F(2)]])
        assert isinstance(loi, ValueError) and "Tràn số" in str(loi)


def test_doi_chieu_csv_tiep_tuc_sau_tep_hong(tmp_path, monkeypatch):
    monkeypatch.setenv("PYTHONIOENCODING", "cp1252")
    hong, thieu, tot = tmp_path / "hong.csv", tmp_path / "thieu.csv", tmp_path / "tot.csv"
    hong.write_text("x,y\n0,1/0\n", encoding="utf-8")
    thieu.write_text("x,y\n1,2\n1,4\n", encoding="utf-8")
    tot.write_text(main.VI_DU_4_DIEM, encoding="utf-8")
    for ten in ("doi_chieu_float", "doi_chieu_chuan_hoa"):
        kq = subprocess.run(
            [sys.executable, "-m", f"hoi_quy_chinh_xac.{ten}", str(hong), str(thieu), str(tot)],
            capture_output=True, encoding="utf-8", timeout=30, cwd=f"{main.THU_MUC}/..")
        assert kq.returncode == 1 and "hong.csv" in kq.stderr and "Traceback" not in kq.stderr
        assert "Thiếu hạng" in kq.stdout and "tot.csv" in kq.stdout
        assert "Fraction" in kq.stdout and "float" in kq.stdout and "9/10" in kq.stdout
        assert "Độ lệch SSE" in kq.stdout


def test_m6_chay_ba_tep_loi_roi_tep_tot(tmp_path, monkeypatch, capsys):
    rong = tmp_path / "chi_tieu_de.csv"
    hong = tmp_path / "thieu_ngoac.csv"
    thieu = tmp_path / "khong_ton_tai.csv"
    tot = tmp_path / "bon_diem.csv"
    rong.write_text("x,y\n", encoding="utf-8")
    hong.write_text('x,y\n0,"1\n', encoding="utf-8")
    tot.write_text(main.VI_DU_4_DIEM, encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["m6", str(rong), str(hong), str(thieu), str(tot)])
    for ham in (dc.doi_chieu_float, ch.doi_chieu_chuan_hoa):
        assert dc.chay(ham) == 1
        out, err = capsys.readouterr()
        assert all(tep.name in err for tep in (rong, hong, thieu))
        assert tot.name not in err and "w0 = 9/10" in out
    assert "z1 = (x1 − (0)) / (3)" in out


def test_fsum_giu_don_vi_khi_triet_tieu_hai_cap_so_lon():
    # Với float, sum() làm mất số 1 ở giữa dãy trên cả Python 3.11, 3.12 và 3.13.
    day = [10**100, 10**50, 1, -10**100, -10**50]
    assert hoi_quy_float([[x] for x in day]) == [0.2]
    w = ve_thang_goc([0.0] + [1.0] * 5, list(map(float, day)), [1.0] * 5)
    assert w == [-1.0] + [1.0] * 5


def test_in_nghiem_sse_va_kiem_chung(capsys):
    dc.doi_chieu_float(BON_DIEM)
    bao_cao = capsys.readouterr().out
    moc, tho = bao_cao.split("float thô")
    assert "w0 = 9/10" in moc and "w1 = 9/10" in moc
    assert "SSE = 7/10" in moc and "kiem_chung = True" in moc
    assert "SSE ≈ 0.7" in tho and "kiem_chung = False" in tho
    assert "3.552714e-16" in tho and "1.998401e-16" in tho and "2.120064e-31" in tho


def test_float_mat_chot_van_in_nghiem_chinh_xac_va_thu_chuan_hoa(capsys):
    rows = [[10**9 + x, y] for x, y in BON_DIEM]
    for ham in (dc.doi_chieu_float, ch.doi_chieu_chuan_hoa):
        ham(rows)
        bao_cao = capsys.readouterr().out
        assert "w0 = -8999999991/10" in bao_cao and "w1 = 9/10" in bao_cao
        assert "SSE = 7/10" in bao_cao and "kiem_chung = True" in bao_cao
        assert "float thô không giải được" in bao_cao and "chốt bằng 0" in bao_cao
    assert "float sau chuẩn hóa so với Fraction" in bao_cao
    assert "0.8999999999999999" in bao_cao


def test_bac_ba_theo_nam_lay_fraction_lam_moc(capsys):
    rows = dc.vi_du_bac_ba()
    assert [r[:3] for r in rows] == [[x, x**2, x**3] for x in range(2000, 2026)]
    w = hoi_quy(rows)
    assert w == [
        F(133784093447, 37700), F(-828323102899, 156078000),
        F(8975281, 3393000), F(-22861, 52026000),
    ]
    assert kiem_chung(rows, w) is True
    assert main.tong_binh_phuong_sai_so(rows, w) == F(36894913039, 1560780000)
    z, m, s = chuan_hoa(rows)
    assert ve_thang_goc(hoi_quy(z), m, s) == w
    tho = hoi_quy_float(rows)
    zf, mf, sf = chuan_hoa(rows, float)
    sau = ve_thang_goc(hoi_quy_float(zf), mf, sf)
    assert tho[0] == 2258630.592618644 and sau[0] == 3549066.949726185
    for he_so, sse in ((tho, 23.70914), (sau, 23.63877)):
        assert kiem_chung(rows, he_so) is False
        sse_do = main.tong_binh_phuong_sai_so(rows, list(map(F, he_so)))
        assert round(float(sse_do), 5) == sse
    ch.doi_chieu_chuan_hoa(rows)
    bao_cao = capsys.readouterr().out
    moc, ket_qua = bao_cao.split("float thô so với Fraction")
    truoc, sau_in = ket_qua.split("float sau chuẩn hóa so với Fraction")
    assert "w0 = 133784093447/37700" in moc and "Fraction trùng tuyệt đối" in moc
    assert moc.count("SSE = 36894913039/1560780000") == 2
    assert "2258630.592618644" in truoc and "36.35239%" in truoc
    assert "3549066.949726185" in sau_in and "0.01175817%" in sau_in
    assert bao_cao.count("kiem_chung = False") == 2
    assert "SSE ≈ 23.7091395028767" in truoc and "SSE ≈ 23.6387659058235" in sau_in


def test_tong_float_on_dinh_khi_cac_so_lon_triet_tieu():
    assert hoi_quy_float([[10**16], [1], [-10**16]]) == [1 / 3]
    # Nếu cộng lần lượt bằng float, 10**16 + 1 sẽ mất phần đơn vị.
    w = ve_thang_goc([2.0, 1.0, 1.0, 1.0], [1e16, 1.0, -1e16], [1.0] * 3)
    assert w == [1.0] * 4
    q = F(1, 3)
    wq = ve_thang_goc([F(1), q, q, q], [F(10**16), F(1), F(-10**16)], [F(1)] * 3)
    assert wq == [2 * q, q, q, q] and all(isinstance(x, F) for x in wq)


def test_do_lech_co_dau_va_sse_cua_hai_nghiem_bat_ky(capsys):
    rows = [[0, 0, 1], [2, -1, 3], [-4, 2, -6]]
    a, b = [1, -2, 3], [-2, 0, 2]
    # Chênh dự đoán lần lượt là 3, −2, 13. Hai SSE là 522 và 122.
    assert do_lech(rows, a, b) == do_lech(rows, b, a) == ([3, 2, 1], 13, 400)
    dc.in_doi_chieu(rows, a, b, "a", "b")
    out = " ".join(capsys.readouterr().out.split())
    assert "w1 0 2 100%" in out and "w2 2 1 33.33333%" in out
    assert "Độ lệch hệ số lớn nhất = 3" in out
    assert "Độ lệch dự đoán lớn nhất = 13" in out
    assert "SSE = 122" in out and "Độ lệch SSE = 400" in out


def test_m6_bao_loi_du_lieu_rong_va_lech_kich_thuoc():
    for ham in (hoi_quy_float, chuan_hoa):
        for rows in ([], [[]], [[1, 2], [3]]):
            assert isinstance(bat_loi(ham, rows), ValueError)
    loi = bat_loi(do_lech, [[1]], [1], [1, 2])
    assert isinstance(loi, ValueError) and "số hệ số khác nhau (1 và 2)" in str(loi)
    assert isinstance(bat_loi(ve_thang_goc, [1, 2, 3], [0], [1]), ValueError)
    assert isinstance(bat_loi(ve_thang_goc, [1, 2], [0, 0], [1]), ValueError)


def test_float_tran_khi_giai_he_huu_han():
    x = F(1, 10**155)
    loi = bat_loi(hoi_quy_float, [[x, 10**160], [-x, -10**160]])
    assert isinstance(loi, ValueError) and "không hữu hạn" in str(loi)


def test_bang_phan_so_dai_va_moc_bang_khong(capsys):
    # Hệ số chặn tính từ 16 hàng của bộ Longley (NIST).
    w0 = F(-267491149823516058141417862802546460750331, 76815417202508693645864603991495952)
    assert dc.so_gon(w0) == "≈-3482258.63459582"
    # Hệ số chặn bằng 0 nên không có sai số tương đối cho w0.
    q = F(1, 10**400)
    ch.doi_chieu_chuan_hoa([[0, 0], [1, q]])
    out = capsys.readouterr().out
    assert "không xác định" in out and "≈1e-400" in out
    assert "1e-800" in out and "kiem_chung = False" in out
    assert max(map(len, out.splitlines())) <= 80
    assert str(q) not in out


def test_float_tran_khi_doi_ve_thang_goc(capsys):
    # Hệ số góc bằng 1 khi chuẩn hóa, nhưng bằng 10**310 trên thang gốc.
    ch.doi_chieu_chuan_hoa([[0, 0], [F(1, 10**310), 1]])
    out = capsys.readouterr().out
    assert "w1 ≈ " in out and "Fraction trùng tuyệt đối" in out
    assert "float sau chuẩn hóa không giải được" in out and "không hữu hạn sau quy đổi" in out


def test_chuan_hoa_bat_nghiem_fraction_sai(monkeypatch):
    monkeypatch.setattr(ch, "ve_thang_goc", lambda w, moc, khoang: [F(0), F(0)])
    loi = bat_loi(ch.doi_chieu_chuan_hoa, BON_DIEM)
    assert isinstance(loi, ValueError) and "không trùng" in str(loi)


def test_chuan_hoa_that_bai_khi_float_khong_phan_biet_duoc_x(capsys):
    rows = [[2**58 + x, y] for x, y in BON_DIEM]
    ch.doi_chieu_chuan_hoa(rows)
    out = capsys.readouterr().out
    assert "Fraction trùng tuyệt đối" in out
    assert "float thô không giải được" in out
    assert "float sau chuẩn hóa không giải được" in out and "khoảng biến thiên bằng 0" in out


def test_m6_chon_vi_du_va_doc_csv_theo_thu_tu(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["doi_chieu_float.py"])
    monkeypatch.setattr(dc, "THU_MUC", str(tmp_path))
    assert dc.chay(dc.doi_chieu_float) == 0
    out = capsys.readouterr().out
    assert "vi_du_4_diem.csv" in out and "bac_3_theo_nam.csv" in out and "x_lon.csv" in out
    assert "w0 = 133784093447/37700" in out and "w0 = -8999999991/10" in out
    assert "float thô không giải được" in out and max(map(len, out.splitlines())) <= 80
    thu_muc = tmp_path / "du_lieu"
    thu_muc.mkdir()
    (thu_muc / "b.csv").write_text("x,y\n1,2\n1,4\n", encoding="utf-8")
    (thu_muc / "a.csv").write_text("x,y\n-1,-1\n1,3\n", encoding="utf-8")
    assert dc.chay(ch.doi_chieu_chuan_hoa) == 0
    out = capsys.readouterr().out
    assert out.index("vi_du_4_diem.csv") < out.index("bac_3_theo_nam.csv") < out.index("x_lon.csv")
    assert out.index("x_lon.csv") < out.index("a.csv") < out.index("b.csv")
    a, b = out.split("Bộ dữ liệu: a.csv")[1].split("Bộ dữ liệu: b.csv")
    assert a.count("kiem_chung = True") == 4 and "Thiếu hạng" in b
    assert "SSE = 0" in a and "kiem_chung = False" not in a


# ---------- M8: sinh SMT-LIB và kiểm tra bằng Z3 ----------

def test_smt2_cach_viet_so():
    assert smt.so_smt2(0) == "0"
    assert smt.so_smt2(F(18, 20)) == "(/ 9 10)"
    assert smt.so_smt2(-3) == "(- 3)"
    assert smt.so_smt2("-4/3") == "(- (/ 4 3))"
    # Giữ giá trị nhị phân của float, không chuyển qua chuỗi thập phân.
    assert smt.so_smt2(0.1) == "(/ 3602879701896397 36028797018963968)"


def test_smt2_cau_hoi_va_do_dai_nghiem():
    van_ban = smt.sinh_smt2(BON_DIEM, hoi_quy(BON_DIEM))
    assert van_ban.count("(check-sat)") == 1 and van_ban.endswith("(check-sat)\n")
    assert "(assert (or (distinct v0 (/ 9 10)) (distinct v1 (/ 9 10))))" in van_ban
    assert "(assert (<= (sse v0 v1) (sse (/ 9 10) (/ 9 10))))" in van_ban
    for w in ([], [1], [1, 2, 3]):
        assert isinstance(bat_loi(smt.sinh_smt2, BON_DIEM, w), AssertionError)


def test_smt2_tep_va_bao_cao_khop_nhau(tmp_path):
    tep = smt.THU_MUC_Z3 / "toi_uu.smt2"
    van_ban = smt.sinh_smt2(BON_DIEM, hoi_quy(BON_DIEM))
    assert tep.read_text(encoding="utf-8") == van_ban
    ma = hashlib.sha256(van_ban.encode("utf-8")).hexdigest()
    crlf = tmp_path / "crlf.smt2"
    crlf.write_bytes(van_ban.replace("\n", "\r\n").encode("utf-8"))
    assert smt.ma_sha256(crlf) == smt.ma_sha256(tep) == ma
    dong = (smt.THU_MUC_Z3 / "ket_qua.txt").read_text(encoding="utf-8").splitlines()
    assert len(dong) == 5
    assert dong[:2] == ["File: toi_uu.smt2", f"SHA-256: {ma}"]
    assert re.match(r"Z3: \d+\.\d+", dong[2])
    assert re.fullmatch(r"Ngày chạy: \d{4}-\d{2}-\d{2}", dong[3])
    assert dong[4] == "Trả lời: unsat"


def _hoi_z3(rows, w):
    try:
        tra_loi, phien_ban = smt.chay_z3(smt.sinh_smt2(rows, w))
    except OSError as loi:   # chưa cài, hoặc máy không cho chạy
        raise unittest.SkipTest(f"Không chạy được z3: {loi}") from None
    assert re.search(r"\d+\.\d+", phien_ban)
    return tra_loi


def test_z3_bon_diem_unsat():
    assert _hoi_z3(BON_DIEM, hoi_quy(BON_DIEM)) == "unsat"


def test_z3_nhieu_bien_am_va_phan_so_unsat():
    rows = [[-1, 0, F(-10, 3)], [0, F(1, 3), F(-7, 3)], [0, -1, F(5, 3)], [F(1, 2), -2, F(17, 3)]]
    assert _hoi_z3(rows, [F(-4, 3), 2, -3]) == "unsat"


def test_z3_chi_co_he_so_chan_unsat():
    assert _hoi_z3([[-1], [2], [3]], [F(4, 3)]) == "unsat"


def test_z3_nghiem_sai_sat():
    assert _hoi_z3(BON_DIEM, [1, 1]) == "sat"


def test_z3_lech_mot_phan_muoi_mu_ba_muoi_sat():
    w = hoi_quy(BON_DIEM)
    w[1] += F(1, 10**30)
    assert _hoi_z3(BON_DIEM, w) == "sat"


def test_z3_nghiem_float_sat():
    assert _hoi_z3(BON_DIEM, hoi_quy_float(BON_DIEM)) == "sat"


def test_z3_toi_uu_khong_duy_nhat_sat():
    # x2 = 2*x1. Hai nghiệm khác nhau đều cho SSE bằng 0.
    rows = [[0, 0, 1], [1, 2, 3], [2, 4, 5]]
    w = [1, 2, 0]
    assert kiem_chung(rows, w) and kiem_chung(rows, [1, 0, 1])
    assert _hoi_z3(rows, w) == "sat"


def test_z3_tu_dung_khi_het_gio(monkeypatch):
    """Z3 phải tự dừng, để đóng cửa sổ giữa chừng thì không còn z3 chạy ngầm. Lúc đó nó in timeout và thoát mã 0."""
    lenh = []

    def chay(tham_so, **_):
        lenh.append(tham_so)
        return subprocess.CompletedProcess(tham_so, 0, ["timeout\n", "Z3 version 4.13.3 - 64 bit\n"]["-version" in tham_so], "")

    monkeypatch.setattr(smt.subprocess, "run", chay)
    loi = bat_loi(smt.chay_z3, "(check-sat)", 7)
    assert isinstance(loi, subprocess.TimeoutExpired) and "-T:7" in lenh[1]


def test_smt2_chay_duoc_trong_thu_muc_co_dau(tmp_path, monkeypatch, capsys):
    """Z3 trên Windows không mở được file nằm trong thư mục có dấu, như thư mục mang tên người dùng."""
    monkeypatch.setattr(smt, "THU_MUC_Z3", tmp_path / "Nguyễn Ngọc Duy")
    ma = smt.main()
    da_in = capsys.readouterr()
    any(cau in da_in.out for cau in ("không tìm thấy", "không cho chạy")) and _bo_qua("Không chạy được z3")
    assert ma == 0, da_in


def test_smt2_chua_kiem_giu_nguyen_ket_qua(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(smt, "THU_MUC_Z3", tmp_path)
    tep = tmp_path / "ket_qua.txt"
    tep.write_bytes(b"ket qua cu\r\n")

    def khong_chay_duoc(noi_dung):
        raise loi

    monkeypatch.setattr(smt, "chay_z3", khong_chay_duoc)
    for loi in (FileNotFoundError("z3"), PermissionError("z3"), subprocess.TimeoutExpired("z3", 60)):
        assert smt.main() == 1
        assert "chưa kiểm" in capsys.readouterr().out
        assert tep.read_bytes() == b"ket qua cu\r\n"
        assert (tmp_path / "toi_uu.smt2").is_file()


def test_smt2_ghi_dung_cau_tra_loi_va_ma_thoat(tmp_path, monkeypatch):
    monkeypatch.setattr(smt, "THU_MUC_Z3", tmp_path)
    for tra_loi, ma_thoat in (("sat", 1), ("unknown", 1), ("unsat", 0)):
        monkeypatch.setattr(smt, "chay_z3", lambda noi_dung: (tra_loi, "Z3 version 1.2.3"))
        assert smt.main() == ma_thoat
        bai_toan = (tmp_path / "toi_uu.smt2").read_bytes()
        bao_cao = (tmp_path / "ket_qua.txt").read_bytes()
        assert b"\r" not in bai_toan + bao_cao
        dong = bao_cao.decode("utf-8").splitlines()
        assert len(dong) == 5 and dong[1] == "SHA-256: " + hashlib.sha256(bai_toan).hexdigest()
        assert dong[2] == "Z3: 1.2.3" and dong[4] == f"Trả lời: {tra_loi}"


# ---------- M10: chuyển đổi và đối chiếu NIST ----------

def test_main_chay_vi_du_truoc_csv(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(main, "THU_MUC", str(tmp_path))
    thu_muc = tmp_path / "du_lieu"
    thu_muc.mkdir()
    for ten in ("b.csv", "a.csv"):
        (thu_muc / ten).write_text(main.VI_DU_4_DIEM, encoding="utf-8")
    assert main.chay() == []
    out = capsys.readouterr().out
    assert out.index("vi_du_4_diem.csv") < out.index("a.csv") < out.index("b.csv")
    assert out.count("Bộ dữ liệu:") == 3 and "chưa có file" not in out
    assert main.chay([thu_muc / "b.csv"]) == []
    out = capsys.readouterr().out
    assert "b.csv" in out and "vi_du_4_diem.csv" not in out and "a.csv" not in out


def test_main_rut_gon_nghiem_cong_thuc_va_sse(capsys):
    q = F(1, 10**600)
    assert main.giai_va_kiem_chung([[0, q], [1, 3 * q], [2, 4 * q]])
    out = capsys.readouterr().out
    assert "[≈1.16666666666667e-600, ≈1.5e-600]" in out
    assert "y ≈ 1.16666666666667e-600 + (1.5e-600)·x1" in out
    assert "SSE        : ≈1.66666666666667e-1201" in out
    assert "ĐÚNG" in out and max(map(len, out.splitlines())) < 100


def test_doi_nist_giu_chuoi_va_dua_y_xuong_cuoi(tmp_path):
    goc, csv_moi = tmp_path / "mau.dat", tmp_path / "mau.csv"
    du_lieu = (b"Data   (lines 4 to 5)\r\nGhi chu\r\nY X1 X2\r\n"
               b" +02.30   1.000  -04.50E-2\r\n 9.1e+2  01  .7000\r\nHet\r\n")
    goc.write_bytes(du_lieu)
    assert nist.doi_tep(goc, csv_moi, 1, hashlib.sha256(du_lieu).hexdigest()) == 2
    assert csv_moi.read_text(encoding="utf-8").splitlines() == [
        "x1,x2,y", "1.000,-04.50E-2,+02.30", "01,.7000,9.1e+2",
    ]
    assert goc.read_bytes() == du_lieu


def test_doi_nist_khai_trien_phan_so_chinh_xac(tmp_path):
    goc, csv_moi = tmp_path / "da_thuc.dat", tmp_path / "da_thuc.csv"
    du_lieu = b"Data (lines 2 to 2)\n7.500 -0.100\n"
    goc.write_bytes(du_lieu)
    nist.doi_tep(goc, csv_moi, 10, hashlib.sha256(du_lieu).hexdigest())
    tieu_de, hang = csv_moi.read_text(encoding="utf-8").splitlines()
    assert tieu_de == "x1,x2,x3,x4,x5,x6,x7,x8,x9,x10,y"
    assert hang.split(",") == ["-0.100"] + [str(F(-1, 10) ** k) for k in range(2, 11)] + ["7.500"]


def test_doi_nist_tu_choi_sai_ma_va_thieu_dong(tmp_path):
    goc, csv_moi = tmp_path / "mau.dat", tmp_path / "mau.csv"
    day_du = b"Data (lines 2 to 3)\r\n2 3\r\n5 7\r\n"
    goc.write_bytes(day_du)
    ma_khac = hashlib.sha256(day_du.replace(b"\r\n", b"\n")).hexdigest()
    loi = bat_loi(nist.doi_tep, goc, csv_moi, 1, ma_khac)
    assert isinstance(loi, ValueError) and "SHA-256" in str(loi)
    assert not csv_moi.exists()
    csv_moi.write_bytes(b"giu nguyen")
    for mau in (b"Data (lines 2 to 3)\n2 3\n", b"Data (lines 2 to 3)\n2 3\n\n", b"Khong co moc\n"):
        goc.write_bytes(mau)
        loi = bat_loi(nist.doi_tep, goc, csv_moi, 1, hashlib.sha256(mau).hexdigest())
        assert isinstance(loi, ValueError) and csv_moi.read_bytes() == b"giu nguyen"


def test_doi_nist_moi_o_phai_la_so(tmp_path):
    goc, dich = tmp_path / "Thu.dat", tmp_path / "thu.csv"
    for hang in ("5 abc", "abc 5", "1 2 abc", "1 2 3 4 abc"):
        goc.write_bytes(f"Data (lines 2 to 2)\n{hang}\n".encode("ascii"))
        ma = hashlib.sha256(goc.read_bytes()).hexdigest()
        loi = bat_loi(nist.doi_tep, goc, dich, 1, ma)
        assert isinstance(loi, ValueError) and "'abc'" in str(loi) and not dich.exists(), hang


def test_doi_nist_tiep_tuc_sau_bo_loi(tmp_path, monkeypatch, capsys):
    goc = tmp_path / "goc"
    goc.mkdir()
    mau = b"Data (lines 2 to 2)\n7 11\n"
    (goc / "Sai.dat").write_bytes(mau)
    (goc / "Tot.dat").write_bytes(mau)
    ma = hashlib.sha256(mau).hexdigest()
    monkeypatch.setattr(nist, "DU_LIEU", tmp_path)
    monkeypatch.setattr(nist, "BO_NIST", [("Thieu", 1, ma), ("Sai", 1, "0" * 64), ("Tot", 1, ma)])
    assert nist.main() == 1
    out, err = capsys.readouterr()
    assert "Thieu" in err and "Sai" in err and "SHA-256" in err and "tot.csv" in out
    assert not (tmp_path / "sai.csv").exists() and doc(tmp_path / "tot.csv") == [[11, 7]]


def test_doi_nist_ma_trong_nguon():
    bang = (nist.DU_LIEU / "NGUON.md").read_text(encoding="utf-8").splitlines()
    assert [(ten, bac) for ten, bac, _ in nist.BO_NIST] == [("Norris", 1), ("Longley", 1), ("Filip", 10)]
    for ten, _, ma in nist.BO_NIST:
        dong = next(filter(lambda d: f"/{ten}.dat)" in d, bang))
        assert re.findall(r"[0-9a-f]{64}", dong) == [ma]


def _kiem_nist(ten, so_diem, so_he_so):
    """Đọc đáp án trực tiếp từ file gốc, làm tròn một lần đến 15 chữ số có nghĩa."""
    tep = nist.DU_LIEU / f"{ten.lower()}.csv"
    try:
        rows = doc(tep)
    except FileNotFoundError:
        raise unittest.SkipTest(f"Chưa có {tep.name}, xem du_lieu/NGUON.md") from None
    assert len(rows) == so_diem
    _, _, ma = next(filter(lambda bo: bo[0] == ten, nist.BO_NIST))
    dong = nist.doc_goc(nist.DU_LIEU / "goc" / f"{ten}.dat", ma)
    muc = "\n".join(nist.trich_muc(dong, "Certified Values"))
    cac_b = re.findall(r"^[ \t]*B(\d+)[ \t]+(\S+)", muc, re.MULTILINE)
    assert [int(i) for i, _ in cac_b] == list(range(so_he_so))
    # Cột sau số bậc tự do trên dòng Residual là Sums of Squares.
    sse_nist, = re.findall(r"^[ \t]*Residual[ \t]+\d+[ \t]+(\S+)", muc, re.MULTILINE)
    r2_nist, = re.findall(r"^[ \t]*R-Squared[ \t]+(\S+)", muc, re.MULTILINE)
    w = hoi_quy(rows)
    assert len(w) == so_he_so and kiem_chung(rows, w) is True
    sse = main.tong_binh_phuong_sai_so(rows, w)
    r2 = dg.r2(rows, w)
    with localcontext() as ctx:
        ctx.prec = 15
        for q, (_, gia_tri) in zip(w, cac_b, strict=True):
            assert Decimal(q.numerator) / Decimal(q.denominator) == Decimal(gia_tri)
        assert Decimal(sse.numerator) / Decimal(sse.denominator) == Decimal(sse_nist)
        assert Decimal(r2.numerator) / Decimal(r2.denominator) == Decimal(r2_nist)


def test_nist_norris():
    _kiem_nist("Norris", 36, 2)


def test_nist_longley():
    _kiem_nist("Longley", 16, 7)


def test_nist_filip():
    _kiem_nist("Filip", 82, 11)


# ---------- M12: đánh giá mô hình và chọn bậc ----------

# Tám điểm nằm gần một parabol.
TAM_DIEM = [[0, 1], [1, 2], [2, 5], [3, 9], [4, 17], [5, 27], [6, 36], [7, 50]]
HAI_BIEN = [[1, 2, 3], [2, 1, 5], [4, 3, 4], [5, 7, 9], [6, 5, 8], [8, 6, 13]]


def test_mse_va_r2_theo_vi_du_trong_de_cuong():
    # Đề cương tính sẵn: a = 7/5, b = −1/2, SSE = 21/5, SST = 14, R² = 7/10.
    rows = [[1, 1], [2, 3], [3, 2], [4, 6]]
    w = hoi_quy(rows)
    assert w == [F(-1, 2), F(7, 5)]
    assert dg.mse(rows, w) == F(21, 20) and dg.r2(rows, w) == F(7, 10)
    w = hoi_quy(BON_DIEM)
    assert dg.mse(BON_DIEM, w) == F(7, 40) and dg.r2(BON_DIEM, w) == F(81, 95)


def test_r2_bang_binh_phuong_he_so_tuong_quan():
    # Có hệ số chặn thì R² bằng bình phương hệ số tương quan giữa dự đoán và y. Cách tính này không dùng SSE.
    w = hoi_quy(HAI_BIEN)
    doan = [w[0] + w[1] * a + w[2] * b for a, b, _ in HAI_BIEN]
    y = [F(h[-1]) for h in HAI_BIEN]
    tb_d, tb_y = sum(doan) / len(y), sum(y) / len(y)
    tich = sum((d - tb_d) * (v - tb_y) for d, v in zip(doan, y, strict=True))
    bien_doi = sum((d - tb_d) ** 2 for d in doan) * sum((v - tb_y) ** 2 for v in y)
    assert dg.r2(HAI_BIEN, w) == tich ** 2 / bien_doi


def test_r2_khong_xac_dinh_khi_moi_y_bang_nhau():
    rows = [[1, 5], [2, 5], [4, 5]]
    w = hoi_quy(rows)
    assert dg.mse(rows, w) == 0
    loi = bat_loi(dg.r2, rows, w)
    assert isinstance(loi, ValueError) and "không xác định" in str(loi)


def test_cham_nghiem_float_bang_phan_so():
    # MSE nhỏ nhất là 7/40. Chấm bằng float thì phần dôi ra bị làm tròn mất.
    m = dg.mse(BON_DIEM, hoi_quy_float(BON_DIEM))
    assert isinstance(m, F) and 0 < m - F(7, 40) < F(1, 10**24)
    assert dg.r2(BON_DIEM, hoi_quy_float(BON_DIEM)) < F(81, 95)


def test_chia_tap_theo_so_thu_tu():
    rows = [[i, 10 * i] for i in range(7)]
    hoc, thu = dg.chia_tap(rows, 3, 1)
    assert [h[0] for h in thu] == [1, 4] and [h[0] for h in hoc] == [0, 2, 3, 5, 6]
    assert rows == [[i, 10 * i] for i in range(7)]          # không sửa dữ liệu gốc
    cac_thu = [h[0] for phan in range(3) for h in dg.chia_tap(rows, 3, phan)[1]]
    assert sorted(cac_thu) == list(range(7))                # mỗi điểm vào tập kiểm tra đúng một lần


def test_chia_tap_bao_loi_khi_so_phan_vo_ly():
    for k, phan in ((1, 0), (5, 0), (0, 0), (2, 2), (2, -1)):
        loi = bat_loi(dg.chia_tap, BON_DIEM, k, phan)
        assert isinstance(loi, ValueError) and "phần" in str(loi)


def test_kiem_cheo_tinh_tay():
    # Học (1, 2), (3, 4) được y = 1 + x: sai 0 và 1. Học (0, 1), (2, 2) được y = 1 + x/2: sai −1/2 và −3/2.
    assert dg.mse_kiem_cheo(BON_DIEM, 2) == (F(0) + 1 + F(1, 4) + F(9, 4)) / 4 == F(7, 8)


def test_kiem_cheo_tung_diem_khop_cong_thuc_press():
    # Bỏ từng điểm một thì sai số bằng rᵢ / (1 − hᵢ), với h là đường chéo của X(XᵀX)⁻¹Xᵀ. Không cần giải lại.
    for rows in (HAI_BIEN, dg.them_bac(TAM_DIEM, 3)):
        X = [[F(1), *map(F, h[:-1])] for h in rows]
        XTX = [[sum(h[i] * h[j] for h in X) for j in range(len(X[0]))] for i in range(len(X[0]))]
        w = hoi_quy(rows)
        press = F(0)
        for x, h in zip(X, rows, strict=True):
            don_bay = sum(a * b for a, b in zip(x, giai(XTX, x), strict=True))
            press += ((h[-1] - sum(a * b for a, b in zip(x, w, strict=True))) / (1 - don_bay)) ** 2
        assert dg.mse_kiem_cheo(rows, len(rows)) == press / len(rows)


def test_them_bac():
    assert dg.them_bac([["0.5", 7], [2, 8]], 3) == [[F(1, 2), F(1, 4), F(1, 8), 7], [2, 4, 8, 8]]


def test_lay_x_y_chi_nhan_luy_thua_cua_mot_bien():
    assert dg.lay_x_y(dg.them_bac(TAM_DIEM, 4)) == TAM_DIEM
    assert dg.lay_x_y(TAM_DIEM) == TAM_DIEM
    for rows in (HAI_BIEN, [[3], [4]]):
        assert isinstance(bat_loi(dg.lay_x_y, rows), ValueError)


def test_chon_bac_tam_diem():
    # Bốn số này tính bằng một chương trình khác, không dùng code của nhóm.
    bac, bang = dg.chon_bac(TAM_DIEM, 4, 4)
    assert bac == 2
    assert bang == [
        (F(36989543, 882000), 1), (F(26944913, 32461520), 2),
        (F(255032306021, 111414428944), 3), (F(831760146551, 70512967840), 4),
    ]


def test_chon_bac_hoa_thi_lay_bac_nho():
    rows = [[x, 1 + 2 * x] for x in range(8)]
    bac, bang = dg.chon_bac(rows, 4, 4)
    assert [m for m, _ in bang] == [0, 0, 0, 0] and bac == 1


def test_bac_toi_da_dem_gia_tri_x_khac_nhau():
    # Chia 2 phần: một tập huấn luyện có x = 0, 1, 2, 5, tập kia có 3, 1, "3.0", 1, tức chỉ hai giá trị khác nhau.
    rows = [["3", 1], ["0", 2], ["1", 3], ["1", 5], ["3.0", 4], ["2", 6], ["1", 7], ["5", 9]]
    assert dg.bac_toi_da(rows, 2) == 1
    assert dg.chon_bac(rows, 2, 1)[0] == 1
    for bac_max in (0, 2):
        loi = bat_loi(dg.chon_bac, rows, 2, bac_max)
        assert isinstance(loi, ValueError) and "từ 1 tới 1" in str(loi)


def test_vi_du_cong_dung_cach_tao():
    g = random.Random(2027)
    tao_lai = [[2000 + t, "%.2f" % (50 + 0.8 * t - 0.006 * (t - 12) ** 3 + g.uniform(-2, 2))] for t in range(26)]
    assert dg.vi_du_cong() == tao_lai


def test_float_chon_sai_bac():
    # Dữ liệu sinh từ đa thức bậc 3. Cùng cách chia, chỉ khác phép giải.
    hoc, _ = dg.chia_tap(dg.vi_du_cong(), 5, 4)
    bac, bang = dg.chon_bac(hoc, 5, 8)
    bac_float, bang_float = dg.chon_bac(hoc, 5, 8, dg.cham_float)
    assert bac == 3 and bac_float != 3
    # Bậc 1 thì float còn đúng, bậc 3 thì sai số kiểm chéo của float lớn gấp nhiều lần.
    assert abs(bang_float[0][0] / bang[0][0] - 1) < F(1, 10**6)
    assert bang_float[2][0] > 10 * bang[2][0]


def test_cham_float_coi_khong_giai_duoc_la_vo_han():
    rows = [[10**9 + x, y] for x, y in TAM_DIEM]
    assert dg.cham_float(rows, 4) == math.inf
    assert dg.mse_kiem_cheo(rows, 4) == dg.mse_kiem_cheo(TAM_DIEM, 4)     # dời x không đổi sai số


def _chay_danh_gia(thu_muc, monkeypatch, capsys, *cac_tep):
    monkeypatch.setattr(sys, "argv", ["danh_gia.py", *map(str, cac_tep)])
    monkeypatch.setattr(dc, "THU_MUC", str(thu_muc))
    ma = dc.chay(dg.in_danh_gia, dg.ghi_vi_du_danh_gia)
    kq = capsys.readouterr()
    return ma, kq.out, kq.err


def test_danh_gia_chay_vi_du(tmp_path, monkeypatch, capsys):
    ma, out, _ = _chay_danh_gia(tmp_path, monkeypatch, capsys)
    bon, cong = out.split("Bộ dữ liệu: vi_du_4_diem.csv")[1].split("Bộ dữ liệu: cong_theo_nam.csv")
    assert ma == 0
    assert "  MSE = 7/40\n" in bon and "  R² = 81/95\n" in bon and "Không chọn bậc: cần ít nhất 10 điểm" in bon
    # Bỏ từng điểm: phần dư 1/10, 1/5, 7/10, 2/5 chia cho 3/10, 7/10, 7/10, 3/10, bình phương rồi lấy trung bình.
    assert "  MSE kiểm chéo 4 phần = 655/882\n" in bon
    assert "Để dành 5 điểm làm tập kiểm tra" in cong and "21 điểm còn lại" in cong
    assert "Fraction chọn bậc 3" in cong and "float chọn bậc 3" not in cong
    # Cả hai nghiệm đều được chấm trên tập kiểm tra, để không chỉ khoe phần của nhóm.
    assert re.findall(r"^  (\w+) bậc \d+: (MSE|R²) ", cong, re.MULTILINE) == [
        ("Fraction", "MSE"), ("Fraction", "R²"), ("float", "MSE"), ("float", "R²")]
    assert re.findall(r"^ +(\d+)(?: +[\d.]+){2}$", cong, re.MULTILINE) == [str(b) for b in range(1, 13)]
    huan_luyen, kiem_tra = dg.chia_tap(dg.vi_du_cong(), 5, 4)
    bac_float = int(re.findall(r"float chọn bậc (\d+)", cong)[0])
    for ten, ham, bac in (("Fraction", hoi_quy, 3), ("float", hoi_quy_float, bac_float)):
        diem = dg.mse(dg.them_bac(kiem_tra, bac), ham(dg.them_bac(huan_luyen, bac)))
        assert f"  {ten} bậc {bac}: MSE {main.so_gon(diem).replace('≈', '≈ ')}\n" in cong
    assert max(map(len, out.splitlines())) <= 80
    assert _chay_danh_gia(tmp_path, monkeypatch, capsys) == (ma, out, "")      # chạy lại ra y hệt


def test_danh_gia_tap_kiem_tra_khong_anh_huong_chon_bac(tmp_path, monkeypatch, capsys):
    ket_qua = []
    for ten, them in (("goc.csv", 0), ("sua.csv", 100)):
        rows = [[x, F(y) + them * (i % 5 == 4)] for i, (x, y) in enumerate(dg.vi_du_cong())]
        (tmp_path / ten).write_text("x,y\n" + "".join(f"{x},{y}\n" for x, y in rows), encoding="utf-8")
        _, out, _ = _chay_danh_gia(tmp_path, monkeypatch, capsys, tmp_path / ten)
        ket_qua.append(out[out.index("Để dành"):].split("chấm trên tập kiểm tra:"))
    (truoc, diem), (truoc_sua, diem_sua) = ket_qua
    assert truoc == truoc_sua and diem != diem_sua


def test_danh_gia_can_du_muoi_diem(tmp_path, monkeypatch, capsys):
    for n, du in ((9, False), (10, True)):
        tep = tmp_path / f"{n}.csv"
        tep.write_text("x,y\n" + "".join(f"{x},{x * x % 7}\n" for x in range(n)), encoding="utf-8")
        _, out, _ = _chay_danh_gia(tmp_path, monkeypatch, capsys, tep)
        assert ("Fraction chọn bậc" in out) is du and ("cần ít nhất 10 điểm" in out) is not du


def test_danh_gia_nhieu_bien_va_bo_hong(tmp_path, monkeypatch, capsys):
    (tmp_path / "hai_bien.csv").write_text(
        "a,b,y\n" + "".join(f"{a},{b},{y}\n" for a, b, y in HAI_BIEN), encoding="utf-8")
    (tmp_path / "hong.csv").write_text("x,y\n1,chữ\n", encoding="utf-8")
    (tmp_path / "y_bang_nhau.csv").write_text("x,y\n1,5\n2,5\n4,5\n", encoding="utf-8")
    ma, out, err = _chay_danh_gia(
        tmp_path, monkeypatch, capsys, *(tmp_path / t for t in ("hong.csv", "hai_bien.csv", "y_bang_nhau.csv")))
    assert ma == 1 and "hong.csv" in err
    hai, bang_nhau = out.split("Bộ dữ liệu: hai_bien.csv")[1].split("Bộ dữ liệu: y_bang_nhau.csv")
    assert "MSE kiểm chéo 5 phần" in hai and "Không chọn bậc: các biến không phải luỹ thừa của cùng một x" in hai
    assert "R²: không xác định" in bang_nhau and "MSE = 0" in bang_nhau


def test_danh_gia_khi_float_khong_giai_duoc_bac_nao(tmp_path, monkeypatch, capsys):
    (tmp_path / "x_lon.csv").write_text(
        "x,y\n" + "".join(f"{10**9 + x},{3 * x + x % 2}\n" for x in range(12)), encoding="utf-8")
    ma, out, _ = _chay_danh_gia(tmp_path, monkeypatch, capsys, tmp_path / "x_lon.csv")
    assert ma == 0 and "float không giải được bậc nào" in out and "không giải được\n" in out
    assert "Fraction bậc" in out and "float bậc" not in out


# Gõ `python3 kiem_tra.py` vẫn được: dòng này gọi Pytest chạy chính file này.
__name__ == "__main__" and sys.exit(subprocess.call([sys.executable, "-m", "pytest", __file__]))
