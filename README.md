# HỒI QUY CHÍNH XÁC TRÊN SỐ HỮU TỈ

[![Chấm từng file](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/cham.yml/badge.svg)](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/cham.yml) [![Windows](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/windows.yml/badge.svg)](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/windows.yml) [![macOS](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/macos.yml/badge.svg)](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/macos.yml) [![Docker](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/docker.yml/badge.svg)](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/docker.yml) [![Lean 4](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/lean.yml/badge.svg)](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/lean.yml)

Dự án bài tập lớn của (Ng Duy, Hữu Phước, Phúc Thiện)

## Hồi Quy Chính Xác Trên Số Hữu Tỉ (Exact Regression over the Rationals)

Lõi hồi quy bình phương tối thiểu tính **chính xác tuyệt đối** bằng số hữu tỉ (`fractions.Fraction`).
Hai chương trình M6 chạy thêm phép hồi quy bằng `float` để đo sai số làm tròn.
Mã Python chỉ dùng thư viện chuẩn, không gọi API. Chạy test cần Pytest. Phần M8 gọi chương trình Z3 và phần M9 gọi chương trình Lean qua dòng lệnh.
Dự án chạy được trên Windows, macOS, Linux và Docker.
Mọi thuật toán được trình bày bằng mã giả Cambridge IGCSE trong [MA_GIA.md](MA_GIA.md).

The core computes least-squares regression exactly with rational numbers. The M6 experiments
also fit a floating-point model for comparison. The project uses only the Python 3 standard library
(tests require Pytest). M8 uses the Z3 command-line executable.

## Cài đặt và chạy

Cần Python ≥ 3.10. Làm một lần, ở thư mục gốc của repo:

```bash
python3 -m venv .venv                   # môi trường riêng cho dự án
source .venv/bin/activate               # Windows: .venv\Scripts\activate
python3 -m pip install -e ".[test]"     # cài thư viện của nhóm, kèm Pytest
```

