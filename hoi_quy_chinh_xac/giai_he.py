from fractions import Fraction


def phan_so(x):
    """Đổi x thành Fraction có tử và mẫu là int của Python.

    Số nguyên của numpy chỉ có 64 bit. Để nguyên thì phép nhân bị tràn mà không báo,
    và nghiệm sai vẫn qua được kiểm chứng vì phép kiểm cũng tràn theo.
    """
    q = Fraction(x)
    return Fraction(int(q.numerator), int(q.denominator))


def ghep(A, b):
    """Ghép thành ma trận mở rộng [A | b]."""
    return [[phan_so(x) for x in hang] + [phan_so(cot)] for hang, cot in zip(A, b)]


def chon_chot(M, c):
    """Chọn hàng chốt có giá trị tuyệt đối lớn nhất ở cột c."""
    return max(range(c, len(M)), key=lambda r: abs(M[r][c]))



def chia_hang(hang, so):
    """Chia cả hàng cho so."""
    return [x / so for x in hang]


def tru_hang(hang, hang_chot, he_so):
    """Tính hang - he_so * hang_chot."""
    return [
        x - he_so * y
        for x, y in zip(hang, hang_chot)
    ]


def giai(A, b):
    """Giải A·w = b, trả về list Fraction."""
    n = len(A)
    # Kiểm kích thước trước khi ghép, vì zip trong ghep sẽ âm thầm cắt bớt dữ liệu lệch
    assert all(len(hang) == n for hang in A), f"giai: A phải là ma trận vuông ({n} hàng thì mỗi hàng phải có {n} phần tử)"
    assert len(b) == n, f"giai: b có {len(b)} phần tử, phải bằng số hàng của A ({n})"
    M = ghep(A, b)

    # Khử Gauss-Jordan
    for c in range(n):
        # Chọn hàng chốt
        r = chon_chot(M, c)

        # Đổi hàng
        M[c], M[r] = M[r], M[c]

        # Chuẩn hóa hàng chốt (chốt bằng 0 thì ném ZeroDivisionError)
        try:
            M[c] = chia_hang(M[c], M[c][c])
        except ZeroDivisionError:
            raise ZeroDivisionError("ma trận suy biến, hệ không có nghiệm duy nhất")

        # Khử các phần tử khác 0 trong cột c
        for i in [*range(c), *range(c + 1, n)]:
            he_so = M[i][c]
            M[i] = tru_hang(M[i], M[c], he_so)

    # Lấy nghiệm ở cột cuối
    return [M[i][-1] for i in range(n)]

