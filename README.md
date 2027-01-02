# Hồi Quy Chính Xác Trên Số Hữu Tỉ

Hồi quy tuyến tính không sai số làm tròn, kèm file để kiểm chứng độc lập.

[🇻🇳 Tiếng Việt](README.md) | [🇬🇧 English](README.en.md)

![python](https://img.shields.io/badge/python-3.10%2B-3776ab)
![lean](https://img.shields.io/badge/Lean-4-2ea44f)
![platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux%20%7C%20Docker-6f42c1)
[![license](https://img.shields.io/badge/license-MIT-d97706)](LICENSE)
[![CI](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/cham.yml/badge.svg?branch=main)](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/cham.yml)

## Mô tả

Thư viện Python giải hồi quy tuyến tính bằng phân số (fractions.Fraction) thay cho số thực dấu phẩy động, nên hệ số và SSE đúng tuyệt đối với dữ liệu đã nhập.
Với 4 điểm (0,1), (1,2), (2,2), (3,4):

| Cách tính | w0 | w1 |
|---|---|---|
| float, phương trình chuẩn | 0.9000000000000004 | 0.8999999999999998 |
| Thư viện này | 9/10 | 9/10 |

Đầu vào: file CSV hoặc list Python.

Đầu ra: hệ số, SSE, file cho Z3 và Lean 4 kiểm lại nghiệm.

## Bắt đầu nhanh

Cần Git và Python 3.10 trở lên. Ví dụ bốn điểm có sẵn trong gói.

**1. Tải mã nguồn**

```bash
git clone https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti.git
cd hoi-quy-chinh-xac-tren-so-huu-ti
```

**2. Tạo và kích hoạt môi trường ảo**

Chọn một trong hai cách theo cửa sổ lệnh đang dùng.

Bash trên Linux hoặc macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Command Prompt trên Windows

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

**3. Cài thư viện và chạy ví dụ**

```bash
python -m pip install -e .
python -m hoi_quy_chinh_xac.main
```

**Trích kết quả thực tế**

```text
Bộ dữ liệu: vi_du_4_diem.csv
  Số điểm    : 4
  Hạng cột   : Đủ hạng, nghiệm tối ưu duy nhất
  Nghiệm w   : [9/10, 9/10]
  Mô hình    : y = 9/10 + (9/10)·x1
  SSE        : 7/10
  Kiểm chứng : Xᵀ(Xw − y) = 0 ĐÚNG
```

`w0` là hệ số chặn, `w1` là hệ số góc. SSE là tổng bình phương sai số trên tất cả các điểm.

## Cách dùng

### Từ danh sách Python

Mỗi hàng có dạng `[x1, ..., xk, y]`. Thư viện tự thêm cột 1 cho hệ số chặn.

```python
from hoi_quy_chinh_xac import hoi_quy, kiem_chung

rows = [[0, 1], [1, 2], [2, 2], [3, 4]]
w = hoi_quy(rows)
print(*w)                   # 9/10 9/10
print(kiem_chung(rows, w))  # True
```

Để nhập chính xác một phần mười, dùng chuỗi `"0.1"`. Nếu truyền `float`, thư viện giữ giá trị nhị phân đã làm tròn của số đó.

### Từ file CSV

Lưu file dưới dạng UTF-8, có hàng tiêu đề, phân cột bằng dấu phẩy và đặt `y` ở cuối. [File mẫu](examples/sample.csv) dùng bộ điểm khác ví dụ trên.

```csv
x,y
0,1
1,3
2,2
3,5
```

```python
from hoi_quy_chinh_xac import doc, hoi_quy

rows = doc("examples/sample.csv")
print(*hoi_quy(rows))  # 11/10 11/10
```

Để in báo cáo và tạo file kiểm chứng cho dữ liệu của bạn, thay đường dẫn mẫu trong lệnh sau.

```bash
python -m hoi_quy_chinh_xac.main examples/sample.csv
```

## Cách hoạt động

1. **Lập phương trình chuẩn.** Ghép cột 1 và các biến đầu vào thành ma trận X. Lập hệ `(XᵀX)w = Xᵀy`.
2. **Giải hệ.** Khử Gauss–Jordan trên phân số để tìm các hệ số `w`.
3. **Kiểm tra nghiệm.** `kiem_chung` kiểm tra `Xᵀ(Xw − y) = 0`. Đẳng thức này xác nhận SSE đạt giá trị nhỏ nhất.

Xem [mã giả từng thuật toán](MA_GIA.md).

## Kiểm chứng bằng Z3 và Lean 4

`main` ghi các file vào `hoi_quy_chinh_xac/chung_minh/`. Sau khi chạy ví dụ bốn điểm, mở Bash ở thư mục gốc. Chọn lệnh tương ứng với công cụ đã cài.

```bash
z3 hoi_quy_chinh_xac/chung_minh/vi_du_4_diem.smt2
(cd hoi_quy_chinh_xac/lean && lean ../chung_minh/vi_du_4_diem.lean)
```

- **Z3** tìm `v ≠ w` sao cho `SSE(v) ≤ SSE(w)`. Với bốn điểm trên, kết quả `unsat` xác nhận nghiệm tối ưu là duy nhất.
- **Lean 4** kiểm tra hai định lý `toi_uu` và `duy_nhat` trên số hữu tỉ. File [lean-toolchain](hoi_quy_chinh_xac/lean/lean-toolchain) giúp elan chọn đúng phiên bản.

## Giới hạn

- Bộ giải chỉ xử lý hồi quy tuyến tính có nghiệm duy nhất. Dùng `du_hang_cot(rows)` để kiểm tra các cột của X có độc lập tuyến tính hay không.
- Tính bằng phân số thường chậm hơn `float`, nhất là khi tử số và mẫu số lớn.
- Trong lần thử với bộ Filip của NIST, Z3 4.13.3 chưa kết luận sau 60 giây.

## Phát triển

Trong môi trường ảo đã kích hoạt, cài Pytest và chạy bộ kiểm thử.

```bash
python -m pip install -e ".[test]"
python -m pytest -q -rs
```

Pytest bỏ qua các test cần Z3, Lean, dữ liệu NIST hoặc màn hình cho Tk khi thiếu thành phần tương ứng.

**Quy tắc của nhóm**

- Chỉ dùng thư viện chuẩn. Import nội bộ theo tên gói. Không gọi API hoặc import `pytest`.
- Không dùng `if`, `elif`, `else`, `match`, `dict`, `set` hoặc `frozenset` dưới mọi hình thức.
- Cùng dữ liệu phải cho cùng kết quả.

**Gửi pull request.** Tạo nhánh từ `main` mới nhất. Chạy kiểm thử rồi mở PR vào `main`. Mô tả thay đổi, kết quả và các phần chưa kiểm tra.

<details>
<summary>Cây thư mục</summary>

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

</details>

<details>
<summary>Kiểm thử trên GitHub Actions</summary>

| Quy trình | Môi trường | Python |
|---|---|---|
| [Chấm từng file](.github/workflows/cham.yml) | Ubuntu 26.04 | 3.10, 3.14 |
| [Windows](.github/workflows/windows.yml) | Windows Server 2025 | 3.10, 3.14 |
| [macOS](.github/workflows/macos.yml) | macOS 26 Intel | 3.13, 3.14 |
| [Lean 4](.github/workflows/lean.yml) | Linux, Windows và [macOS](.github/workflows/macos.yml) | 3.14 |
| [Docker](.github/workflows/docker.yml) | Linux x86-64 và ARM64 | 3.14 |

</details>

## Tác giả và giấy phép

Nguyễn Ngọc Duy, Lâm Phúc Thiện, Thân Hữu Phước. Mã nguồn phát hành theo [giấy phép MIT](LICENSE).

[Dữ liệu NIST](hoi_quy_chinh_xac/du_lieu/NGUON.md) có bản quyền riêng, không thuộc giấy phép MIT. Không đưa file gốc, CSV hoặc các hàng dữ liệu NIST vào Git hay PR.
