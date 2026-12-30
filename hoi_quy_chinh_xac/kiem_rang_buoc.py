"""Kiểm tra một file Python có giữ đúng quy tắc của nhóm không.

Quy tắc: không dùng if/elif/else (kể cả `a if b else c`, `match` và `if`
trong comprehension), không dùng dict/set/frozenset, chỉ import thư viện
chuẩn và gói nội bộ theo tên tuyệt đối. Kiểm tra tĩnh bắt được các bí danh
đơn giản, không xác định được mọi hành vi lúc chạy, kể cả việc gọi API.
Riêng hash() được phép dùng.
"""
import ast
import re
import sys
from itertools import takewhile, zip_longest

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
HAM_CAM = ("dict", "set", "frozenset", "dict.fromkeys")
HAM_IMPORT = ("__import__", "importlib.__import__", "importlib.import_module")

# Gói nội bộ được phép import, giống cong_cu/cham.py. Import tên trần như `from giai_he import giai`
# bị tính là vi phạm: cài bằng pip rồi thì phải viết `from hoi_quy_chinh_xac.giai_he import giai`.
NOI_BO = ("hoi_quy_chinh_xac", "rational_regression")


def _cac_nut(cay, kieu):
    """Mọi nút thuộc loại `kieu` trong cây cú pháp `cay`."""
    return list(filter(lambda nut: isinstance(nut, kieu), ast.walk(cay)))


def _nut_cam(cay):
    """Vi phạm do dùng cú pháp bị cấm: if, match, dict, set..."""
    return [(nut.lineno, mo_ta) for kieu, mo_ta in NUT_CAM for nut in _cac_nut(cay, kieu)]


def _if_trong_comprehension(cay):
    """Vi phạm do viết `if` bên trong list/dict/set comprehension."""
    return [(dk.lineno, "if trong comprehension") for c in _cac_nut(cay, ast.comprehension) for dk in c.ifs]


def _else_khong_co_if(cay, cac_dong):
    """Các nhánh else của vòng lặp và try không tạo nút ast.If."""
    loai = (ast.For, ast.AsyncFor, ast.While, ast.Try, getattr(ast, "TryStar", ast.Try))
    loi = []
    for nut in filter(lambda n: n.orelse, _cac_nut(cay, loai)):
        # Tìm từ đầu nhánh ngược lên, kể cả khi giữa else và thân có chú thích.
        dong = nut.orelse[0].lineno
        vi_tri = filter(lambda i: re.match(r"\s*else\b", cac_dong[i - 1]), range(dong, nut.lineno, -1))
        loi.append((next(vi_tri, nut.lineno), "else trong vòng lặp hoặc try"))
    return loi


def _chuoi(nut):
    """Chỉ đọc hằng chuỗi trong cây cú pháp, không thực thi mã nguồn."""
    return isinstance(nut, ast.Constant) and isinstance(nut.value, str) and nut.value or ""


def _ghep_bien(bien, ten):
    """Ghép từng biến bên trái dấu = với tên bên phải. Biến có dấu * gom thành list nên không là bí danh của gì."""
    truoc = len(list(takewhile(lambda b: not isinstance(b, ast.Starred), bien)))
    sau = bien[truoc + 1:]
    return [
        *zip_longest(bien[:truoc], ten[:truoc]),
        *((b.value, "") for b in bien[truoc:truoc + 1]),
        *zip_longest(sau, ten[max(truoc, len(ten) - len(sau)):][:len(sau)]),
    ]


