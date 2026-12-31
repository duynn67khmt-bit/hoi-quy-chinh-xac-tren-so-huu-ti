# Hồi Quy Chính Xác Trên Số Hữu Tỉ

[🇻🇳 Tiếng Việt](README.md) | [🇬🇧 English](README.en.md)

![python](https://img.shields.io/badge/python-3.10%2B-3776ab)
![lean](https://img.shields.io/badge/Lean-4-2ea44f)

![platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux%20%7C%20Docker-6f42c1)

[![license](https://img.shields.io/badge/license-MIT-d97706)](LICENSE)

## Mô tả

Từ file CSV hoặc danh sách các hàng trong Python, thư viện tìm mô hình hồi quy tuyến tính có tổng bình phương sai số (SSE) nhỏ nhất. Thư viện tính các hệ số bằng phân số chính xác (`fractions.Fraction`) và tạo file để Z3 hoặc Lean 4 kiểm chứng nghiệm.

## Yêu cầu

Cần **Python 3.10 trở lên**. Lõi hồi quy chỉ dùng thư viện chuẩn. Giao diện đồ họa cần Tk và màn hình.

| Hệ điều hành trong CI | Phiên bản Python chạy kiểm thử |
|---|---|
| [Linux (`ubuntu-26.04`)](.github/workflows/cham.yml) | 3.10, 3.14 |
| [Windows (`windows-2025`)](.github/workflows/windows.yml) | 3.10, 3.14 |
| [macOS (`macos-26-intel`)](.github/workflows/macos.yml) | 3.13, 3.14 |

Pytest, Z3 và Lean 4 là công cụ tùy chọn. Các lệnh bên dưới đã chạy trên Linux với Python 3.12.14, Pytest 9.1.1, Z3 4.13.3 và Lean 4.37.1.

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

## Cây thư mục và quy tắc của nhóm

**Các file và thư mục chính**

```text
.
├── hoi_quy_chinh_xac/           # Gói Python chính
│   ├── main.py                  # Chạy ví dụ và xử lý CSV
│   ├── nhap_du_lieu.py          # Đọc CSV thành phân số
│   ├── hoi_quy.py               # Lập hệ phương trình chuẩn
│   ├── giai_he.py               # Khử Gauss–Jordan
│   ├── chung_chi.py             # Kiểm tra tính tối ưu và duy nhất
│   ├── doi_chieu_float.py       # Đo sai lệch khi dùng float
│   ├── doi_chieu_chuan_hoa.py   # So sánh trước và sau chuẩn hóa
│   ├── danh_gia.py              # Đánh giá mô hình
│   ├── giao_dien.py             # Giao diện Tk
│   ├── trang.py                 # Nội dung và lệnh của giao diện
│   ├── sinh_smt2.py             # Sinh bài toán cho Z3
│   ├── sinh_lean.py             # Sinh chứng minh Lean
│   ├── chung_minh/              # Các file do main.py sinh ra
│   ├── lean/                    # Chứng minh mẫu và phiên bản Lean
│   ├── z3/                      # Bài toán mẫu và kết quả Z3
│   ├── du_lieu/                 # Hướng dẫn tải và nguồn dữ liệu
│   ├── kiem_rang_buoc.py        # Kiểm tra quy tắc của nhóm
│   └── kiem_tra.py              # Kiểm thử thư viện
├── examples/sample.csv          # Ví dụ đầu vào
├── rational_regression/         # Bản tham khảo
├── tests/                       # Kiểm thử bản tham khảo
├── cong_cu/                     # Chấm bài và kiểm tra mã SHA-256
├── khoa/                        # Mã SHA-256 của các file đã khóa
├── .github/workflows/           # Cấu hình CI
├── Dockerfile                   # Dựng ảnh Docker
├── compose.yaml                 # Cấu hình Docker Compose
├── pyproject.toml               # Đóng gói và cấu hình Pytest
├── MA_GIA.md                    # Mã giả các thuật toán
└── LICENSE                      # Giấy phép MIT
```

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
