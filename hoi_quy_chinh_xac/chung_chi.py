from fractions import Fraction
from hoi_quy_chinh_xac.hoi_quy import ma_tran_X, vector_y, chuyen_vi, tich_vo_huong


def kiem_chung(rows, w):
    """True nếu Xᵀ(Xw − y) = 0 đúng tuyệt đối, ngược lại False. w sai số phần tử thì ném AssertionError."""
    # Đổi w sang Fraction: Fraction(float) là chính xác, còn Fraction * float sẽ ra float và làm tròn mất phần dư
    w = [Fraction(x) for x in w]
    X = ma_tran_X(rows)
    y = vector_y(rows)

    XT = chuyen_vi(X)

    # zip trong tich_vo_huong âm thầm bỏ phần lệch, nên phải kiểm độ dài w trước
    assert len(w) == len(XT), f"kiem_chung: w có {len(w)} phần tử, phải có {len(XT)} (hệ số chặn và mỗi biến một hệ số)"

    # Tính Xw
    Xw = [
        tich_vo_huong(hang, w)
        for hang in X
    ]

    # Tính Xw - y
    sai_so = [
        xw - yi
        for xw, yi in zip(Xw, y)
    ]

    # Tính Xᵀ(Xw - y)
    ket_qua = [
        tich_vo_huong(hang, sai_so)
        for hang in XT
    ]

    # Kiểm tra tất cả phần tử đều bằng 0
    return all(x == 0 for x in ket_qua)
