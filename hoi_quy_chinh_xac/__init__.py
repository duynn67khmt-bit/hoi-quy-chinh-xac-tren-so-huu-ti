"""Thư viện hồi quy bình phương tối thiểu chính xác tuyệt đối trên số hữu tỉ.

Dùng sau khi cài bằng pip:

    from hoi_quy_chinh_xac import doc, du_hang_cot, hoi_quy, kiem_chung

    rows = doc("du_lieu.csv")       # đọc CSV thành số Fraction
    print(du_hang_cot(rows))        # True khi nghiệm tối ưu là duy nhất
    w = hoi_quy(rows)               # nghiệm chính xác [hệ số chặn, w1, ..., wk]
    print(w, kiem_chung(rows, w))   # True khi w đúng là nghiệm tối ưu
"""
# Năm hàm chính, gọi thẳng từ tên gói, không cần nhớ hàm nằm ở file nào.
from hoi_quy_chinh_xac.giai_he import giai
from hoi_quy_chinh_xac.hoi_quy import hoi_quy
from hoi_quy_chinh_xac.chung_chi import du_hang_cot, kiem_chung
from hoi_quy_chinh_xac.nhap_du_lieu import doc

# hoi_quy vừa là tên file vừa là tên hàm: sau các dòng trên, hoi_quy_chinh_xac.hoi_quy là HÀM.
# Cần hàm phụ trong file đó thì viết: from hoi_quy_chinh_xac.hoi_quy import ma_tran_X

__all__ = ["doc", "du_hang_cot", "giai", "hoi_quy", "kiem_chung"]
