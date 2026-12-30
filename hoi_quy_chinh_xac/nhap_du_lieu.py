"""Đọc file CSV thành các hàng số hữu tỉ (Fraction).

Dòng không trống đầu tiên là tiêu đề (ví dụ: x,y) và xác định số cột.
Mỗi dòng sau là một hàng dữ liệu: x₁, …, xₖ, y (cột cuối là y).
"""
import csv
import re
from fractions import Fraction

# Số mũ từ 1000 trở lên. 1e999999999 có một tỉ chữ số, tính ra thì treo máy.
SO_MU_QUA_LON = re.compile(r"[-+]?[\d.]+e[-+]?0*[1-9]\d{3,}", re.IGNORECASE)


def _bao_loi(thong_bao):
    raise ValueError(thong_bao)


def _bao_loi_so_cot(tep, dong, thuc_te, can):
    raise ValueError(f"{tep}, dòng {dong} có {thuc_te} cột, cần {can} cột theo tiêu đề")


def doc_so(chu):
    """Đổi chữ như 0.1, 1/3, -2, 2.5e-4 thành Fraction đúng tuyệt đối. Không đổi được thì ném ValueError."""
    chu = chu.strip()
    ngan = repr(chu[:30] + "…" * (len(chu) > 30))
    SO_MU_QUA_LON.fullmatch(chu) and _bao_loi(f"số {ngan} có số mũ quá lớn, chỉ nhận tới 999")
    "_" in chu and _bao_loi(f"không đọc được số {ngan}")   # 1_000 thì chỉ Python từ 3.11 mới hiểu
    try:
        return Fraction(chu)
    except ZeroDivisionError:
        raise ValueError(f"phân số {ngan} có mẫu bằng 0") from None
    except ValueError:
        raise ValueError(f"không đọc được số {ngan}") from None


def _la_so(chu):
    try:
        doc_so(chu)
        return True
    except ValueError:
        return False


def _kiem_tieu_de(noi, tieu_de):
    """Dòng đầu toàn số là file thiếu tiêu đề. Cứ bỏ qua nó thì mất một điểm mà không ai biết."""
    tieu_de and all(map(_la_so, tieu_de)) and _bao_loi(f"{noi} toàn số, file thiếu dòng tiêu đề như x,y ở trên cùng")
    len(tieu_de) == 1 and ";" in tieu_de[0] and _bao_loi(
        f"{noi} ngăn cột bằng dấu chấm phẩy, hãy đổi thành dấu phẩy và viết số dạng 0.5")


def _doc_hang(noi, hang):
    """Đổi cả hàng sang Fraction. Ô nào hỏng thì báo kèm số dòng."""
    try:
        return [doc_so(o) for o in hang]
    except ValueError as loi:
        raise ValueError(f"{noi}: {loi}") from None


def doc(tep):
    """Đọc file CSV `tep`, trả list các hàng, mỗi hàng là list Fraction.

    Ví dụ file:
        x,y
        0.1,1/3
        2,-3
    → [[Fraction(1, 10), Fraction(1, 3)], [Fraction(2, 1), Fraction(-3, 1)]]
    """
    ket_qua = []

    try:
        with open(tep, encoding="utf-8-sig", newline="") as f:
            bo_doc = csv.reader(f, strict=True)
            # Lọc một lần cho cả tiêu đề và dữ liệu. line_num vẫn đếm các dòng đã bỏ.
            cac_hang = filter(lambda h: any(o.strip() for o in h), bo_doc)
            tieu_de = next(cac_hang, [])
            _kiem_tieu_de(f"{tep}, dòng {bo_doc.line_num}", tieu_de)
            so_cot = len(tieu_de)
            for hang in cac_hang:
                len(hang) != so_cot and _bao_loi_so_cot(tep, bo_doc.line_num, len(hang), so_cot)
                ket_qua.append(_doc_hang(f"{tep}, dòng {bo_doc.line_num}", hang))
    except UnicodeDecodeError:
        raise ValueError(f"{tep}, không phải file chữ UTF-8, hãy lưu lại dạng CSV UTF-8") from None

    return ket_qua