Trên Windows thì gõ `python` thay cho `python3`. Trên macOS, Python đi kèm máy đã cũ, nên cài bản mới từ [python.org](https://www.python.org/downloads/macos/). Nhờ `-e`, pip trỏ thẳng vào thư mục này, nên sửa code xong là có hiệu lực ngay, không phải cài lại. Chỉ dùng thư viện, không chạy test, thì `python3 -m pip install .` là đủ.

```bash
python3 -m pytest                       # chạy mọi test
python3 hoi_quy_chinh_xac/main.py       # chạy ví dụ 4 điểm, rồi các file CSV trong du_lieu/ theo tên
python3 hoi_quy_chinh_xac/main.py a.csv # chạy với file CSV của mình
python3 -m hoi_quy_chinh_xac.giao_dien  # mở giao diện
```

Với mỗi bộ có nghiệm duy nhất, `main.py` ghi thêm `<tên>.smt2` và `<tên>.lean` vào `hoi_quy_chinh_xac/chung_minh/` để đưa cho Z3 và Lean kiểm lại. Git bỏ qua các file này.

Cài xong thì gọi được thư viện từ bất kỳ thư mục nào:

```python
from hoi_quy_chinh_xac import du_hang_cot, hoi_quy, kiem_chung

rows = [["0", "1"], ["1", "2"], ["2", "2"], ["3", "4"]]   # mỗi hàng: x, y
du_hang_cot(rows)                                         # True: nghiệm tối ưu là duy nhất
w = hoi_quy(rows)                                         # [Fraction(9, 10), Fraction(9, 10)]
kiem_chung(rows, w)                                       # True: w đúng là nghiệm tối ưu
```

Dữ liệu nằm trong file CSV thì đọc bằng `doc("ten_file.csv")`, cũng import từ `hoi_quy_chinh_xac`. Mảng số nguyên hoặc `float64` của numpy cũng đưa thẳng vào được.

File CSV cần:

- Dòng đầu là tiêu đề, ví dụ `x,y`. Thiếu tiêu đề thì chương trình báo lỗi, không lặng lẽ bỏ mất điểm đầu tiên.
- Các cột cách nhau bằng dấu phẩy, cột cuối là y.
- Số viết dạng `0.1`, `1/3`, `-2` hoặc `2.5e-4`, số mũ nhiều nhất là 999.

### Docker

Không muốn cài Python, Z3 và tkinter thì dùng Docker. Cài [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows, macOS) hoặc Docker Engine (Linux), rồi chạy ở thư mục gốc của repo:

```bash
docker compose up                         # mở giao diện ở http://127.0.0.1:6080
docker compose run --rm hoi-quy bao-cao   # in báo cáo của main.py
docker compose run --rm hoi-quy test      # chạy mọi test, có Z3 thật và cửa sổ thật
```

Lần đầu mất vài phút để tải và dựng ảnh, khoảng 1 GB. Sửa code xong thì thêm `--build` để dựng lại. Ảnh chạy được trên cả máy Intel lẫn máy ARM như Mac chip Apple.

- Giao diện hiện trong trình duyệt và chỉ máy đang chạy Docker mở được. Gõ `thoat` trong cửa sổ hoặc bấm Ctrl+C ở terminal để dừng.
- Muốn xem dữ liệu của mình thì bỏ file CSV vào `hoi_quy_chinh_xac/du_lieu/` rồi chạy lại `docker compose up`.
- File cho Z3 và Lean mà `bao-cao` ghi ra nằm lại trên máy, trong `hoi_quy_chinh_xac/chung_minh/`. Hai CSV trùng tên thì file của bộ sau có thêm `_2`.
- Ảnh có Z3 nhưng không có Lean, vì riêng Lean đã chiếm 3,3 GB. Gõ `lean` thì chỉ ví dụ 4 điểm có kết quả đã lưu. Ảnh cũng không chứa số liệu NIST.

### M7 – Giao diện

```bash
python3 -m hoi_quy_chinh_xac.giao_dien               # ba ví dụ có sẵn, rồi các CSV trong du_lieu/
python3 -m hoi_quy_chinh_xac.giao_dien a.csv b.csv   # mở thêm file của mình
```

![Trang trước và sau với bộ bậc 3, chụp trên Windows](anh/giao_dien.png)

Cửa sổ dùng như terminal và có ba trang. **Trước và sau** đặt nghiệm `float` cạnh nghiệm của nhóm, các chữ số sai của `float` được gạch chân đỏ. **Từng bước** đi qua từng phép khử Gauss-Jordan bằng phân số. **Chứng minh** chỉ ra vì sao nghiệm là tốt nhất và duy nhất, với đúng các số của bộ đang xem.

| Phím hoặc lệnh | Việc |
|---|---|
| Enter, mũi tên trái | tới bước kế, lùi một bước |
| `1` `2` `3` | đổi trang |
| Tab, `bo 2` | đổi bộ dữ liệu |
| `mo` hoặc Ctrl+O | chọn một file CSV, cột cuối là y |
| `thu 1 1` | thử một nghiệm khác, xem SSE có nhỏ hơn được không |
| `z3`, `lean` | cho Z3 hoặc Lean kiểm lại bộ đang xem, kèm nguyên văn đã đưa cho nó |
| Ctrl và +, −, 0 hoặc lăn chuột | cỡ chữ |
| F11 | toàn màn hình, chữ to lên cho máy chiếu. Esc để thoát. |
| `giup`, `thoat` | danh sách lệnh, đóng cửa sổ |

Trên macOS, dùng Cmd thay cho Ctrl trong bảng trên và Ctrl Cmd F thay cho F11. Riêng lăn chuột thì vẫn giữ Ctrl.

Cửa sổ dùng `tkinter` của thư viện chuẩn. Trên Windows và macOS, bộ cài từ python.org đã kèm sẵn. Python của Homebrew cần thêm `brew install python-tk@3.14` (đổi 3.14 thành phiên bản đang dùng). Trên Ubuntu cần `sudo apt install python3-tk`.

Z3 và Lean chạy ở nền nên trong lúc chờ vẫn dùng cửa sổ bình thường. Z3 có 30 giây, Lean có 300 giây, quá giờ thì trang ghi là chưa kiểm. Trên máy chưa cài, ví dụ 4 điểm hiện kết quả nhóm đã lưu nếu mã SHA-256 còn khớp, các bộ khác ghi là chưa kiểm.

### M6 – Đối chiếu với float và kiểm tra khi đổi thang

```bash
python3 -m hoi_quy_chinh_xac.doi_chieu_float
python3 -m hoi_quy_chinh_xac.doi_chieu_chuan_hoa
```

Có thể thêm một hoặc nhiều đường dẫn CSV sau tên mô-đun, chẳng hạn `examples/sample.csv`. Cột cuối là `y`. Khi không truyền đường dẫn, mỗi lệnh chạy ba ví dụ dưới đây trước, rồi đọc tất cả CSV trong `hoi_quy_chinh_xac/du_lieu/` theo thứ tự tên. Khi có đường dẫn, chương trình chỉ chạy các file được chỉ định.

Cả hai lệnh lấy **nghiệm Fraction trên dữ liệu gốc** làm mốc. `doi_chieu_float` so nghiệm `float` thô với mốc này. `doi_chieu_chuan_hoa` giải thêm bài toán sau khi đổi thang, rồi đưa các hệ số về thang gốc để so với cùng một mốc.

Mỗi nghiệm có tổng bình phương sai số (SSE) và kết quả `kiem_chung`. Giá trị `True` nghĩa là Xᵀ(Xw − y) bằng 0 chính xác. Khi đánh giá nghiệm `float`, chương trình dùng `Fraction` để giữ nguyên giá trị nhị phân của từng hệ số. Bảng in độ lệch tuyệt đối, độ lệch phần trăm theo trị tuyệt đối của hệ số mốc, độ lệch dự đoán lớn nhất và chênh lệch SSE. Phần trăm không xác định khi hệ số mốc bằng 0. Khi in, chương trình rút gọn các số dài còn 15 chữ số có nghĩa và thêm dấu ≈. Các cột độ lệch giữ 7 chữ số có nghĩa.

#### Ba ví dụ có sẵn

1. **Bốn điểm** của `main.py` cho `w₀ = w₁ = 9/10` và SSE bằng `7/10`. Nghiệm `float` thô chỉ lệch tối đa `3.552714e-16` ở các hệ số nhưng vẫn có `kiem_chung = False`.
2. **Đa thức bậc 3 theo năm** dùng 26 giá trị `y` có nhiễu từ năm 2000 đến 2025. Dãy này được tạo một lần với `random.Random(2027)`, làm tròn đến hai chữ số thập phân rồi lưu cố định trong `vi_du_bac_ba()`. Ba cột đầu vào là năm, năm² và năm³. Do có nhiễu, SSE nhỏ nhất trên bộ này bằng `36894913039/1560780000` (≈ 23,63877).
3. **Bốn điểm dịch thêm 10⁹** có `x` từ 10⁹ đến 10⁹ + 3. Hệ phương trình dùng `float` thô có chốt bằng 0. Chương trình vẫn in nghiệm chính xác `[-8999999991/10, 9/10]` và SSE bằng `7/10`. Bản chuẩn hóa tiếp tục giải được bằng `float`.

Trên ví dụ bậc 3, cả hai lần giải bằng `Fraction` đều cho cùng bộ hệ số trên thang gốc.

```text
w = [133784093447/37700, -828323102899/156078000, 8975281/3393000, -22861/52026000]
```

| Nghiệm trên ví dụ bậc 3 | w₀ | Độ lệch w₀ so với mốc | SSE | `kiem_chung` |
|---|---:|---:|---:|---|
| `Fraction` gốc và sau chuẩn hóa | `133784093447/37700` | 0% | `36894913039/1560780000` | `True` |
| `float` thô | `2258630.592618644` | 36,35239% | ≈ 23,70914 | `False` |
| `float` sau chuẩn hóa | `3549066.949726185` | 0,01175817% | ≈ 23,63877 | `False` |

Sau chuẩn hóa, SSE của nghiệm `float` vẫn cao hơn mức tối thiểu khoảng `7.362496e-9`. Hai giá trị trông giống nhau khi làm tròn đến năm chữ số thập phân.

#### Cách đổi thang

Với mỗi cột đầu vào, đặt `aⱼ = min(xⱼ)` và `sⱼ = max(xⱼ) − aⱼ`. Chương trình đưa `zⱼ = (xⱼ − aⱼ) / sⱼ` về [0, 1] và giữ nguyên `y`. Từ các hệ số `b` trên thang mới, chương trình tính lại `wⱼ = bⱼ / sⱼ` và `w₀ = b₀ − Σ aⱼwⱼ`. Với `float`, phép cộng này dùng `math.fsum` để tránh khác biệt giữa các phiên bản Python. Hai nghiệm `Fraction` phải trùng tuyệt đối. Mức cải thiện của `float` tùy dữ liệu.

Chương trình bỏ qua bộ thiếu hạng vì nghiệm không duy nhất. Nếu riêng phép giải `float` thất bại, chương trình báo nguyên nhân và tiếp tục. CSV hỏng hoặc nghiệm `Fraction` sai sau quy đổi khiến chương trình trả mã 1 sau khi xử lý các file còn lại.

### M8 – Kiểm tra tính tối ưu duy nhất bằng Z3

Với nghiệm đề xuất `w`, chương trình hỏi Z3 **có bộ hệ số thực `v ≠ w` nào thỏa `SSE(v) ≤ SSE(w)` không?** Z3 tính cả hai tổng bình phương sai số từ các hàng dữ liệu trong file SMT-LIB.

| Trả lời | Kết luận |
|---|---|
| `unsat` | Không có `v` như vậy. `w` là nghiệm tối ưu duy nhất. |
| `sat` | Có `v` khác cho SSE nhỏ hơn hoặc bằng. Có thể `w` chưa tối ưu, hoặc có nhiều nghiệm cùng đạt mức tối thiểu. |
| `unknown` | Z3 chưa kết luận được. |

#### Cài Z3

Trên Ubuntu, cài bằng trình quản lý gói.

```bash
sudo apt-get update
sudo apt-get install -y z3
```

Trên Windows, tải bản ZIP cho Windows phù hợp với máy từ [Z3 4.13.3](https://github.com/Z3Prover/z3/releases/tag/z3-4.13.3). Giải nén, thêm thư mục `bin` chứa `z3.exe` vào biến môi trường `Path`, rồi mở lại PowerShell. Không cần cài gói Z3 của Python.

Trên macOS, tải và giải nén bằng terminal. Mac chip Intel thì đổi `arm64` thành `x64`. Lệnh `export` chỉ có tác dụng trong cửa sổ terminal đó.

```bash
curl -fLO https://github.com/Z3Prover/z3/releases/download/z3-4.13.3/z3-4.13.3-arm64-osx-13.7.zip
unzip z3-4.13.3-arm64-osx-13.7.zip
export PATH="$PWD/z3-4.13.3-arm64-osx-13.7/bin:$PATH"
```

#### Chạy ví dụ 4 điểm

Từ thư mục gốc, chạy các lệnh sau. Trên Windows dùng `python` thay cho `python3`.

```bash
z3 -version
python3 -m hoi_quy_chinh_xac.sinh_smt2
z3 hoi_quy_chinh_xac/z3/toi_uu.smt2
python3 -m pytest -v -k "test_z3_ or test_smt2_"
```

Lệnh thứ hai sinh `hoi_quy_chinh_xac/z3/toi_uu.smt2` cho `w = [9/10, 9/10]`, chạy Z3 và ghi `ket_qua.txt` cùng thư mục. Báo cáo ghi tên file, SHA-256 sau khi đổi CRLF thành LF, phiên bản Z3, ngày chạy theo giờ Việt Nam và câu trả lời. Lệnh thứ ba kiểm tra lại trực tiếp file vừa sinh. Kết quả của ví dụ là `unsat`.

Mô-đun chỉ trả mã 0 khi nhận `unsat`. Khi thiếu Z3 hoặc quá 60 giây, chương trình báo “chưa kiểm”, trả mã 1 và giữ nguyên báo cáo cũ. Khi thiếu Z3, Pytest bỏ qua các test gọi Z3 thật, vẫn kiểm tra phần sinh văn bản và xử lý báo cáo.

Với dữ liệu khác, `sinh_smt2(rows, w)` trả văn bản SMT-LIB. Mỗi hệ số được đổi bằng `Fraction(x)`, nên hệ số `float` giữ nguyên giá trị nhị phân. Đưa văn bản đó cho `chay_z3(noi_dung, giay=60)` để nhận cặp `(câu trả lời, phiên bản)`. Cả hai hàm nằm trong `hoi_quy_chinh_xac.sinh_smt2`. Trên Windows, Z3 không mở được file nằm trong thư mục có dấu tiếng Việt, nên `chay_z3` đưa thẳng nội dung thay vì đưa tên file. Lệnh thứ ba ở trên đưa tên file, nên chỉ chạy được khi đường dẫn không dấu.

### M9 – Lean 4

Tải [elan](https://github.com/leanprover/elan/releases/tag/v4.5.0) cho hệ điều hành của máy, giải nén và chạy `./elan-init -y --default-toolchain none` (Windows dùng `.\elan-init.exe` với cùng tham số). Mở lại terminal, kích hoạt môi trường Python của dự án rồi chạy từ thư mục gốc. Lean chiếm khoảng 3,3 GB ổ đĩa.

```bash
elan toolchain install leanprover/lean4:v4.37.1
python -m hoi_quy_chinh_xac.sinh_lean
python -m pytest -v -rs hoi_quy_chinh_xac/test_lean.py
```

`sinh_lean.py` ghi chứng minh cho ví dụ 4 điểm vào `hoi_quy_chinh_xac/lean/ToiUu.lean`. Lean kiểm tra phép tính trên số hữu tỉ và hai định lý `toi_uu`, `duy_nhat`. Chương trình chỉ báo đạt khi Lean thoát mã 0 và cả hai danh sách `#print axioms` chỉ chứa các tiên đề chuẩn sau.

- `propext` cho phép coi hai mệnh đề tương đương là bằng nhau.
- `Classical.choice` cho phép chọn một phần tử của một kiểu đã biết là không rỗng.
- `Quot.sound` cho biết hai phần tử tương đương có cùng ảnh trong kiểu thương.

Kết quả lưu trong `lean/ket_qua.txt`. Khi thiếu Lean, Lean không khởi động được hoặc quá 300 giây, lệnh báo “chưa kiểm”, trả mã 1 và giữ nguyên báo cáo cũ.

Chạy lệnh `elan toolchain install` ở trên trước khi gõ `lean` trong giao diện. Bỏ qua bước này thì lúc gõ `lean`, elan mới bắt đầu tải 661 MB và dễ quá 300 giây.

### M10 – Đối chiếu với kết quả NIST

Chạy các lệnh sau ở thư mục gốc sau khi cài thư viện. Cách tải trên Windows bằng `curl.exe`, trích dẫn, ngày tải và mã SHA-256 nằm trong [NGUON.md](hoi_quy_chinh_xac/du_lieu/NGUON.md).

```bash
goc=hoi_quy_chinh_xac/du_lieu/goc
mkdir -p "$goc"
for bo in Norris Longley Filip; do
  curl -fSL --retry 3 -o "$goc/$bo.dat" "https://www.itl.nist.gov/div898/strd/lls/data/LINKS/DATA/$bo.dat"
done
python3 -m hoi_quy_chinh_xac.doi_nist
python3 -m pytest -v -k test_nist_
python3 -m hoi_quy_chinh_xac.main
python3 -m hoi_quy_chinh_xac.doi_chieu_float
```

`doi_nist` kiểm tra SHA-256 trên từng file gốc rồi đọc phạm vi dòng trong mục Data. Chương trình chuyển y xuống cuối, giữ nguyên cách viết các số đầu vào và dùng `Fraction` để tính thêm x² đến x¹⁰ cho Filip. Nếu một bộ lỗi, chương trình vẫn xử lý hai bộ còn lại rồi trả mã 1.

**Kết quả chạy trên ba bộ StRD.** Với mỗi bộ, `kiem_chung` trả về `True` cho nghiệm `Fraction`. Ba test đọc trực tiếp các hệ số, tổng bình phương sai số (SSE) và R² từ mục Certified Values trong file gốc. Cả 20 hệ số, tính cả hệ số chặn, 3 SSE và 3 R² đều khớp khi làm tròn đến 15 chữ số có nghĩa.

| Bộ | Số điểm | Hệ số khớp NIST | SSE của Fraction, khớp NIST | Độ lệch hệ số lớn nhất của float thô | Chênh lệch SSE |
|---|---:|---:|---:|---:|---:|
| Norris | 36 | 2/2 | `26.6173985294224` | `1.190897e-14` | `6.272300e-26` |
| Longley | 16 | 7/7 | `836424.055505915` | `0.02177948` | `5.572260e-11` |
| Filip | 82 | 11/11 | `0.000795851382172941` | `2590.942` | `0.0002691352` |

Hai cột cuối đo độ lệch tuyệt đối của nghiệm `float` thô so với `Fraction` trên cùng dữ liệu. Trên Filip, SSE của `float` thô cao hơn mức tối thiểu **33,82%**. Độ lệch dự đoán lớn nhất trên 82 điểm là `0.004662846`.

Khi thiếu CSV, Pytest bỏ qua test của riêng bộ đó. Để kiểm đủ M10, tìm ba dòng `test_nist_norris`, `test_nist_longley` và `test_nist_filip` có trạng thái `PASSED` trong kết quả `pytest -v`.

File gốc và CSV chỉ dùng tại máy chạy. [Bản quyền NIST](https://www.nist.gov/srd/public-law) thuộc U.S. Secretary of Commerce. Giấy phép MIT của repo không áp dụng cho các số liệu này. Git bỏ qua cả thư mục `goc/` và ba CSV. Chỉ đóng gói để phát hành từ bản sao sạch, vì cấu hình đóng gói có thể thu cả CSV cục bộ.

### M12 – Đánh giá mô hình và chọn bậc

```bash
python3 -m hoi_quy_chinh_xac.danh_gia               # bốn điểm, bộ 26 năm, rồi các CSV trong du_lieu/
python3 -m hoi_quy_chinh_xac.danh_gia a.csv b.csv   # chỉ chạy các file của mình
```

Với mỗi bộ, lệnh in SSE, MSE, R² và MSE kiểm chéo của mô hình đã cho. Khi các biến là x, x², x³, … của cùng một x và có từ 10 điểm trở lên, lệnh còn chọn bậc đa thức:

1. Để dành 1/5 số điểm làm tập kiểm tra.
2. Trên các điểm còn lại, kiểm chéo 5 phần cho từng bậc từ 1 tới 12. Bậc có MSE nhỏ nhất thắng, bằng nhau thì lấy bậc nhỏ hơn.
3. Giải lại ở bậc đó trên cả tập huấn luyện, rồi chấm một lần trên tập kiểm tra.

Điểm được chia theo số thứ tự (i mod 5), không bốc ngẫu nhiên, nên chạy lại luôn ra cùng kết quả. Mọi điểm số tính bằng `Fraction`, kể cả khi chấm nghiệm `float`.

Bộ 26 năm sinh từ một đa thức bậc 3 cộng nhiễu, nên bậc đúng là 3. Cùng một cách chia, giải bằng `Fraction` chọn bậc 3 còn giải bằng `float` chọn bậc 6. Trên tập kiểm tra, MSE của hai mô hình là 1,20 và 1,09. Ở bộ này, làm tròn khiến `float` chọn sai dạng mô hình chứ không làm dự đoán kém đi.

| Bộ NIST | R² của Fraction, khớp NIST | Bậc Fraction chọn | Bậc float chọn |
|---|---:|---:|---:|
| Norris | `0.999993745883712` | 1 | 1 |
| Longley | `0.995479004577296` | không chọn, vì có sáu biến khác nhau | |
| Filip | `0.99672741618562` | 9 | 11 |

NIST dùng bậc 10 cho Filip. Kiểm chéo có thể chọn khác, vì nó chỉ học từ một phần số điểm.

## Cấu trúc dự án

Thư mục `hoi_quy_chinh_xac/` chứa phần triển khai của nhóm. Trong bảng dưới, ✅ đánh dấu các file đã có mã. Các file còn lại **đang rỗng (0 byte)**.

```
MA_GIA.md               mã giả của mọi thuật toán, ghi rõ ứng với hàm nào
pyproject.toml          cấu hình đóng gói (pip) và Pytest
Dockerfile              ảnh có sẵn Python, Z3, tkinter và màn hình ảo
compose.yaml            ba lệnh Docker: giao diện, báo cáo, test
docker/                 script khởi động và trang web hiện giao diện
hoi_quy_chinh_xac/
├─ __init__.py          các hàm chính của thư viện
├─ giai_he.py           lõi
├─ hoi_quy.py           lõi
├─ nhap_du_lieu.py      CSV → Fraction
├─ main.py              chạy tất cả
├─ giao_dien.py         cửa sổ kiểu terminal (tkinter)
├─ trang.py             phần tính và nội dung các trang của giao diện
├─ chung_chi.py         Xᵀe == 0, hạng đủ
├─ sinh_smt2.py         sinh SMT-LIB và chạy Z3
├─ sinh_lean.py         sinh chứng minh và chạy Lean 4
├─ test_lean.py         kiểm tra sinh_lean.py và các chứng minh
├─ doi_nist.py         kiểm SHA-256 và đổi file StRD sang CSV
├─ doi_chieu_float.py   chính xác vs float
├─ doi_chieu_chuan_hoa.py  thô vs chuẩn hóa
├─ danh_gia.py          MSE, R², kiểm chéo, chọn bậc đa thức
├─ kiem_rang_buoc.py    không if, chỉ stdlib
├─ kiem_tra.py          test riêng của nhóm (Pytest)
├─ test_trang.py, test_giao_dien.py   test của giao diện
├─ du_lieu/
│  ├─ NGUON.md          nguồn, ngày tải, mã SHA-256 và cách tải
│  ├─ goc/              ba file .dat của NIST (chỉ có ở máy chạy)
│  └─ norris.csv, longley.csv, filip.csv (tạo tại máy chạy)
├─ chung_minh/          main.py ghi <tên>.smt2 và <tên>.lean vào đây (chỉ có ở máy chạy)
├─ z3/
│  ├─ toi_uu.smt2       câu hỏi về nghiệm của ví dụ 4 điểm
│  └─ ket_qua.txt       SHA-256, phiên bản Z3, ngày chạy và câu trả lời
└─ lean/                chỉ dùng lõi Lean 4
   ├─ lean-toolchain    phiên bản Lean cho elan
   ├─ ToiUu.lean        định lý tổng quát và ví dụ 4 điểm
   └─ ket_qua.txt       SHA-256, phiên bản Lean, ngày chạy và kết luận
```

### Trạng thái và phân công

| File (trong `hoi_quy_chinh_xac/`) | Trạng thái |
|---|---|
| `__init__.py` | ✅ hoàn thành (2026-12-27 15:23) | 
| `giai_he.py` | ✅ hoàn thành (2026-12-23 20:21) | 
| `hoi_quy.py` | ✅ hoàn thành (2026-12-27 15:23) | 
| `nhap_du_lieu.py` | ✅ hoàn thành (2026-12-28 12:04) | 
| `main.py` | ✅ hoàn thành (2026-12-29 00:13) |
| `giao_dien.py`, `trang.py` | ✅ hoàn thành (2026-12-29 00:13) |
| `test_giao_dien.py`, `test_trang.py` | ✅ hoàn thành (2026-12-29 00:13) |
| `chung_chi.py` | ✅ hoàn thành (2026-12-27 15:23) | 
| `sinh_smt2.py` | ✅ hoàn thành (2026-12-29 00:13) |
| `sinh_lean.py`, `test_lean.py` | ✅ hoàn thành (2026-12-29 00:13) |
| `doi_nist.py` | ✅ hoàn thành (2026-12-28 19:04) |
| `doi_chieu_float.py` | ✅ hoàn thành (2026-12-29 22:42) |
| `doi_chieu_chuan_hoa.py` | ✅ hoàn thành (2026-12-28 16:07) |
| `danh_gia.py` | ✅ hoàn thành (2026-12-29 22:42) |
| `kiem_rang_buoc.py` | ✅ hoàn thành (2026-12-28 12:04) | 
| `kiem_tra.py` | ✅ hoàn thành (2026-12-29 22:42) |
| `du_lieu/NGUON.md` | ✅ hoàn thành (2026-12-28 19:04) |
| `z3/toi_uu.smt2` | ✅ hoàn thành (2026-12-28 21:09) |
| `z3/ket_qua.txt` | ✅ hoàn thành (2026-12-28 21:09) |
| `lean/ToiUu.lean`, `lean/lean-toolchain` | ✅ hoàn thành (2026-12-28 22:35) |
| `lean/ket_qua.txt` | ✅ hoàn thành (2026-12-28 22:47) |

Thời gian hoàn thành là giờ Việt Nam (UTC+7) của commit cuối cùng sửa file đó trên `main`.

Kết quả chấm thật của từng file: xem mục [Chấm tự động (CI)](#chấm-tự-động-ci).

### Quy ước chung
- Không dùng `if` / `elif` / `else`, kể cả `if` một dòng, `if` trong comprehension và `match` (theo cây trên, `kiem_rang_buoc.py` dùng để kiểm tra).
- Không dùng dict hay set: không viết `{'a': 1}`, `{1, 2}`, `{}`, dict comprehension hay set comprehension, và không gọi `dict()`, `set()`, `frozenset()`. Riêng `hash()` thì được dùng.
- Chỉ dùng thư viện chuẩn Python và gói nội bộ của dự án (`hoi_quy_chinh_xac`, `rational_regression`). Cả `kiem_rang_buoc.py` và CI đều cho phép `import json`. Vẫn cấm gọi API.
- Pytest là **ngoại lệ duy nhất** ngoài thư viện chuẩn: chỉ dùng để chạy test, không file nào được import nó.
- File trong khung import nhau theo tên gói: `from hoi_quy_chinh_xac.giai_he import giai`, không viết `from giai_he import giai`. Cả `kiem_rang_buoc.py` và CI đều bắt lỗi này.
- Cùng dữ liệu luôn cho cùng kết quả.

CI kiểm hai quy tắc đầu và các lệnh `import` trong các file Python đã có mã thuộc danh sách `DAC_TA` của `cong_cu/cham.py`, cùng các file `.py` nằm ngay trong `cong_cu/`, `tests/` và `rational_regression/`. CI không kiểm việc gọi API hay tính lặp lại của kết quả.

Thư mục `lean/` dùng Lean 4.37.1 theo `lean-toolchain`, không cần Mathlib hay `lakefile`.

## Chấm tự động (CI)

Mỗi lần push lên `main` hoặc mở, cập nhật pull request, GitHub Actions chạy năm mục:

| Mục | Máy | Việc |
|---|---|---|
| Chấm từng file | Ubuntu, Python 3.10 và 3.14 | cài gói, tải số liệu NIST, chấm từng file, chạy mọi test |
| Windows | Windows Server 2025, Python 3.10 và 3.14 | cài gói, chấm từng file, chạy mọi test |
| macOS | macOS 26, Python 3.13 (Tk 8.6) và 3.14 (Tk 9) | như Windows, thêm Lean 4 |
| Docker | máy Intel và máy ARM | dựng ảnh, in báo cáo và ghi file cho Z3, Lean ra máy, chạy mọi test trong ảnh, mở giao diện |
| Lean 4 kiểm chứng minh | Ubuntu, Windows | biên dịch chứng minh, chạy `test_lean.py` với cả ba bộ NIST |

Z3 4.13.3 chạy thật trên cả ba hệ điều hành và trong Docker. Cửa sổ giao diện cũng được mở và bấm phím thật, riêng Linux và Docker mở trên màn hình ảo. Để CI không tự đỏ khi code không đổi, phiên bản hệ điều hành, Z3, Lean, Pytest và ảnh nền Docker được ghi cố định, và Z3, elan tải về phải khớp mã SHA-256. Riêng Python lấy bản vá mới nhất của từng nhánh. Khi trang NIST không truy cập được, các test cần số liệu đó được bỏ qua, phần còn lại vẫn chạy.

GitHub có lúc thiếu máy macOS nên mục macOS phải chờ lâu, có khi bị huỷ. Khi đó mở lần chạy và bấm **Re-run failed jobs**.

Bảng kết quả chấm hiện ở trang Summary của lần chạy (tab **Actions**). Chạy trên máy cũng được: `python3 cong_cu/cham.py` (cần Python ≥ 3.10; Z3 và Pytest không bắt buộc).

| Kết quả | Nghĩa |
|---|---|
| chưa code | file còn rỗng, không tính lỗi |
| đạt | đúng quy tắc chung và đúng đặc tả |
| lỗi | sai quy tắc hoặc sai đặc tả; cột ghi chú cho biết chỗ sai |
| bỏ qua | máy chưa cài Z3 hoặc Pytest nên chưa chấm phần đó (CI có cài sẵn) |

CI đỏ **không chặn merge**: đỏ thì sửa tới khi xanh.

Ngoài từng file, CI còn kiểm danh sách khoá file, test của bản tham khảo, và quy tắc chung cho `cong_cu/`, `tests/`, `rational_regression/`.

### Đặc tả từng file

Mọi file `.py` phải qua quy tắc chung trước, rồi mới kiểm đặc tả. Lõi hồi quy dùng `Fraction` cho dữ liệu và kết quả. Riêng M6 dùng thêm `float` để đối chiếu.

| File | Phải có |
|---|---|
| `__init__.py` | `from hoi_quy_chinh_xac import doc, du_hang_cot, giai, hoi_quy, kiem_chung` phải dùng được |
| `giai_he.py` | `giai(A, b)`: giải A·w = b, trả list `Fraction`. `phan_so(x)`: đổi mọi số vào thành `Fraction`, kể cả số nguyên 64 bit của numpy |
| `hoi_quy.py` | `hoi_quy(rows)` nhận các hàng x₁ … xₖ, y và trả w = [hệ số chặn, w₁, …, wₖ]. Các hàng khác số cột gây lỗi `ValueError`. |
| `nhap_du_lieu.py` | `doc(tep)` bỏ qua dòng trống, đọc các ô dữ liệu thành `Fraction`. File thiếu tiêu đề, hàng sai số cột hoặc ô không phải số thì báo `ValueError` kèm số dòng. `doc_so(chu)` đổi một ô, từ chối số mũ từ 1000 trở lên. |
| `main.py` | Khi không có tham số, giải và kiểm chứng ví dụ 4 điểm trước các CSV trong `du_lieu/`, báo nghiệm có duy nhất không, ghi file cho Z3 và Lean vào `chung_minh/`, kiểm quy tắc của nhóm rồi chạy `kiem_tra.py`. Thêm tên file CSV sau lệnh để thử dữ liệu khác. Thoát với mã 1 khi có phần chưa đạt. |
| `trang.py` | Các trang trả về chữ nên không cần cửa sổ để kiểm. Trang 1 có nghiệm của cả hai bên kèm kết quả kiểm chứng, bước khử cuối trùng nghiệm, trang 3 có Xᵀr = 0. Lệnh `z3` và `lean` chạy ở luồng riêng cho bộ đang xem. |
| `giao_dien.py` | Nạp được cả khi máy thiếu `tkinter`. Mọi kiểu chữ trong `trang.py` đều có màu. |
| `chung_chi.py` | `kiem_chung(rows, w)` trả `True` khi và chỉ khi Xᵀ(Xw − y) = 0 chính xác. Nếu `w` sai số phần tử, hàm báo `AssertionError`. `du_hang_cot(rows)` kiểm tra các cột của X, kể cả cột 1 ứng với hệ số chặn, có độc lập tuyến tính hay không. Nghiệm tối ưu là duy nhất khi và chỉ khi X đủ hạng cột. |
| `sinh_smt2.py` | `sinh_smt2(rows, w)` sinh câu hỏi về tính tối ưu duy nhất. `chay_z3(noi_dung, giay=60)` trả câu trả lời và phiên bản Z3. |
| `sinh_lean.py` | `sinh_lean(rows, w)` sinh văn bản chứng minh tính tối ưu duy nhất. `chay_lean(noi_dung, giay=300)` trả kết luận, phiên bản và đầu ra của Lean. |
| `doi_nist.py` | Kiểm SHA-256 và chuyển đổi từng bộ độc lập. Pytest kiểm tra bằng dữ liệu tự tạo và đối chiếu với NIST khi có CSV. |
| `doi_chieu_float.py`, `doi_chieu_chuan_hoa.py` | Chạy ba ví dụ trước các CSV trong `du_lieu/` khi không có tham số. |
| `danh_gia.py` | `mse(rows, w)` và `r2(rows, w)` chấm điểm một nghiệm. `chia_tap(rows, k, phan)` chia theo số thứ tự, `mse_kiem_cheo(rows, k)` kiểm chéo, `chon_bac(rows, k, bac_max)` trả bậc tốt nhất và bảng điểm. Mọi kết quả là `Fraction`. |
| `kiem_tra.py` | các hàm `test_…` dùng `assert`; Pytest phải tìm thấy ít nhất một hàm và mọi test đều đạt |
| `kiem_rang_buoc.py` | `kiem_tra_tep(duong_dan)`: trả danh sách vi phạm, rỗng nếu file sạch |
| `z3/toi_uu.smt2` | bài toán Z3 cho ví dụ 4 điểm |
| `lean/ToiUu.lean` | chứng minh Lean cho ví dụ 4 điểm |

`du_lieu/NGUON.md` không được chấm. CI **Chấm từng file** kiểm nội dung file Lean. Hai mục **Lean 4 kiểm chứng minh** và **macOS** biên dịch ví dụ 4 điểm và chạy `test_lean.py`.

## Bản tham khảo đã có: `rational_regression/`

Bản cài đặt này đã có sẵn trong repo (kèm test), nằm ngoài khung ở trên. Chỉ `cli.py` được sửa để bỏ dict, theo quy ước chung.

### Phương pháp / Method
Giải hệ phương trình chuẩn `(XᵀX)·β = Xᵀy` bằng khử Gauss–Jordan trên `Fraction`.
Nếu `XᵀX` suy biến (ví dụ có cột trùng lặp / tỉ lệ), chương trình báo `SingularMatrixError`.

### Sử dụng / Usage
CSV có dòng tiêu đề; **cột cuối là y**. Giá trị có thể là số nguyên, thập phân (`0.1` = đúng 1/10) hoặc phân số (`3/4`).

```bash
# Hồi quy tuyến tính (mọi cột trừ cột cuối là biến x1, x2, ...)
python3 -m rational_regression examples/sample.csv --mode linear

# Hồi quy đa thức bậc 2 theo cột đầu tiên
python3 -m rational_regression examples/sample.csv --mode poly --degree 2
```

Ví dụ kết quả / Example output:
```
y = 11/10 + 11/10*x
coefficients:
  intercept = 11/10
  x = 11/10
SSE = 27/10
R^2 = 121/175
```

### Dùng trong Python / Library use
```python
from rational_regression import fit_linear, fit_polynomial
fit_linear([[0], [1], [2]], ["1/3", "7/3", "13/3"])   # [Fraction(1, 3), Fraction(2, 1)]
fit_polynomial([0, 1, 2, 3], [4, 3, "22/5", "37/5"], 2)
```

### Kiểm thử / Tests
```bash
python3 -m unittest discover -s tests -v
```

## Giấy phép

Phát hành theo [giấy phép MIT](LICENSE). Copyright (c) 2026 Ng Duy, Hữu Phước, Phúc Thiện. Ai cũng được dùng, sao chép, sửa và phân phối, kể cả cho mục đích thương mại, miễn là giữ nguyên dòng bản quyền và nội dung giấy phép.
