
from fractions import Fraction
from hoi_quy_chinh_xac.giai_he import giai


def ma_tran_X(rows):
    """Bỏ cột y, thêm cột 1 ở đầu mỗi hàng."""
    return [
        [Fraction(1)] + [Fraction(x) for x in hang[:-1]]
        for hang in rows
    ]


def vector_y(rows):
    """Lấy cột cuối của mỗi hàng."""
    return [Fraction(hang[-1]) for hang in rows]


def chuyen_vi(M):
    """Đổi hàng thành cột."""
    return [
        [M[i][j] for i in range(len(M))]
        for j in range(len(M[0]))
    ]


def tich_vo_huong(u, v):
    """Cộng các tích từng cặp phần tử."""
    return sum(
        (x * y for x, y in zip(u, v)),
        Fraction(0)
    )


def hoi_quy(rows):
    """Trả w sao cho (XᵀX)·w = Xᵀy."""
    assert len(rows) > 0, "hoi_quy: dữ liệu rỗng, cần ít nhất một hàng"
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
