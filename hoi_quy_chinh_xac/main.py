"""Chạy cả quy trình hồi quy chính xác: python3 main.py (không cần tham số).

1. Đọc mọi file .csv trong du_lieu/ thành số Fraction (nhap_du_lieu).
   Chưa có file nào thì dùng ví dụ 4 điểm có sẵn.
2. Kiểm tra hạng cột của X để xác định nghiệm tối ưu có duy nhất hay không.
3. Khi nghiệm duy nhất, giải hồi quy và kiểm chứng Xᵀ(Xw − y) = 0.
4. Kiểm tra quy tắc của nhóm trên các file .py của dự án (kiem_rang_buoc).
"""
import glob
import os
from fractions import Fraction

from hoi_quy_chinh_xac.nhap_du_lieu import doc
from hoi_quy_chinh_xac.hoi_quy import hoi_quy, ma_tran_X, vector_y, tich_vo_huong
from hoi_quy_chinh_xac.chung_chi import du_hang_cot, kiem_chung
from hoi_quy_chinh_xac.kiem_rang_buoc import kiem_tra_tep

# Thư mục chứa main.py, để tìm du_lieu/ đúng chỗ dù chạy lệnh từ thư mục nào.
THU_MUC = os.path.dirname(os.path.abspath(__file__))

# Ví dụ 4 điểm (0,1), (1,2), (2,2), (3,4): nghiệm đúng là y = 9/10 + 9/10·x.
VI_DU_4_DIEM = [
    [Fraction(0), Fraction(1)],
    [Fraction(1), Fraction(2)],
    [Fraction(2), Fraction(2)],
    [Fraction(3), Fraction(4)],
]


def cac_bo_du_lieu():
    """List các cặp (tên, các hàng): mỗi file CSV trong du_lieu/ là một bộ."""
    tep_csv = sorted(glob.glob(os.path.join(THU_MUC, "du_lieu", "*.csv")))
    tu_file = [(os.path.basename(tep), doc(tep)) for tep in tep_csv]
    return tu_file or [("ví dụ 4 điểm (du_lieu/ chưa có file .csv)", VI_DU_4_DIEM)]


def tong_binh_phuong_sai_so(rows, w):
    """SSE = tổng (x·w − y)² trên mọi điểm, tính chính xác bằng Fraction."""
    du_doan = [tich_vo_huong(hang, w) for hang in ma_tran_X(rows)]
    return sum(((d - y) ** 2 for d, y in zip(du_doan, vector_y(rows), strict=True)), Fraction(0))


def mo_ta_mo_hinh(w):
    """Viết nghiệm thành công thức, ví dụ: y = 9/10 + (9/10)·x1."""
    cac_so_hang = [str(w[0])] + [f"({he_so})·x{i}" for i, he_so in enumerate(w[1:], start=1)]
    return "y = " + " + ".join(cac_so_hang)


def chay_mot_bo(ten, rows):
    """Báo riêng bộ thiếu hạng để vẫn xử lý được các bộ tiếp theo."""
    print(f"Bộ dữ liệu: {ten}")
    print(f"  Số điểm    : {len(rows)}")
    du_hang = du_hang_cot(rows)
    ket_luan = ["Thiếu hạng, nghiệm tối ưu không duy nhất", "Đủ hạng, nghiệm tối ưu duy nhất"]
    print("  Hạng cột   :", ket_luan[du_hang])
    du_hang and _giai_va_kiem_chung(ten, rows)


def _giai_va_kiem_chung(ten, rows):
    """Giải và chứng nhận tính tối ưu của nghiệm khi X đủ hạng cột."""
    w = hoi_quy(rows)
    dung = kiem_chung(rows, w)
    print(f"  Nghiệm w   : [{', '.join(str(x) for x in w)}]")
    print(f"  Mô hình    : {mo_ta_mo_hinh(w)}")
    print(f"  SSE        : {tong_binh_phuong_sai_so(rows, w)}")
    print(f"  Kiểm chứng : Xᵀ(Xw − y) = 0 {['SAI', 'ĐÚNG'][dung]}")
    assert dung, f"{ten}: nghiệm không qua kiểm chứng, code đang có lỗi"


def kiem_quy_tac_du_an():
    """In kết quả kiểm quy tắc cho các file .py đã có code trong thư mục dự án."""
    print("Kiểm tra quy tắc của nhóm:")
    da_co_code = filter(lambda tep: os.path.getsize(tep) > 0, sorted(glob.glob(os.path.join(THU_MUC, "*.py"))))
    for tep in da_co_code:
        vi_pham = kiem_tra_tep(tep)
        print(f"  {os.path.basename(tep):20}: {'; '.join(vi_pham) or 'sạch'}")


def chay():
    """Chạy toàn bộ quy trình."""
    for ten, rows in cac_bo_du_lieu():
        chay_mot_bo(ten, rows)
        print()
    kiem_quy_tac_du_an()


# Chỉ chạy khi gọi trực tiếp `python3 main.py`, không chạy khi file khác import main.
# Viết bằng `and` thay cho `if __name__ == "__main__":` vì nhóm không dùng if.
__name__ == "__main__" and chay()
