from fractions import Fraction
from hoi_quy_chinh_xac.giai_he import chon_chot, chia_hang, tru_hang
from hoi_quy_chinh_xac.hoi_quy import ma_tran_X, vector_y, chuyen_vi, tich_vo_huong


def du_hang_cot(rows):
    """X đủ hạng cột khi khử Gauss tìm được chốt cho mọi cột, kể cả cột 1."""
    X = ma_tran_X(rows)
    return len(X) >= len(X[0]) and _co_du_chot(X)


def _co_du_chot(X):
    """Khử trên bản sao X do ma_tran_X tạo, dừng khi gặp cột không có chốt."""
    for c in range(len(X[0])):
        r = chon_chot(X, c)
        X[c], X[r] = X[r], X[c]
        try:
            chot = chia_hang(X[c], X[c][c])
        except ZeroDivisionError:
            return False
        for i in range(c + 1, len(X)):
            X[i] = tru_hang(X[i], chot, X[i][c])
    return True


def kiem_chung(rows, w):
    """True nếu Xᵀ(Xw − y) = 0 đúng tuyệt đối, ngược lại False. w sai số phần tử thì ném AssertionError."""
    # Đổi w sang Fraction: Fraction(float) là chính xác, còn Fraction * float sẽ ra float và làm tròn mất phần dư
    w = [Fraction(x) for x in w]
    X = ma_tran_X(rows)
    y = vector_y(rows)

    XT = chuyen_vi(X)

    # Báo AssertionError theo đặc tả trước khi tính tích vô hướng.
    assert len(w) == len(XT), f"kiem_chung: w có {len(w)} phần tử, phải có {len(XT)} (hệ số chặn và mỗi biến một hệ số)"

    # Tính Xw
    Xw = [
        tich_vo_huong(hang, w)
        for hang in X
    ]

    # Tính Xw - y
    sai_so = [
        xw - yi
        for xw, yi in zip(Xw, y, strict=True)
    ]

    # Tính Xᵀ(Xw - y)
    ket_qua = [
        tich_vo_huong(hang, sai_so)
        for hang in XT
    ]

    # Kiểm tra tất cả phần tử đều bằng 0
    return all(x == 0 for x in ket_qua)