class _KiemTen(ast.NodeVisitor):
    """Theo dõi tên gói và bí danh đơn giản, ví dụ 'import builtins as b' và 'D = b.dict'."""

    def __init__(self):
        self.loi = []
        self.bi_danh = []

    def _kiem_import(self, dong, ten):
        goc = ten.split(".")[0]
        hop_le = goc in sys.stdlib_module_names or goc in NOI_BO
        ly_do = [
            "import ngoài thư viện chuẩn và gói nội bộ",
            "import tương đối, cần viết đầy đủ tên gói",
        ][ten.startswith(".")]
        hop_le or self.loi.append((dong, f"{ly_do}: {ten}"))

    def visit_Import(self, nut):
        for muc in nut.names:
            self._kiem_import(muc.lineno, muc.name)
            goc = muc.name.split(".")[0]
            self.bi_danh.append((muc.asname or goc, muc.asname and muc.name or goc))

    def visit_ImportFrom(self, nut):
        # Import tương đối cũng phải bị phát hiện, kể cả 'from . import ten'.
        goi = "." * nut.level + (nut.module or "")
        self._kiem_import(nut.lineno, goi)
        for muc in nut.names:
            self.bi_danh.append((muc.asname or muc.name, goi + "." + muc.name))

    def visit_Name(self, nut):
        trung = filter(lambda cap: cap[0] == nut.id, reversed(self.bi_danh))
        return next(trung, (nut.id, nut.id))[1]

    def visit_Attribute(self, nut):
        return (self.visit(nut.value) or "") + "." + nut.attr

    def visit_Subscript(self, nut):
        # Trong một số môi trường, __builtins__ cho phép tra hàm theo tên.
        ten = self.visit(nut.value)
        self.visit(nut.slice)
        return ten in ("__builtins__", "builtins.__dict__") and "builtins." + _chuoi(nut.slice)

    def _gan(self, dich, ten):
        self.visit(dich)
        isinstance(dich, ast.Name) and self.bi_danh.append((dich.id, ten or ""))

    def visit_Assign(self, nut):
        # D = dict, D = S = set, D, S = dict, set hoặc D, *con = dict, 1, 2.
        nhom = (ast.Tuple, ast.List)
        la_nhom = isinstance(nut.value, nhom)
        ten = [self.visit(v) for v in la_nhom and nut.value.elts or [nut.value]]
        for dich in nut.targets:
            bien = isinstance(dich, nhom) and dich.elts or [dich]
            # Một bên là nhóm, bên kia thì không, như D, x = f(): không biết từng biến nhận gì.
            biet = [[], ten][isinstance(dich, nhom) == la_nhom]
            for d, t in _ghep_bien(bien, biet):
                self._gan(d, t)

    def visit_AnnAssign(self, nut):
        self.visit(nut.annotation)
        nut.value is not None and self._gan(nut.target, self.visit(nut.value))

    def visit_NamedExpr(self, nut):
        ten = self.visit(nut.value)
        self._gan(nut.target, ten)
        return ten

    def visit_arg(self, nut):
        self.bi_danh.append((nut.arg, ""))
        self.generic_visit(nut)

    def visit_FunctionDef(self, nut):
        # Bí danh khai báo trong hàm không có hiệu lực ở bên ngoài.
        moc = len(self.bi_danh)
        self.generic_visit(nut)
        del self.bi_danh[moc:]

    visit_AsyncFunctionDef = visit_FunctionDef
    visit_ClassDef = visit_FunctionDef
    visit_Lambda = visit_FunctionDef

    def _import_dong(self, nut):
        tu_khoa = next(filter(lambda k: k.arg == "name", nut.keywords), None)
        ten = _chuoi(next(iter(nut.args), tu_khoa and tu_khoa.value))
        ten and self._kiem_import(nut.lineno, ten)
        ten or self.loi.append((nut.lineno, "import động không xác định được tên gói"))
        return ten

    def _kiem_ma_dong(self, nut):
        """Đọc mã hằng truyền vào eval/exec như văn bản, không chạy mã đó."""
        ma = _chuoi(next(iter(nut.args), None))
        for _, ly_do in _vi_pham(ma):
            self.loi.append((nut.lineno, f"mã động chứa {ly_do}"))

    def visit_Call(self, nut):
        ham = (self.visit(nut.func) or "").removeprefix("builtins.").removeprefix("__builtins__.")
        args = [self.visit(a) for a in nut.args]
        for k in nut.keywords:
            self.visit(k.value)

        ham in HAM_CAM and self.loi.append((nut.lineno, f"gọi {ham}()"))
        ham in ("eval", "exec") and self._kiem_ma_dong(nut)
        # Chỉ nhận diện tên đã xác định, không bắt nhầm các phương thức như event.set().
        return (
            ham in HAM_IMPORT and self._import_dong(nut)
            or ham == "getattr" and len(args) >= 2 and (args[0] or "") + "." + _chuoi(nut.args[1])
            or ham == "vars" and args == ["builtins"] and "builtins.__dict__"
            or ""
        )


def _vi_pham(ma):
    try:
        cay = ast.parse(ma)
    except SyntaxError as loi:
        return [(loi.lineno or 1, f"lỗi cú pháp: {loi.msg}")]

    ten = _KiemTen()
    ten.visit(cay)
    return (
        _nut_cam(cay)
        + _if_trong_comprehension(cay)
        + _else_khong_co_if(cay, ma.split("\n"))
        + ten.loi
    )


def kiem_tra_tep(duong_dan):
    """Trả danh sách vi phạm xếp theo số dòng, rỗng nếu file sạch."""
    with open(duong_dan, encoding="utf-8-sig") as f:
        vi_pham = _vi_pham(f.read())
    return [f"dòng {dong}: {mo_ta}" for dong, mo_ta in sorted(vi_pham)]
