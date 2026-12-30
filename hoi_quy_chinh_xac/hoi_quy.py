
from fractions import Fraction
from hoi_quy_chinh_xac.giai_he import giai, phan_so


def _loi_du_lieu(thong_bao):
    raise ValueError(thong_bao)


def ma_tran_X(rows):
    """Kiểm tra các hàng, bỏ cột y và thêm cột 1 ở đầu."""
    assert len(rows) > 0, "hoi_quy: dữ liệu rỗng, cần ít nhất một hàng"
    so_cot = len(rows[0])
    so_cot == 0 and _loi_du_lieu("Hàng 1 thiếu cột y")
    for i, hang in enumerate(rows, start=1):
        len(hang) != so_cot and _loi_du_lieu(f"Hàng {i} có {len(hang)} cột, cần {so_cot} cột")

    return [
        [Fraction(1)] + [phan_so(x) for x in hang[:-1]]
        for hang in rows
    ]


def vector_y(rows):
    """Lấy cột cuối của mỗi hàng."""
    return [phan_so(hang[-1]) for hang in rows]


def chuyen_vi(M):
    """Đổi hàng thành cột."""
    return [list(cot) for cot in zip(*M, strict=True)]


def tich_vo_huong(u, v):
    """Cộng các tích từng cặp phần tử."""
    return sum(
        (x * y for x, y in zip(u, v, strict=True)),
        Fraction(0)
    )


def hoi_quy(rows):
    """Trả w sao cho (XᵀX)·w = Xᵀy."""
    X = ma_tran_X(rows)
    y = vector_y(rows)

    XT = chuyen_vi(X)

    # Tính XᵀX
    XTX = [
        [
            tich_vo_huong(hang, cot)
            for cot in XT     
        ]
        for hang in XT
    ]

    # Tính Xᵀy
    XTy = [
        tich_vo_huong(hang, y)
        for hang in XT
    ]

    # Giải hệ phương trình
    return giai(XTX, XTy)
