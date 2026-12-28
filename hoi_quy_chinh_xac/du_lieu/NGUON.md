# Nguồn dữ liệu NIST

[NIST Statistical Reference Datasets (StRD)](https://www.itl.nist.gov/div898/strd/) là Standard Reference Database 140, DOI [10.18434/T43G6C](https://doi.org/10.18434/T43G6C).

**Trích dẫn**

William Guthrie (2003), *NIST Statistical Reference Datasets - SRD 140*, National Institute of Standards and Technology, https://doi.org/10.18434/T43G6C. Truy cập ngày 2026-12-28.

**Bản quyền** thuộc U.S. Secretary of Commerce theo [quy định của NIST về Standard Reference Data](https://www.nist.gov/srd/public-law). Giấy phép MIT của repo không áp dụng cho các số liệu này. Chỉ tải và chuyển đổi trên máy chạy. Không đưa file gốc, CSV hoặc hàng số liệu vào Git, PR hay gói phát hành. Khi đóng gói để phát hành, dùng bản sao sạch vì cấu hình đóng gói có thể thu cả `du_lieu/*.csv`.

## Ba file gốc

Số biến trong bảng là số biến đầu vào trước khi khai triển đa thức, không tính y hay hệ số chặn. Mỗi mã SHA-256 tính trên nguyên bản tải về, kể cả ký tự xuống dòng.

| Bộ và liên kết tải | Số điểm | Số biến | Tài liệu gốc theo mục Reference | Ngày tải | Kích thước (byte) | SHA-256 |
|---|---:|---:|---|---|---:|---|
| [Norris](https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Norris.dat) | 36 | 1 | Norris, J., NIST. Calibration of Ozone Monitors. | 2026-12-28 | 2688 | `5ab6906c68a9c4b2eb1661c0cd7d2a09f5a469a6d4e05b6b691f190f5f7b944f` |
| [Longley](https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Longley.dat) | 16 | 6 | Longley, J. W. (1967). An Appraisal of Least Squares Programs for the Electronic Computer from the Viewpoint of the User. Journal of the American Statistical Association, 62, pp. 819-841. | 2026-12-28 | 2987 | `fc4b0c824f8f0b834eb8e7d1c4c7e0b3cebdd7987bcb085e8f5e1007582480ea` |
| [Filip](https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Filip.dat) | 82 | 1 | Filippelli, A., NIST. | 2026-12-28 | 4867 | `403b34689e401d915cb28bd69311d3ca5c3007d88d3b670b00e3203042315072` |

## Tải và đổi sang CSV

Chạy từ thư mục gốc của repo. Dùng tùy chọn `-o` để lưu trực tiếp byte nhận được từ NIST. Không mở rồi lưu lại bằng trình soạn thảo trước khi kiểm tra SHA-256.

### Linux và macOS

```bash
goc=hoi_quy_chinh_xac/du_lieu/goc
mkdir -p "$goc"
for bo in Norris Longley Filip; do
  curl -fSL --retry 3 -o "$goc/$bo.dat" "https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/$bo.dat"
done
python3 -m hoi_quy_chinh_xac.doi_nist
```

### Windows PowerShell

```powershell
$goc = "hoi_quy_chinh_xac/du_lieu/goc"
New-Item -ItemType Directory -Force -Path $goc | Out-Null
foreach ($bo in "Norris", "Longley", "Filip") {
    curl.exe -fSL --retry 3 -o "$goc/$bo.dat" "https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/$bo.dat"
}
python -m hoi_quy_chinh_xac.doi_nist
```

`doi_nist` kiểm tra SHA-256 và phạm vi dòng của từng file trước khi ghi `norris.csv`, `longley.csv` và `filip.csv` trong `hoi_quy_chinh_xac/du_lieu/`. Cột y được chuyển từ đầu xuống cuối. Với Filip, chương trình giữ nguyên chuỗi x và tính các lũy thừa từ x² đến x¹⁰ bằng `Fraction`.

Nếu có lỗi, chương trình giữ nguyên CSV cũ của bộ đó nếu có, thử tiếp các bộ khác rồi thoát với mã 1. Hãy kiểm tra kết quả chuyển đổi trước khi sử dụng CSV. Chạy `python3 -m pytest -v -k test_nist_` để đối chiếu hệ số và SSE với mục Certified Values của từng file gốc.
