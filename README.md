# Hồi quy chính xác trên số hữu tỉ

**VI** | [EN](README.en.md)

Thư viện dùng `fractions.Fraction` để giải bài toán hồi quy tuyến tính theo phương pháp bình phương tối thiểu. Bạn có thể kiểm tra nghiệm bằng phân số trong Python hoặc kiểm chứng độc lập bằng Z3 và Lean 4.

## Yêu cầu

Cần **Python 3.10 trở lên**. Lõi hồi quy chỉ dùng thư viện chuẩn.

Công cụ tùy chọn gồm Pytest để chạy kiểm thử, Z3 và Lean 4 để kiểm chứng nghiệm. Các lệnh dưới đây đã chạy với Z3 4.13.3 và Lean 4.37.1 trong `PATH`.

## Cài đặt và chạy

Chạy trong Bash từ thư mục gốc của repo. Tùy chọn `[test]` cài kèm Pytest.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[test]"
python3 -m hoi_quy_chinh_xac.main
python3 -m pytest -q -rs
```

Khi không có tham số, `main` chạy ví dụ **(0,1), (1,2), (2,2), (3,4)** trước các CSV trong `hoi_quy_chinh_xac/du_lieu/`. Với bốn điểm này, hệ số chặn và hệ số góc bằng nhau (`w0 = w1 = 9/10`) và tổng bình phương sai số là `SSE = 7/10`.

**Trích kết quả chạy thực tế**

```text
Bộ dữ liệu: vi_du_4_diem.csv
  Số điểm    : 4
  Hạng cột   : Đủ hạng, nghiệm tối ưu duy nhất
  Nghiệm w   : [9/10, 9/10]
  Mô hình    : y = 9/10 + (9/10)·x1
  SSE        : 7/10
  Kiểm chứng : Xᵀ(Xw − y) = 0 ĐÚNG
```

Để chạy riêng bộ điểm trong [sample.csv](examples/sample.csv), dùng `python3 -m hoi_quy_chinh_xac.main examples/sample.csv`.

## Dùng như thư viện

Mỗi hàng gồm các biến đầu vào và giá trị `y` ở cuối. Hàm `hoi_quy` tự thêm cột 1 cho hệ số chặn.

```python
from hoi_quy_chinh_xac import du_hang_cot, hoi_quy, kiem_chung

rows = [[0, 1], [1, 2], [2, 2], [3, 4]]
assert du_hang_cot(rows)
w = hoi_quy(rows)
print(*w)                    # 9/10 9/10
print(kiem_chung(rows, w))   # True
```

Hàm `doc` trong `hoi_quy_chinh_xac` đọc CSV UTF-8 có dòng tiêu đề và dấu phẩy phân cột. Khi nhập trực tiếp trong Python, dùng chuỗi `"0.1"` để giữ đúng giá trị `1/10`.

## Kiểm chứng nghiệm

`kiem_chung` kiểm tra **Xᵀ(Xw − y) = 0** bằng phân số. Đẳng thức này xác nhận `w` làm SSE nhỏ nhất. Nghiệm là duy nhất khi các cột của X độc lập tuyến tính (`du_hang_cot` trả về `True`).

Với ví dụ bốn điểm, `main` tạo hai file trong `hoi_quy_chinh_xac/chung_minh/`. Từ thư mục gốc, chạy lệnh tương ứng với công cụ đã cài.

```bash
z3 hoi_quy_chinh_xac/chung_minh/vi_du_4_diem.smt2
(cd hoi_quy_chinh_xac/lean && lean ../chung_minh/vi_du_4_diem.lean)
```

- **Z3** tìm một bộ hệ số thực `v ≠ w` có `SSE(v) ≤ SSE(w)`. Kết quả `unsat` ở ví dụ này xác nhận không có bộ nào như vậy.
- **Lean 4** kiểm tra hai định lý `toi_uu` và `duy_nhat` trên số hữu tỉ. Thư mục `lean/` có file `lean-toolchain` để elan chọn phiên bản.

## Cấu trúc và quy tắc của nhóm

| Trong `hoi_quy_chinh_xac/` | Vai trò |
|---|---|
| `hoi_quy.py`, `giai_he.py`, `chung_chi.py` | Lập hệ phương trình chuẩn, khử Gauss–Jordan và kiểm chứng |
| `nhap_du_lieu.py`, `main.py`, `giao_dien.py`, `trang.py` | Đọc CSV, chạy báo cáo và hiển thị giao diện |
| `doi_chieu_*.py`, `danh_gia.py` | So với `float`, chuẩn hóa và kiểm định chéo |
| `sinh_smt2.py`, `sinh_lean.py` | Sinh bài toán Z3 và chứng minh Lean |
| `kiem_rang_buoc.py`, `kiem_tra.py`, `test_*.py` | Kiểm tra quy tắc và chạy kiểm thử |

Xem thêm [mã giả](MA_GIA.md), [bộ chấm](cong_cu/cham.py) và [cấu hình Docker](compose.yaml).

- Dùng thư viện chuẩn và import nội bộ theo tên gói. Không gọi API hay import `pytest`.
- Không dùng `if`, `elif`, `else`, `match`, `dict`, `set` hoặc `frozenset` dưới bất kỳ dạng nào.
- Cùng dữ liệu phải cho cùng kết quả.

## Giới hạn

- Tính bằng phân số thường chậm hơn `float`, nhất là khi tử số và mẫu số lớn.
- Bộ giải chỉ hỗ trợ hồi quy tuyến tính có nghiệm duy nhất. Nếu X thiếu hạng cột, `main` thông báo và bỏ qua bước giải.
- Trong lần thử với bộ Filip của NIST, Z3 4.13.3 chưa đưa ra kết luận sau 60 giây.

## Tác giả và giấy phép

Nguyễn Ngọc Duy, Lâm Phúc Thiện, Thân Hữu Phước.

Mã nguồn phát hành theo [giấy phép MIT](LICENSE). [Dữ liệu NIST](hoi_quy_chinh_xac/du_lieu/NGUON.md) có bản quyền riêng và không thuộc giấy phép này.
