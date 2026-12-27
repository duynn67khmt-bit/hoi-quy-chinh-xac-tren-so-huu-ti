"""Kiểm tra một file Python có giữ đúng quy tắc của nhóm không.

Quy tắc: không dùng if/elif/else (kể cả `a if b else c`, `match` và `if`
trong comprehension), không dùng dict/set/frozenset, chỉ dùng thư viện
chuẩn, không dùng JSON và các module gọi mạng (không API).
Riêng hash() được phép dùng.
"""
import ast
import glob
import os
import sys

# Các loại nút cú pháp bị cấm, kèm mô tả để in ra khi gặp.
NUT_CAM = (
    (ast.If, "if/elif/else"),
    (ast.IfExp, "if một dòng (a if b else c)"),
    (ast.Match, "match/case"),
    (ast.Dict, "dict {...}"),
    (ast.DictComp, "dict comprehension"),
    (ast.Set, "set {...}"),
    (ast.SetComp, "set comprehension"),
)

# Các hàm dựng sẵn bị cấm gọi. hash() không có ở đây nên vẫn được phép.
HAM_CAM = ("dict", "set", "frozenset")

# Module có trong thư viện chuẩn nhưng trái quy tắc nhóm: JSON và gọi mạng.
MODULE_CAM = ("json", "urllib", "http", "socket", "ssl", "ftplib", "smtplib")


def _cac_nut(cay, kieu):
    """Mọi nút thuộc loại `kieu` trong cây cú pháp `cay`."""
    return list(filter(lambda nut: isinstance(nut, kieu), ast.walk(cay)))


def _nut_cam(cay):
    """Vi phạm do dùng cú pháp bị cấm: if, match, dict, set..."""
    return [(nut.lineno, mo_ta) for kieu, mo_ta in NUT_CAM for nut in _cac_nut(cay, kieu)]


def _if_trong_comprehension(cay):
    """Vi phạm do viết `if` bên trong list/dict/set comprehension."""
    return [(dk.lineno, "if trong comprehension") for c in _cac_nut(cay, ast.comprehension) for dk in c.ifs]


def _goi_ham_cam(cay):
    """Vi phạm do gọi dict(), set(), frozenset()."""
    goi = filter(lambda g: isinstance(g.func, ast.Name) and g.func.id in HAM_CAM, _cac_nut(cay, ast.Call))
    return [(g.lineno, f"gọi {g.func.id}()") for g in goi]


def _ten_import(cay):
    """(dòng, tên module gốc) của mọi lệnh import tuyệt đối."""
    tu_import = [(n.lineno, a.name.split(".")[0]) for n in _cac_nut(cay, ast.Import) for a in n.names]
    tuyet_doi = filter(lambda n: n.level == 0, _cac_nut(cay, ast.ImportFrom))
    tu_from = [(n.lineno, n.module.split(".")[0]) for n in tuyet_doi]
    return tu_import + tu_from


def _module_du_an(duong_dan):
    """Tên các module của dự án: mọi file .py nằm cùng thư mục, cộng tên gói."""
    thu_muc = os.path.dirname(os.path.abspath(duong_dan))
    return [os.path.basename(p)[:-3] for p in glob.glob(os.path.join(thu_muc, "*.py"))] + ["hoi_quy_chinh_xac"]


def _import_sai(cay, du_an):
    """Vi phạm do import thư viện ngoài, hoặc import JSON/module mạng."""
    ten = _ten_import(cay)
    ngoai = filter(lambda d_t: d_t[1] not in sys.stdlib_module_names and d_t[1] not in du_an, ten)
    cam = filter(lambda d_t: d_t[1] in MODULE_CAM, ten)
    return [(d, f"import ngoài thư viện chuẩn: {t}") for d, t in ngoai] + [
        (d, f"import module bị cấm: {t}") for d, t in cam
    ]


def kiem_tra_tep(duong_dan):
    """Trả danh sách chỗ vi phạm quy tắc trong file, rỗng nếu file sạch.

    Mỗi phần tử có dạng "dòng <số>: <mô tả>", xếp theo số dòng.
    """
    with open(duong_dan, encoding="utf-8") as f:
        cay = ast.parse(f.read(), filename=duong_dan)
    vi_pham = (
        _nut_cam(cay)
        + _if_trong_comprehension(cay)
        + _goi_ham_cam(cay)
        + _import_sai(cay, _module_du_an(duong_dan))
    )
    return [f"dòng {dong}: {mo_ta}" for dong, mo_ta in sorted(vi_pham)]
