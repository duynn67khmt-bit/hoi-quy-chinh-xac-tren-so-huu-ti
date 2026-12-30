# Mã giả các thuật toán

Viết theo mã giả của Cambridge IGCSE Computer Science 0478, [bản 2026–2028](https://www.cambridgeinternational.org/Images/697167-2026-2028-syllabus.pdf), trang 35–48. Mỗi mục ghi tên file và tên hàm trong `hoi_quy_chinh_xac/` để đối chiếu với code.

| Mục | Thuật toán | Trong code |
|---|---|---|
| [1](#1-giải-hệ-phương-trình) | Khử Gauss-Jordan | `giai_he.py` |
| [2](#2-hồi-quy) | Lập và giải hệ phương trình chuẩn | `hoi_quy.py` |
| [3](#3-nghiệm-có-duy-nhất-không) | Kiểm tra hạng cột | `chung_chi.py` |
| [4](#4-kiểm-chứng-nghiệm) | Kiểm Xᵀ(Xw − y) = 0 | `chung_chi.py` |
| [5](#5-đọc-file-csv) | Đọc CSV thành phân số | `nhap_du_lieu.py` |
| [6](#6-kiểm-quy-tắc-của-nhóm) | Dò `if`, dict, set, import lạ | `kiem_rang_buoc.py` |
| [7](#7-đối-chiếu-với-float) | Giải bằng `float` rồi đo độ lệch | `doi_chieu_float.py` |
| [8](#8-chuẩn-hoá-dữ-liệu) | Đưa x về [0, 1] rồi đổi nghiệm về thang gốc | `doi_chieu_chuan_hoa.py` |
| [9](#9-hỏi-z3) | Sinh bài toán cho Z3 | `sinh_smt2.py` |
| [10](#10-chứng-minh-bằng-lean-4) | Sinh chứng minh cho Lean 4 | `sinh_lean.py` |
| [11](#11-đổi-số-liệu-nist-sang-csv) | Kiểm mã SHA-256 rồi đổi số liệu | `doi_nist.py` |
| [12](#12-chạy-cả-quy-trình) | Ghép mọi bước lại | `main.py` |
| [13](#13-giao-diện) | Cửa sổ nhận lệnh | `giao_dien.py`, `trang.py` |
| [14](#14-đánh-giá-và-chọn-bậc) | MSE, R², kiểm chéo và chọn bậc đa thức | `danh_gia.py` |
| [15](#15-code-thay-if-bằng-gì) | Cách code tránh `if` | mọi file |

## Cách đọc

- Từ khoá viết hoa bằng tiếng Anh. Tên do nhóm đặt không có dấu, vì chuẩn không cho dùng chữ có dấu. Lời giải thích nằm sau `//`.
- `←` là gán, `=` là so sánh bằng, `<>` là khác.
- `REAL` là phân số chính xác (`Fraction` trong Python), cộng trừ nhân chia không làm tròn. Riêng hàm giải ở mục 7, `REAL` là `float`.
- Mảng đánh số từ 1, nên `W[1]` là hệ số chặn w₀ và `W[2]` là w₁. List trong Python đánh số từ 0.
- Chuẩn cho mỗi thủ tục tối đa ba tham số, nên các bảng số nằm ở biến chung, có chỗ kết quả ghi đè lên đầu vào. Code thì trả về kết quả mới, không sửa đầu vào.
- Vài phép tính được gộp cho gọn, ví dụ mục 4 dùng lại phần dư để tính SSE. Kết quả vẫn giống code.
- `CALL BaoLoi("…")` dừng việc đang làm và báo lý do. Chuẩn không có lệnh này, trong Python đó là ném lỗi.
- Chữ nằm giữa `<` và `>` trong lệnh `OUTPUT` mô tả phần lặp lại cho từng hệ số hoặc từng điểm.
- Mã giả có `IF`, còn code của nhóm thì không. [Mục 15](#15-code-thay-if-bằng-gì) cho biết code viết thay bằng gì.

Ví dụ xuyên suốt là bốn điểm (0, 1), (1, 2), (2, 2), (3, 4). Mọi con số trong các ví dụ lấy từ lần chạy thật.

## Biến chung

```
DECLARE N : INTEGER                            // số điểm dữ liệu
DECLARE P : INTEGER                            // số hệ số của mô hình, kể cả hệ số chặn
DECLARE SoO : ARRAY[1:100] OF INTEGER          // số ô của từng hàng dữ liệu
DECLARE DuLieu : ARRAY[1:100, 1:13] OF REAL    // mỗi hàng gồm x1, x2, … và y ở ô cuối
DECLARE X : ARRAY[1:100, 1:14] OF REAL         // cột 1 toàn số 1, các cột sau là x1, x2, …
DECLARE Y : ARRAY[1:100] OF REAL
DECLARE A : ARRAY[1:13, 1:13] OF REAL          // vế trái của hệ phương trình
DECLARE B : ARRAY[1:13] OF REAL                // vế phải của hệ phương trình
DECLARE M : ARRAY[1:100, 1:14] OF REAL         // ma trận đang khử
DECLARE Nghiem : ARRAY[1:13] OF REAL           // nghiệm của hệ phương trình
DECLARE W : ARRAY[1:13] OF REAL                // hệ số của mô hình
DECLARE SoHeSo : INTEGER                       // số phần tử của W
DECLARE PhanDu : ARRAY[1:100] OF REAL          // r = Xw - y
```

Kích thước mảng đủ cho bộ lớn nhất của nhóm (Filip, 82 điểm) và đa thức bậc 12 ở mục 14 (13 hệ số). Code dùng list nên không có giới hạn này.

## 1. Giải hệ phương trình

Trong code: `giai_he.py`, các hàm `ghep`, `chon_chot`, `chia_hang`, `tru_hang` và `giai`.

- **Vào:** ma trận vuông `A`, vế phải `B`, số ẩn `SoAn`.
- **Ra:** `Nghiem` sao cho A · Nghiem = B, đúng tuyệt đối.

```
PROCEDURE Giai(SoAn : INTEGER)
    DECLARE I : INTEGER
    CALL Ghep(SoAn)
    CALL KhuGaussJordan(SoAn)
    FOR I ← 1 TO SoAn
        Nghiem[I] ← M[I, SoAn + 1]
    NEXT I
ENDPROCEDURE

PROCEDURE KhuGaussJordan(SoAn : INTEGER)
    DECLARE C : INTEGER
    DECLARE I : INTEGER
    FOR C ← 1 TO SoAn
        CALL DoiHang(C, ChonChot(C, SoAn), SoAn + 1)
        CALL ChiaHang(C, SoAn + 1)
        FOR I ← 1 TO SoAn
            IF I <> C
              THEN
                CALL TruHang(I, C, SoAn + 1)
            ENDIF
        NEXT I
    NEXT C
ENDPROCEDURE
```

Các thao tác trên ma trận `M`:

```
// Ghép thành ma trận mở rộng [A | B]
PROCEDURE Ghep(SoAn : INTEGER)
    DECLARE I : INTEGER
    DECLARE J : INTEGER
    FOR I ← 1 TO SoAn
        FOR J ← 1 TO SoAn
            M[I, J] ← A[I, J]
        NEXT J
        M[I, SoAn + 1] ← B[I]
    NEXT I
ENDPROCEDURE

// Hàng có trị tuyệt đối lớn nhất ở cột C, tính từ hàng C trở xuống
FUNCTION ChonChot(C : INTEGER, SoHang : INTEGER) RETURNS INTEGER
    DECLARE HangChot : INTEGER
    DECLARE I : INTEGER
    HangChot ← C
    FOR I ← C + 1 TO SoHang
        IF TriTuyetDoi(M[I, C]) > TriTuyetDoi(M[HangChot, C])
          THEN
            HangChot ← I
        ENDIF
    NEXT I
    RETURN HangChot
ENDFUNCTION

PROCEDURE DoiHang(C : INTEGER, HangChot : INTEGER, SoCot : INTEGER)
    DECLARE Tam : REAL
    DECLARE J : INTEGER
    FOR J ← 1 TO SoCot
        Tam ← M[C, J]
        M[C, J] ← M[HangChot, J]
        M[HangChot, J] ← Tam
    NEXT J
ENDPROCEDURE

// Chia hàng C cho ô chốt, để ô chốt bằng 1
PROCEDURE ChiaHang(C : INTEGER, SoCot : INTEGER)
    DECLARE Chot : REAL
    DECLARE J : INTEGER
    Chot ← M[C, C]
    IF Chot = 0.0
      THEN
        CALL BaoLoi("ma trận suy biến, hệ không có nghiệm duy nhất")
    ENDIF
    FOR J ← 1 TO SoCot
        M[C, J] ← M[C, J] / Chot
    NEXT J
ENDPROCEDURE

// Lấy hàng I trừ một bội của hàng C, để ô ở cột C bằng 0
PROCEDURE TruHang(I : INTEGER, C : INTEGER, SoCot : INTEGER)
    DECLARE HeSo : REAL
    DECLARE J : INTEGER
    HeSo ← M[I, C]
    FOR J ← 1 TO SoCot
        M[I, J] ← M[I, J] - HeSo * M[C, J]
    NEXT J
ENDPROCEDURE

FUNCTION TriTuyetDoi(So : REAL) RETURNS REAL
    DECLARE KetQua : REAL
    KetQua ← So
    IF So < 0.0
      THEN
        KetQua ← 0.0 - So
    ENDIF
    RETURN KetQua
ENDFUNCTION
```

Trước khi ghép, code còn kiểm `A` có vuông không và `B` có đủ phần tử không. Mảng trong mã giả có kích thước cố định nên không cần bước này. Hàm `phan_so` đổi mọi số đưa vào thành phân số có tử và mẫu là số nguyên của Python. Số nguyên của numpy chỉ có 64 bit, để nguyên thì nhân lên bị tràn mà không báo.

**Ví dụ bốn điểm.** Hệ cần giải có A = [[4, 6], [6, 14]] và B = [9, 18].

| Sau bước | Hàng 1 | Hàng 2 |
|---|---|---|
| Ghép [A \| B] | 4, 6 \| 9 | 6, 14 \| 18 |
| Cột 1: đổi hàng 1 với hàng 2 vì 6 > 4 | 6, 14 \| 18 | 4, 6 \| 9 |
| Chia hàng 1 cho 6 | 1, 7/3 \| 3 | 4, 6 \| 9 |
| Hàng 2 trừ 4 lần hàng 1 | 1, 7/3 \| 3 | 0, −10/3 \| −3 |
| Cột 2: chia hàng 2 cho −10/3 | 1, 7/3 \| 3 | 0, 1 \| 9/10 |
| Hàng 1 trừ 7/3 lần hàng 2 | 1, 0 \| 9/10 | 0, 1 \| 9/10 |

Cột cuối là nghiệm (9/10, 9/10).

**Vì sao đúng.** Đổi hàng, chia một hàng cho số khác 0 và trừ bội của hàng khác đều không làm đổi tập nghiệm. Khi phần bên trái thành ma trận đơn vị thì cột cuối chính là nghiệm. Nếu số lớn nhất của cột vẫn là 0 thì cột đó phụ thuộc các cột trước, nên hệ không có nghiệm duy nhất.

**Số phép tính** với p ẩn: p(p + 1) phép chia và (p − 1)p(p + 1) phép nhân, tức cỡ p³.

## 2. Hồi quy

Trong code: `hoi_quy.py`, các hàm `ma_tran_X`, `vector_y`, `tich_vo_huong` và `hoi_quy`.

- **Vào:** `DuLieu`, mỗi hàng gồm x₁, x₂, … và y ở ô cuối.
- **Ra:** `W`, hệ số của mô hình y = w₀ + w₁x₁ + w₂x₂ + … có tổng bình phương sai số nhỏ nhất.

```
PROCEDURE HoiQuy
    DECLARE J : INTEGER
    CALL DungXY
    CALL LapVeTrai
    CALL LapVePhai
    CALL Giai(P)
    SoHeSo ← P
    FOR J ← 1 TO P
        W[J] ← Nghiem[J]
    NEXT J
ENDPROCEDURE

// Tách dữ liệu thành X và Y, thêm cột 1 cho hệ số chặn
PROCEDURE DungXY
    DECLARE I : INTEGER
    DECLARE J : INTEGER
    CALL KiemSoO
    P ← SoO[1]                                 // P - 1 biến x và một cột y, vậy có P hệ số
    FOR I ← 1 TO N
        X[I, 1] ← 1.0
        FOR J ← 2 TO P
            X[I, J] ← DuLieu[I, J - 1]
        NEXT J
        Y[I] ← DuLieu[I, P]
    NEXT I
ENDPROCEDURE

// A = XᵀX
PROCEDURE LapVeTrai
    DECLARE I : INTEGER
    DECLARE J : INTEGER
    FOR I ← 1 TO P
        FOR J ← 1 TO P
            A[I, J] ← TichHaiCot(I, J)
        NEXT J
    NEXT I
ENDPROCEDURE

// B = Xᵀy
PROCEDURE LapVePhai
    DECLARE I : INTEGER
    FOR I ← 1 TO P
        B[I] ← TichCotVoiY(I)
    NEXT I
ENDPROCEDURE
```

Các phần nhỏ hơn:

```
// Tích vô hướng của cột I và cột J của X
FUNCTION TichHaiCot(I : INTEGER, J : INTEGER) RETURNS REAL
    DECLARE Tong : REAL
    DECLARE H : INTEGER
    Tong ← 0.0
    FOR H ← 1 TO N
        Tong ← Tong + X[H, I] * X[H, J]
    NEXT H
    RETURN Tong
ENDFUNCTION

FUNCTION TichCotVoiY(I : INTEGER) RETURNS REAL
    DECLARE Tong : REAL
    DECLARE H : INTEGER
    Tong ← 0.0
    FOR H ← 1 TO N
        Tong ← Tong + X[H, I] * Y[H]
    NEXT H
    RETURN Tong
ENDFUNCTION

PROCEDURE KiemSoO
    DECLARE I : INTEGER
    IF N = 0
      THEN
        CALL BaoLoi("dữ liệu rỗng, cần ít nhất một hàng")
    ENDIF
    IF SoO[1] = 0
      THEN
        CALL BaoLoi("hàng 1 thiếu cột y")
    ENDIF
    FOR I ← 2 TO N
        IF SoO[I] <> SoO[1]
          THEN
            CALL BaoLoi("có hàng khác số cột với hàng 1")
        ENDIF
    NEXT I
ENDPROCEDURE
```

**Ví dụ bốn điểm.** X có bốn hàng (1, 0), (1, 1), (1, 2), (1, 3) và y = (1, 2, 2, 4). Từ đó XᵀX = [[4, 6], [6, 14]] và Xᵀy = [9, 18]. Mục 1 giải ra w = (9/10, 9/10), tức y = 9/10 + 9/10 · x.

**Vì sao đúng.** Tổng bình phương sai số nhỏ nhất ở chỗ Xᵀ(Xw − y) = 0, viết lại thành (XᵀX)w = Xᵀy. Hệ này chỉ gồm phép cộng và phép nhân các số đầu vào. Đầu vào là số hữu tỉ thì mọi số ở giữa và nghiệm cũng là số hữu tỉ, nên không phải làm tròn ở bước nào.

**Số phép tính** với n điểm và p hệ số: np² + np phép nhân để lập hệ, cộng với mục 1.

## 3. Nghiệm có duy nhất không

Trong code: `chung_chi.py`, các hàm `du_hang_cot` và `_co_du_chot`.

- **Vào:** `DuLieu`.
- **Ra:** `TRUE` khi các cột của X độc lập tuyến tính, tức nghiệm tối ưu là duy nhất.

```
FUNCTION DuHangCot RETURNS BOOLEAN
    DECLARE C : INTEGER
    DECLARE I : INTEGER
    DECLARE DuChot : BOOLEAN
    CALL DungXY
    CALL ChepXSangM
    DuChot ← (N >= P)                          // ít điểm hơn số hệ số thì chắc chắn thiếu hạng
    C ← 1
    WHILE DuChot AND (C <= P) DO
        CALL DoiHang(C, ChonChot(C, N), P)
        IF M[C, C] = 0.0
          THEN
            DuChot ← FALSE
          ELSE
            CALL ChiaHang(C, P)
            FOR I ← C + 1 TO N
                CALL TruHang(I, C, P)
            NEXT I
        ENDIF
        C ← C + 1
    ENDWHILE
    RETURN DuChot
ENDFUNCTION

PROCEDURE ChepXSangM
    DECLARE I : INTEGER
    DECLARE J : INTEGER
    FOR I ← 1 TO N
        FOR J ← 1 TO P
            M[I, J] ← X[I, J]
        NEXT J
    NEXT I
ENDPROCEDURE
```

**Ví dụ bốn điểm.** Cột 1 có chốt 1, các hàng dưới trừ hàng 1 còn (0, 1), (0, 2), (0, 3). Cột 2 chọn chốt 3. Đủ hai chốt nên nghiệm là duy nhất.

**Vì sao đúng.** Khử Gauss không làm đổi hạng của ma trận. Tìm được chốt khác 0 cho mọi cột nghĩa là hạng bằng số cột. Khi đó XᵀX khả nghịch nên hệ ở mục 2 có đúng một nghiệm.

**Số phép tính:** nhiều nhất cỡ np² phép nhân.

## 4. Kiểm chứng nghiệm

Trong code: `chung_chi.py`, hàm `kiem_chung`. Tổng bình phương sai số là `tong_binh_phuong_sai_so` trong `main.py`.

- **Vào:** `DuLieu` và một nghiệm `W` bất kỳ, không cần biết nghiệm đó từ đâu ra. Nghiệm `float` được đổi đúng từng bit sang phân số trước khi kiểm.
- **Ra:** `TRUE` khi và chỉ khi Xᵀ(Xw − y) = 0, tức `W` là nghiệm tối ưu.

```
FUNCTION KiemChung RETURNS BOOLEAN
    DECLARE BangKhong : BOOLEAN
    DECLARE Tong : REAL
    DECLARE I : INTEGER
    DECLARE J : INTEGER
    CALL DungXY
    CALL KiemSoHeSo
    CALL TinhPhanDu
    BangKhong ← TRUE
    FOR J ← 1 TO P
        Tong ← 0.0                             // phần tử thứ J của Xᵀ(Xw - y)
        FOR I ← 1 TO N
            Tong ← Tong + X[I, J] * PhanDu[I]
        NEXT I
        IF Tong <> 0.0
          THEN
            BangKhong ← FALSE
        ENDIF
    NEXT J
    RETURN BangKhong
ENDFUNCTION

PROCEDURE KiemSoHeSo
    IF SoHeSo <> P
      THEN
        CALL BaoLoi("nghiệm sai số phần tử")
    ENDIF
ENDPROCEDURE

// PhanDu = Xw - y
PROCEDURE TinhPhanDu
    DECLARE I : INTEGER
    DECLARE J : INTEGER
    FOR I ← 1 TO N
        PhanDu[I] ← 0.0 - Y[I]
        FOR J ← 1 TO P
            PhanDu[I] ← PhanDu[I] + X[I, J] * W[J]
        NEXT J
    NEXT I
ENDPROCEDURE
```

Tổng bình phương sai số tính từ cùng `PhanDu`:

```
// SSE, tổng bình phương sai số của W. Gọi sau TinhPhanDu
FUNCTION TinhSse RETURNS REAL
    DECLARE Tong : REAL
    DECLARE I : INTEGER
    Tong ← 0.0
    FOR I ← 1 TO N
        Tong ← Tong + PhanDu[I] ^ 2
    NEXT I
    RETURN Tong
ENDFUNCTION
```

**Ví dụ bốn điểm.** Với w = (9/10, 9/10) thì r = (−1/10, −1/5, 7/10, −2/5). Tổng các phần tử của r bằng 0, tổng x · r cũng bằng 0, nên kiểm chứng đúng. SSE = 7/10.

**Vì sao đúng.** Với nghiệm v bất kỳ, đặt d = v − w và r = Xw − y thì SSE(v) = |Xd|² + 2dᵀ(Xᵀr) + SSE(w). Khi Xᵀr = 0, số hạng giữa mất đi nên SSE(v) ≥ SSE(w). Phép kiểm này chỉ thay số rồi tính lại, nên có lỗi trong lúc giải thì nó vẫn phát hiện được.

**Số phép tính:** 2np phép nhân, ít hơn lúc lập và giải hệ.

## 5. Đọc file CSV

Trong code: `nhap_du_lieu.py`, hàm `doc`.

- **Vào:** tên file CSV. Hàng không trống đầu tiên là tiêu đề, cột cuối là y.
- **Ra:** `DuLieu`, `N` và `SoO`.

Bốn việc nhỏ dùng sẵn của Python: `HetFile` cho biết đã đọc hết file chưa, `DemO` đếm số ô của một hàng, `LayO` lấy một ô và bỏ khoảng trắng hai đầu, `PhanSo` (trong code là `doc_so`) đổi chữ như `0.1`, `1/3`, `-2` thành phân số. Chữ không phải số, mẫu bằng 0, hoặc số mũ từ 1000 trở lên thì báo lỗi: `1e999999999` có một tỉ chữ số, tính ra là treo máy. `LaSo` cho biết `PhanSo` có đổi được chữ đó không.

`READFILE` ở đây đọc một hàng CSV, nên ô nằm trong ngoặc kép có thể trải qua nhiều dòng của file. Thiếu ngoặc đóng thì báo lỗi. Dấu BOM ở đầu file được bỏ qua. Khi số cột khác tiêu đề hoặc có ô không phải số, code báo kèm tên file và số dòng. Tiêu đề chỉ có một ô mà chứa dấu chấm phẩy, như file lưu từ Excel tiếng Việt, thì code báo phải đổi dấu ngăn cột.

```
DECLARE SoCot : INTEGER                        // số cột theo tiêu đề, 0 là chưa gặp tiêu đề

PROCEDURE DocFile(TenFile : STRING)
    DECLARE Hang : STRING
    N ← 0
    SoCot ← 0
    OPENFILE TenFile FOR READ
    WHILE NOT HetFile(TenFile) DO
        READFILE TenFile, Hang
        IF CoChu(Hang)
          THEN
            CALL NhanHang(Hang)
        ENDIF
    ENDWHILE
    CLOSEFILE TenFile
ENDPROCEDURE

// TRUE khi hàng có ít nhất một ô không trống
FUNCTION CoChu(Hang : STRING) RETURNS BOOLEAN
    DECLARE J : INTEGER
    DECLARE Thay : BOOLEAN
    Thay ← FALSE
    FOR J ← 1 TO DemO(Hang)
        IF LayO(Hang, J) <> ""
          THEN
            Thay ← TRUE
        ENDIF
    NEXT J
    RETURN Thay
ENDFUNCTION

PROCEDURE NhanHang(Hang : STRING)
    IF SoCot = 0
      THEN
        CALL KiemTieuDe(Hang)                  // hàng đầu tiên là tiêu đề
        SoCot ← DemO(Hang)
      ELSE
        IF DemO(Hang) <> SoCot
          THEN
            CALL BaoLoi("số cột khác tiêu đề")
        ENDIF
        CALL ThemDiem(Hang)
    ENDIF
ENDPROCEDURE

// Hàng đầu toàn số là file thiếu tiêu đề. Cứ bỏ qua thì mất một điểm mà không ai biết
PROCEDURE KiemTieuDe(Hang : STRING)
    DECLARE J : INTEGER
    DECLARE ToanSo : BOOLEAN
    ToanSo ← TRUE
    FOR J ← 1 TO DemO(Hang)
        IF NOT LaSo(LayO(Hang, J))
          THEN
            ToanSo ← FALSE
        ENDIF
    NEXT J
    IF ToanSo
      THEN
        CALL BaoLoi("file thiếu dòng tiêu đề")
    ENDIF
ENDPROCEDURE

PROCEDURE ThemDiem(Hang : STRING)
    DECLARE J : INTEGER
    N ← N + 1
    SoO[N] ← SoCot
    FOR J ← 1 TO SoCot
        DuLieu[N, J] ← PhanSo(LayO(Hang, J))
    NEXT J
ENDPROCEDURE
```

Chữ `0.1` được đổi thẳng thành 1/10. Đi qua `float` trước thì sẽ thành 3602879701896397/36028797018963968, tức là sai ngay từ lúc đọc.

## 6. Kiểm quy tắc của nhóm

Trong code: `kiem_rang_buoc.py`, hàm `kiem_tra_tep`.

- **Vào:** tên một file Python.
- **Ra:** danh sách chỗ vi phạm xếp theo số dòng, rỗng khi file sạch.

`DungCay` đọc file thành cây cú pháp bằng module `ast` có sẵn, không chạy file đó, rồi ghi ra danh sách các nút cần xét, mỗi nút có loại và số dòng. File sai cú pháp thì nó chỉ đặt `DongSaiCuPhap`, và code ghi thêm lời báo của Python.

- `import a, b` cho hai nút `Import`. `from x import y` cho một nút `Import` với tên gói x.
- Mỗi điều kiện `if` trong comprehension cho một nút `IfTrongComprehension`.
- Nhánh `else` của vòng lặp hoặc `try` cho một nút `ElseKhongCoIf`, số dòng là dòng có chữ `else`. `ast` không có nút riêng cho chữ này nên code phải tự dò.

`XepTheoDong` xếp danh sách lỗi theo số dòng, cùng dòng thì theo mô tả.

```
DECLARE SoNut : INTEGER
DECLARE LoaiNut : ARRAY[1:50000] OF STRING
DECLARE DongNut : ARRAY[1:50000] OF INTEGER
DECLARE DongSaiCuPhap : INTEGER                // 0 khi file đúng cú pháp Python
DECLARE SoLoi : INTEGER
DECLARE DongLoi : ARRAY[1:50000] OF INTEGER
DECLARE LoiGi : ARRAY[1:50000] OF STRING

PROCEDURE KiemTraTep(TenFile : STRING)
    DECLARE I : INTEGER
    SoLoi ← 0
    CALL DungCay(TenFile)
    IF DongSaiCuPhap > 0
      THEN
        CALL ThemLoi(DongSaiCuPhap, "lỗi cú pháp")
      ELSE
        FOR I ← 1 TO SoNut
            CALL KiemNut(I)
        NEXT I
    ENDIF
    CALL XepTheoDong
ENDPROCEDURE

PROCEDURE ThemLoi(Dong : INTEGER, MoTa : STRING)
    SoLoi ← SoLoi + 1
    DongLoi[SoLoi] ← Dong
    LoiGi[SoLoi] ← MoTa
ENDPROCEDURE

PROCEDURE KiemNut(I : INTEGER)
    DECLARE Loai : STRING
    Loai ← LoaiNut[I]
    CASE OF Loai
      "If" : CALL ThemLoi(DongNut[I], "if/elif/else")
      "IfExp" : CALL ThemLoi(DongNut[I], "if một dòng (a if b else c)")
      "Match" : CALL ThemLoi(DongNut[I], "match/case")
      "Dict" : CALL ThemLoi(DongNut[I], "dict {...}")
      "DictComp" : CALL ThemLoi(DongNut[I], "dict comprehension")
      "Set" : CALL ThemLoi(DongNut[I], "set {...}")
      "SetComp" : CALL ThemLoi(DongNut[I], "set comprehension")
      "IfTrongComprehension" : CALL ThemLoi(DongNut[I], "if trong comprehension")
      "ElseKhongCoIf" : CALL ThemLoi(DongNut[I], "else trong vòng lặp hoặc try")
      "Import" : CALL KiemImport(DongNut[I], TenGoi(I))
      "Call" : CALL KiemGoiHam(I)
    ENDCASE
ENDPROCEDURE

PROCEDURE KiemImport(Dong : INTEGER, Goi : STRING)
    IF SUBSTRING(Goi, 1, 1) = "."
      THEN
        CALL ThemLoi(Dong, "import tương đối, cần viết đầy đủ tên gói")
      ELSE
        IF NOT (LaThuVienChuan(Goi) OR LaGoiNoiBo(Goi))
          THEN
            CALL ThemLoi(Dong, "import ngoài thư viện chuẩn và gói nội bộ")
        ENDIF
    ENDIF
ENDPROCEDURE

PROCEDURE KiemGoiHam(I : INTEGER)
    DECLARE Ham : STRING
    Ham ← TenThat(I)
    CASE OF Ham
      "dict" : CALL ThemLoi(DongNut[I], "gọi dict()")
      "set" : CALL ThemLoi(DongNut[I], "gọi set()")
      "frozenset" : CALL ThemLoi(DongNut[I], "gọi frozenset()")
      "dict.fromkeys" : CALL ThemLoi(DongNut[I], "gọi dict.fromkeys()")
      "eval" : CALL KiemMaDong(I)
      "exec" : CALL KiemMaDong(I)
      "__import__" : CALL KiemImportDong(I)
      "importlib.__import__" : CALL KiemImportDong(I)
      "importlib.import_module" : CALL KiemImportDong(I)
    ENDCASE
ENDPROCEDURE

PROCEDURE KiemImportDong(I : INTEGER)
    IF TenGoi(I) = ""                          // tên gói không viết sẵn, chỉ biết lúc chạy
      THEN
        CALL ThemLoi(DongNut[I], "import động không xác định được tên gói")
      ELSE
        CALL KiemImport(DongNut[I], TenGoi(I))
    ENDIF
ENDPROCEDURE
```

- `TenThat` thay bí danh bằng tên gốc, theo lần gán gần nhất ở phía trên. Sau dòng `D = dict` hoặc `D, *con = dict, 1, 2` thì `D()` vẫn bị bắt là `dict()`. Chỉ theo được tên viết thẳng ở vế phải như vậy: `map(dict, …)`, `class D(dict)` hay tên lấy ra từ một list thì không bắt được. Tham số của hàm che tên bên ngoài, ra khỏi hàm, lớp hoặc lambda thì tên cũ có hiệu lực lại. `getattr(builtins, "set")` và `vars(builtins)["set"]` cũng được hiểu là `set`.
- `KiemMaDong` lấy đoạn mã viết sẵn trong ngoặc của `eval` hoặc `exec` rồi kiểm lại bằng chính các bước trên, vẫn không chạy đoạn mã đó. Đoạn mã nằm trong biến, như `exec(ma)`, thì không kiểm được.
- `TenGoi` là tên gói trong câu `import`, hoặc trong ngoặc của ba hàm import động. `LaThuVienChuan` và `LaGoiNoiBo` chỉ xét phần trước dấu chấm đầu tiên của tên đó.

## 7. Đối chiếu với float

Trong code: `doi_chieu_float.py`, các hàm `doi_chieu_float`, `hoi_quy_float` và `do_lech`.

- **Vào:** cùng `DuLieu` như mục 2.
- **Ra:** nghiệm tính bằng `float`, rồi độ lệch của nó so với nghiệm chính xác.

Trong thủ tục `HoiQuyFloat`, `REAL` là `float` 64 bit nên phép tính nào cũng làm tròn. `TongTich(I, J)` nhân từng cặp ô của cột I và cột J rồi cộng bằng `math.fsum`, chỉ làm tròn tổng một lần ở cuối. `HuuHan` là `FALSE` khi số đã tràn thành vô hạn hoặc không còn là số. Số quá lớn so với `float`, như 1e400, thì báo tràn số ngay lúc `DungXY` đổi dữ liệu.

```
DECLARE V : ARRAY[1:2, 1:13] OF REAL           // hai nghiệm đem so, V[1, …] là mốc
DECLARE SoPhanTu : ARRAY[1:2] OF INTEGER       // số hệ số của từng nghiệm
DECLARE Hieu : ARRAY[1:13] OF REAL
DECLARE Lech : ARRAY[1:13] OF REAL             // độ lệch của từng hệ số
DECLARE LechDuDoan : REAL                      // độ lệch dự đoán lớn nhất trên các điểm
DECLARE LechSse : REAL

PROCEDURE DoiChieuFloat
    DECLARE J : INTEGER
    CALL HoiQuy                                // nghiệm chính xác của mục 2 làm mốc
    FOR J ← 1 TO P
        V[1, J] ← W[J]
    NEXT J
    SoPhanTu[1] ← P
    CALL HoiQuyFloat                           // đặt V[2, …] và SoPhanTu[2]
    CALL DoLech
ENDPROCEDURE

PROCEDURE HoiQuyFloat
    DECLARE J : INTEGER
    CALL DungXY
    CALL LapHeFloat
    CALL KhuGaussJordan(P)
    FOR J ← 1 TO P
        V[2, J] ← M[J, P + 1]
        IF NOT HuuHan(V[2, J])
          THEN
            CALL BaoLoi("hệ số float không hữu hạn")
        ENDIF
    NEXT J
    SoPhanTu[2] ← P
ENDPROCEDURE

PROCEDURE LapHeFloat
    DECLARE I : INTEGER
    DECLARE J : INTEGER
    FOR I ← 1 TO N
        X[I, P + 1] ← Y[I]                     // đặt y cạnh X để lập luôn cột vế phải
    NEXT I
    FOR I ← 1 TO P
        FOR J ← 1 TO P + 1
            M[I, J] ← TongTich(I, J)
            IF NOT HuuHan(M[I, J])
              THEN
                CALL BaoLoi("tràn số khi lập hệ bằng float")
            ENDIF
        NEXT J
    NEXT I
ENDPROCEDURE

// Từ đây REAL lại là phân số, nên độ lệch đo được là đúng tuyệt đối
PROCEDURE DoLech
    DECLARE J : INTEGER
    CALL DungXY
    IF (SoPhanTu[1] <> SoPhanTu[2]) OR (SoPhanTu[1] <> P)
      THEN
        CALL BaoLoi("hai nghiệm sai số hệ số")
    ENDIF
    FOR J ← 1 TO P
        Hieu[J] ← V[1, J] - V[2, J]
        Lech[J] ← TriTuyetDoi(Hieu[J])
    NEXT J
    CALL TimLechDuDoan
    LechSse ← TriTuyetDoi(SseCua(1) - SseCua(2))
ENDPROCEDURE

PROCEDURE TimLechDuDoan
    DECLARE I : INTEGER
    DECLARE J : INTEGER
    DECLARE Tong : REAL
    LechDuDoan ← 0.0
    FOR I ← 1 TO N
        Tong ← 0.0
        FOR J ← 1 TO P
            Tong ← Tong + X[I, J] * Hieu[J]
        NEXT J
        IF TriTuyetDoi(Tong) > LechDuDoan
          THEN
            LechDuDoan ← TriTuyetDoi(Tong)
        ENDIF
    NEXT I
ENDPROCEDURE

FUNCTION SseCua(K : INTEGER) RETURNS REAL
    DECLARE J : INTEGER
    FOR J ← 1 TO P
        W[J] ← V[K, J]
    NEXT J
    CALL TinhPhanDu
    RETURN TinhSse()
ENDFUNCTION
```

Chốt bằng 0 trong `HoiQuyFloat` chỉ cho biết cách giải bằng `float` đã hỏng, X vẫn có thể đủ hạng. Khi đó code in lý do, còn nghiệm chính xác đã in trước rồi.

**Ví dụ bốn điểm.** Nghiệm `float` là (0.9000000000000004, 0.8999999999999998). Nó chỉ lệch nhiều nhất 3,55 · 10⁻¹⁶, nhưng Xᵀr khác 0 nên mục 4 trả `FALSE`. Với bộ đa thức bậc 3 theo năm, cùng cách giải đó làm w₀ lệch 36,35%.

**Vì sao đo bằng phân số.** Mỗi số `float` cũng là một phân số có mẫu là luỹ thừa của 2, nên đổi sang phân số không mất gì. Đo thẳng bằng `float` thì phép trừ lại làm tròn thêm lần nữa.

## 8. Chuẩn hoá dữ liệu

Trong code: `doi_chieu_chuan_hoa.py`, các hàm `chuan_hoa` và `ve_thang_goc`.

- **Vào:** `DuLieu`.
- **Ra:** `DuLieu` với mỗi biến x nằm trong [0, 1]. Sau khi hồi quy, `VeThangGoc` đổi `W` về thang cũ.

```
DECLARE Moc : ARRAY[1:11] OF REAL              // giá trị nhỏ nhất của từng biến x
DECLARE Khoang : ARRAY[1:11] OF REAL           // lớn nhất trừ nhỏ nhất

PROCEDURE ChuanHoa
    DECLARE J : INTEGER
    CALL KiemSoO
    FOR J ← 1 TO SoO[1] - 1
        CALL TimKhoang(J)
        IF Khoang[J] = 0.0
          THEN
            CALL BaoLoi("có biến x không đổi")
        ENDIF
    NEXT J
    FOR J ← 1 TO SoO[1] - 1
        CALL DoiCot(J)
    NEXT J
ENDPROCEDURE

PROCEDURE TimKhoang(J : INTEGER)
    DECLARE LonNhat : REAL
    DECLARE I : INTEGER
    Moc[J] ← DuLieu[1, J]
    LonNhat ← DuLieu[1, J]
    FOR I ← 2 TO N
        IF DuLieu[I, J] < Moc[J]
          THEN
            Moc[J] ← DuLieu[I, J]
        ENDIF
        IF DuLieu[I, J] > LonNhat
          THEN
            LonNhat ← DuLieu[I, J]
        ENDIF
    NEXT I
    Khoang[J] ← LonNhat - Moc[J]
ENDPROCEDURE

PROCEDURE DoiCot(J : INTEGER)
    DECLARE I : INTEGER
    FOR I ← 1 TO N
        DuLieu[I, J] ← (DuLieu[I, J] - Moc[J]) / Khoang[J]
    NEXT I
ENDPROCEDURE

PROCEDURE VeThangGoc
    DECLARE J : INTEGER
    IF SoHeSo <> SoO[1]                        // một hệ số chặn và mỗi biến x một hệ số
      THEN
        CALL BaoLoi("nghiệm, mốc và khoảng không cùng số biến")
    ENDIF
    FOR J ← 2 TO SoHeSo
        W[J] ← W[J] / Khoang[J - 1]
    NEXT J
    W[1] ← W[1] - TongMocNhanW()
ENDPROCEDURE

FUNCTION TongMocNhanW RETURNS REAL
    DECLARE Tong : REAL
    DECLARE J : INTEGER
    Tong ← 0.0
    FOR J ← 2 TO SoHeSo
        Tong ← Tong + Moc[J - 1] * W[J]
    NEXT J
    RETURN Tong
ENDFUNCTION
```

Code chạy các bước này cho cả phân số lẫn `float`. Bản `float` cộng trong `TongMocNhanW` bằng `math.fsum`, chỉ làm tròn một lần ở cuối. Phải cộng hết rồi mới trừ khỏi `W[1]`: với W = (1, 1, 1), mốc (10¹⁶, −10¹⁶) và khoảng (1, 1), `float` trừ dần từng tích ra 0, còn cộng trước rồi trừ ra đúng 1.

**Ví dụ bốn điểm.** x = 0, 1, 2, 3 có mốc 0 và khoảng 3, nên đổi thành 0, 1/3, 2/3, 1. Hồi quy trên dữ liệu mới ra (9/10, 27/10). Về thang cũ thì w₁ = 27/10 : 3 = 9/10 và w₀ = 9/10 − 0 · 9/10 = 9/10, trùng với mục 2.

**Vì sao đúng.** Thay z = (x − mốc) / khoảng vào mô hình rồi gom theo x thì được đúng các phép gán trong `VeThangGoc`. Với phân số, giải trên thang nào cũng ra cùng một nghiệm. Với `float` thì không: ở bộ bậc 3, chuẩn hoá trước làm độ lệch của w₀ giảm từ 36,35% xuống 0,0118%.

## 9. Hỏi Z3

Trong code: `sinh_smt2.py`, các hàm `sinh_smt2` và `chay_z3`.

- **Vào:** `DuLieu` và nghiệm `W` cần kiểm.
- **Ra:** một bài toán viết bằng SMT-LIB, rồi câu trả lời của Z3.

Ý tưởng là hỏi ngược: có nghiệm v nào **khác** w mà SSE(v) ≤ SSE(w) không? `SoSmt2` viết phân số theo cú pháp của Z3, ví dụ 9/10 thành `(/ 9 10)` và −3 thành `(- 3)`. Tử hoặc mẫu dài quá 4.300 chữ số thì Python không chịu viết ra, lúc đó mục này và mục 10 đều báo lỗi thay vì sinh file.

```
PROCEDURE SinhSmt2
    DECLARE I : INTEGER
    DECLARE J : INTEGER
    CALL DungXY
    CALL KiemSoHeSo
    OUTPUT "; Có nghiệm v khác w nào mà SSE(v) <= SSE(w) không?"
    OUTPUT "; unsat: không có, w là nghiệm tối ưu duy nhất."
    OUTPUT "(set-logic QF_NRA)"
    OUTPUT "(define-fun binh_phuong ((t Real)) Real (* t t))"
    OUTPUT "(define-fun sse (", <(v Real) cho từng hệ số v>, ") Real (+"
    FOR I ← 1 TO N
        OUTPUT "  (binh_phuong (- ", TongTheoV(I), " ", SoSmt2(Y[I]), "))"
    NEXT I
    OUTPUT "))"
    FOR J ← 0 TO P - 1
        OUTPUT "(declare-const v", J, " Real)"
    NEXT J
    OUTPUT "(assert (or ", <(distinct v w) cho từng hệ số>, "))"
    OUTPUT "(assert (<= (sse ", <các biến v>, ") (sse ", <các số của W>, ")))"
    OUTPUT "(check-sat)"
ENDPROCEDURE

FUNCTION ChayZ3(Giay : INTEGER) RETURNS STRING
    DECLARE TraLoi : STRING
    TraLoi ← GoiZ3(Giay)
    IF TraLoi = "timeout"
      THEN
        CALL BaoLoi("Z3 chạy quá giờ, chưa kết luận được")
    ENDIF
    RETURN TraLoi
ENDFUNCTION
```

- `TongTheoV(I)` viết dự đoán của điểm I theo v. Với điểm (1, 2) đó là `(+ v0 (* 1 v1))`.
- `GoiZ3` đưa bài toán vừa sinh vào đầu vào chuẩn của chương trình `z3` kèm hạn giờ, rồi nhận lại một chữ: `unsat`, `sat`, `unknown`, hoặc `timeout` khi hết giờ. Máy chưa cài Z3, hoặc Z3 thoát với mã khác 0, thì báo lỗi.
- Code trả câu trả lời kèm phiên bản Z3.

**Ví dụ bốn điểm.** Với w = (9/10, 9/10), Z3 trả `unsat`. Với w = (1, 1), Z3 trả `sat`.

**Vì sao đúng.** `unsat` nghĩa là không có v ≠ w nào đạt SSE(v) ≤ SSE(w), nên w vừa tốt nhất vừa duy nhất. Z3 tự tính cả hai tổng từ dữ liệu, không dùng kết quả trung gian nào của nhóm.

## 10. Chứng minh bằng Lean 4

Trong code: `sinh_lean.py`, các hàm `sinh_lean`, `chay_lean` và `_tien_de_hop_le`.

- **Vào:** `DuLieu` và nghiệm `W`.
- **Ra:** một file Lean 4 chứng minh `W` là nghiệm tối ưu duy nhất, rồi kết luận của Lean.

```
DECLARE NghichDao : ARRAY[1:11, 1:11] OF REAL  // nghịch đảo của XᵀX

PROCEDURE SinhLean
    CALL DungXY
    CALL KiemSoHeSo
    CALL TinhPhanDu
    CALL TinhNghichDao
    OUTPUT <phần 1: định nghĩa và hai định lý tổng quát, giống nhau cho mọi bộ>
    OUTPUT "def duLieu : List (List Rat × Rat) := [", <hàng của X và y của từng điểm>, "]"
    OUTPUT "def w : List Rat := ", <W>
    OUTPUT "def M : List (List Rat) := ", <NghichDao>
    OUTPUT "theorem XtR_bang_0 : XtR duLieu w = ", <P số 0>, " := by decide +kernel"
    OUTPUT "theorem M_nghich_dao : M.map (XtX duLieu) = ", <ma trận đơn vị>, " := by decide +kernel"
    OUTPUT "theorem gia_tri : SSE duLieu w = ", TinhSse(), " := by decide +kernel"
    OUTPUT <theorem toi_uu: với mọi v, SSE(w) ≤ SSE(v)>
    OUTPUT <theorem duy_nhat: với mọi v có đúng P số, SSE(v) ≤ SSE(w) thì v = w>
    OUTPUT "#print axioms toi_uu"
    OUTPUT "#print axioms duy_nhat"
ENDPROCEDURE

// Cột thứ J của nghịch đảo là nghiệm của (XᵀX)m = cột thứ J của ma trận đơn vị
PROCEDURE TinhNghichDao
    DECLARE I : INTEGER
    DECLARE J : INTEGER
    CALL LapVeTrai
    FOR J ← 1 TO P
        FOR I ← 1 TO P
            B[I] ← 0.0
        NEXT I
        B[J] ← 1.0
        CALL Giai(P)
        FOR I ← 1 TO P
            NghichDao[J, I] ← Nghiem[I]        // XᵀX đối xứng nên cột J cũng là hàng J
        NEXT I
    NEXT J
ENDPROCEDURE

FUNCTION ChayLean(Giay : INTEGER) RETURNS STRING
    DECLARE KetLuan : STRING
    CALL GoiLean(Giay)
    IF (MaThoat() = 0) AND TienDeHopLe("toi_uu") AND TienDeHopLe("duy_nhat")
      THEN
        KetLuan ← "biên dịch xong, không có sorryAx"
      ELSE
        KetLuan ← "không đạt"
    ENDIF
    RETURN KetLuan
ENDFUNCTION
```

- Định lý `duy_nhat` cần điều kiện v có đúng P số. Thêm số thừa vào cuối w thì SSE không đổi, vì phép nhân hai dãy trong Lean dừng khi hết dãy ngắn hơn.
- `GoiLean` hỏi phiên bản Lean trước, rồi đưa văn bản vừa sinh vào đầu vào chuẩn của `lean` để biên dịch. Máy chưa cài Lean, Lean không khởi động được hoặc quá giờ thì báo lỗi, coi như chưa kiểm.
- `TienDeHopLe` đọc kết quả của `#print axioms`: định lý phải có đúng một danh sách, và danh sách chỉ gồm `propext`, `Classical.choice`, `Quot.sound`. Chứng minh còn bỏ dở sẽ lòi ra `sorryAx` ở đây.
- Code trả kết luận kèm phiên bản và toàn bộ những gì Lean in ra.

**Ví dụ bốn điểm.** Nghịch đảo của XᵀX là [[7/10, −3/10], [−3/10, 1/5]]. Lean biên dịch xong, cả hai định lý chỉ dùng ba tiên đề trên.

**Vì sao đúng.** Phần 1 chứng minh một lần cho mọi bộ dữ liệu: nếu Xᵀ(Xw − y) = 0 thì w tối ưu, nếu thêm XᵀX có nghịch đảo thì w là duy nhất. Với từng bộ, Lean chỉ còn phải tự tính lại hai điều kiện đó trên số hữu tỉ. Nhóm tính sai nghiệm hay sai nghịch đảo thì file không biên dịch được.

## 11. Đổi số liệu NIST sang CSV

Trong code: `doi_nist.py`, các hàm `doc_goc`, `trich_muc`, `_doi_hang` và `doi_tep`.

- **Vào:** file `.dat` tải từ trang NIST và bậc của đa thức (1 với Norris và Longley, 10 với Filip).
- **Ra:** file CSV gồm x₁, x₂, … và y ở cột cuối.

```
DECLARE MaDaGhi : STRING                       // mã SHA-256 nhóm ghi sẵn trong code
DECLARE DongDau : INTEGER                      // số liệu nằm từ dòng này
DECLARE DongCuoi : INTEGER                     // tới dòng này của file gốc
DECLARE HangMoi : ARRAY[1:100] OF STRING

PROCEDURE DoiTep(TenGoc : STRING, TenCsv : STRING, Bac : INTEGER)
    DECLARE I : INTEGER
    DECLARE SoHang : INTEGER
    IF MaSha256(TenGoc) <> MaDaGhi
      THEN
        CALL BaoLoi("sai SHA-256, file tải về không phải bản gốc")
    ENDIF
    CALL TimMucData(TenGoc)
    SoHang ← DongCuoi - DongDau + 1
    FOR I ← 1 TO SoHang
        HangMoi[I] ← DoiHangNist(DongDau + I - 1, Bac)
    NEXT I
    OPENFILE TenCsv FOR WRITE
    WRITEFILE TenCsv, <tiêu đề x1, x2, …, y>
    FOR I ← 1 TO SoHang
        WRITEFILE TenCsv, HangMoi[I]
    NEXT I
    CLOSEFILE TenCsv
ENDPROCEDURE
```

- Mã SHA-256 được kiểm trên file nguyên gốc, đúng rồi mới đọc thành chữ.
- `TimMucData` tìm dòng dạng `Data (lines 61 to 142)` ở đầu file để đặt `DongDau` và `DongCuoi`. Không thấy dòng đó, phạm vi dòng không hợp lệ, hoặc file thiếu dòng, thì báo lỗi.
- `DoiHangNist` chuyển y từ đầu hàng xuống cuối và giữ nguyên cách viết các số. Ô nào không đọc được thành số như mục 5 thì báo lỗi. Với đa thức bậc k, nó tính thêm x², x³, …, xᵏ bằng phân số. Mọi hàng phải có số cột bằng hàng dữ liệu đầu tiên, ít nhất hai cột, và đúng một biến x khi bậc lớn hơn 1.
- File CSV chỉ được mở để ghi khi mọi hàng đã đổi xong, nên số liệu sai không để lại file dở dang.

## 12. Chạy cả quy trình

Trong code: `main.py`, các hàm `chay`, `chay_mot_tep`, `giai_va_kiem_chung`, `ghi_chung_minh` và `main`.

- **Vào:** các file CSV ghi sau tên lệnh. Không ghi gì thì chạy ví dụ bốn điểm rồi mọi CSV trong `du_lieu/`.
- **Ra:** kết quả từng bộ và kết luận chung.

```
DECLARE SoThamSo : INTEGER                     // số file ghi sau tên lệnh
DECLARE SoFile : INTEGER
DECLARE TenCacFile : ARRAY[1:100] OF STRING
DECLARE SoPhanChuaDat : INTEGER

PROCEDURE Chay
    DECLARE I : INTEGER
    SoPhanChuaDat ← 0
    CALL LapDanhSachFile
    FOR I ← 1 TO SoFile
        CALL GhiNhan(ChayMotFile(TenCacFile[I]))
    NEXT I
    CALL GhiNhan(MoiFileDungQuyTac())          // mục 6 cho từng file .py của gói
    CALL GhiNhan(PytestDat())                  // chạy kiem_tra.py bằng Pytest
    IF SoPhanChuaDat = 0
      THEN
        OUTPUT "KẾT LUẬN: mọi phần đã chạy đều đạt"
      ELSE
        OUTPUT "KẾT LUẬN: chưa đạt ở: ", <tên các phần chưa đạt>
    ENDIF
ENDPROCEDURE

PROCEDURE LapDanhSachFile
    IF SoThamSo > 0
      THEN
        CALL LayFileTuDongLenh
      ELSE
        TenCacFile[1] ← "vi_du_4_diem.csv"     // ví dụ bốn điểm, ghi ra thư mục tạm
        SoFile ← 1
        CALL ThemFileTrongDuLieu               // mọi CSV trong du_lieu/, theo thứ tự tên
    ENDIF
ENDPROCEDURE

PROCEDURE GhiNhan(Dat : BOOLEAN)
    IF NOT Dat
      THEN
        SoPhanChuaDat ← SoPhanChuaDat + 1
    ENDIF
ENDPROCEDURE
```

Một file CSV đi qua các bước sau. `BaoLoi` ở bất kỳ bước nào làm `ChayMotFile` in lý do và trả `FALSE`, rồi `Chay` làm tiếp file kế.

```
// FALSE khi file hỏng hoặc nghiệm không qua kiểm chứng
FUNCTION ChayMotFile(TenFile : STRING) RETURNS BOOLEAN
    DECLARE DuHang : BOOLEAN
    DECLARE Dat : BOOLEAN
    OUTPUT "Bộ dữ liệu: ", TenFile
    CALL DocFile(TenFile)
    IF N = 0
      THEN
        CALL BaoLoi("cần ít nhất một hàng dữ liệu sau tiêu đề")
    ENDIF
    DuHang ← DuHangCot()
    OUTPUT "Số điểm: ", N
    Dat ← TRUE
    IF DuHang
      THEN
        OUTPUT "Hạng cột: đủ hạng, nghiệm tối ưu duy nhất"
        Dat ← GiaiVaKiemChung()
      ELSE
        OUTPUT "Hạng cột: thiếu hạng, nghiệm tối ưu không duy nhất"
    ENDIF
    IF DuHang AND Dat
      THEN
        CALL GhiChungMinh(TenFile)
    ENDIF
    RETURN Dat
ENDFUNCTION

FUNCTION GiaiVaKiemChung RETURNS BOOLEAN
    DECLARE Dung : BOOLEAN
    CALL HoiQuy
    Dung ← KiemChung()
    OUTPUT "Nghiệm w: ", <W>
    OUTPUT "Mô hình: ", <y = w0 + w1·x1 + … với các số của W>
    OUTPUT "SSE: ", TinhSse()
    IF Dung
      THEN
        OUTPUT "Kiểm chứng: ĐÚNG"
      ELSE
        OUTPUT "Kiểm chứng: SAI"
    ENDIF
    RETURN Dung
ENDFUNCTION
```

- `GhiChungMinh` ghi văn bản của mục 9 và mục 10 thành `<tên>.smt2` và `<tên>.lean` trong `chung_minh/`. Hai CSV trùng tên ở hai thư mục thì tên của bộ sau có thêm `_2`, để không ghi đè nhau. Bước này chưa chạy Z3 hay Lean. Không ghi được, hoặc có số quá dài, thì chỉ báo, vì nghiệm vẫn đúng.
- Bộ thiếu hạng không phải lỗi. Chương trình chỉ báo nghiệm không duy nhất và không giải.
- `PytestDat` coi như đạt khi máy chưa cài Pytest, hoặc khi chính Pytest đang gọi chương trình này.
- Chương trình thoát với mã 0 khi mọi phần đều đạt, mã 1 khi có phần chưa đạt.

## 13. Giao diện

Trong code: `giao_dien.py` là cửa sổ, `trang.py` là nội dung các trang và các lệnh.

- **Vào:** phím bấm và lệnh gõ ở dòng `hoi_quy>`.
- **Ra:** một trong bảy trang, vẽ lại sau mỗi lệnh.

| Trang | Nội dung |
|---|---|
| 1 | Trước và sau: mục 7 đặt cạnh mục 2, kèm kiểm chứng của mục 4 cho cả hai. `float` không giải được thì cột đó ghi "không giải được", lý do ở dưới bảng. |
| 2 | Từng bước khử của mục 1. Bỏ qua phép đổi hàng với chính nó, phép chia cho 1, và phép trừ khi các hàng khác đã bằng 0 ở cột đó. Các phép trừ hàng của cùng một cột gộp thành một bước. |
| 3 | Chứng minh: r và Xᵀr như mục 4, rồi phần "vì sao đúng" của mục đó viết bằng số thật. Câu "bằng 0" hay "khác 0" của mỗi bên theo đúng kết quả của `KiemChung`, vì với bộ dễ `float` cũng có khi ra đúng tuyệt đối. |
| 4 | Thử nghiệm: SSE của nghiệm người xem gõ, so với SSE(w). |
| 5 | Danh sách lệnh. |
| 6, 7 | Z3 và Lean: câu trạng thái và nguyên văn đã đưa cho chương trình đó. Dòng dài hơn cửa sổ thì xuống dòng, không cắt chữ nào. |

```
DECLARE BoDangXem : INTEGER                    // bộ dữ liệu đang xem
DECLARE Trang : INTEGER
DECLARE Buoc : INTEGER                         // bước đang xem ở trang 2
DECLARE TrangTruoc : INTEGER                   // trang để quay về khi đóng trang 5
DECLARE Xong : BOOLEAN
// DangChay ghi theo bộ và theo máy (1 là Z3, 2 là Lean), ban đầu đều FALSE
DECLARE DangChay : ARRAY[1:100, 1:2] OF BOOLEAN

PROCEDURE MoCuaSo
    DECLARE Dong : STRING
    CALL NapBoCoSan                            // ba ví dụ, rồi mọi CSV trong du_lieu/
    BoDangXem ← 1
    CALL DenTrang(1, 1)
    CALL MoFileTuDongLenh                      // như lệnh mo cho từng file ghi sau tên lệnh
    Xong ← FALSE
    REPEAT
        CALL VeTrang
        INPUT Dong
        CALL LamLenh(TenLenh(Dong), ThamSo(Dong))
    UNTIL Xong
ENDPROCEDURE

PROCEDURE DenTrang(TrangMoi : INTEGER, BuocMoi : INTEGER)
    Trang ← TrangMoi
    Buoc ← BuocMoi
ENDPROCEDURE

PROCEDURE LamLenh(Ten : STRING, ThamSoLenh : STRING)
    CASE OF Ten
      "" : CALL Tiep                           // chỉ bấm Enter
      "tiep" : CALL Tiep
      "lui" : CALL Lui
      "1" : CALL DenTrang(1, 1)
      "2" : CALL DenTrang(2, 1)
      "3" : CALL DenTrang(3, 1)
      "bo" : CALL DoiBo(ThamSoLenh)
      "mo" : CALL MoFile(ThamSoLenh)
      "thu" : CALL ThuNghiem(ThamSoLenh)
      "z3" : CALL ChoMayKiem(1)
      "lean" : CALL ChoMayKiem(2)
      "giup" : CALL MoTrangLenh
      "?" : CALL MoTrangLenh
      "thoat" : Xong ← TRUE
      OTHERWISE OUTPUT "Không có lệnh ", Ten, ". Gõ giup để xem các lệnh."
    ENDCASE
ENDPROCEDURE
```

- `TenLenh` lấy chữ đầu của dòng, bỏ dấu và đổi thành chữ thường, nên `Thử` hay `THOÁT` đều được. `ThamSo` là phần còn lại, ví dụ `2` trong `bo 2`.
- `DoiBo` nhận số thứ tự hoặc một phần tên bộ, để trống là bộ kế tiếp, không có thì báo các bộ hiện có. Tìm được bộ thì gọi `ChuyenBo`.
- `MoFile` đọc file như mục 5 rồi gọi `ChuyenBo` và về trang 1, để trống thì hiện hộp chọn file. File hỏng hoặc thiếu hạng thì báo lý do và giữ nguyên bộ đang xem. Lúc mở chương trình, CSV hỏng trong `du_lieu/` cũng được báo như vậy.
- `ThuNghiem` cần đúng P số. Đúng thì sang trang 4, sai thì báo và đứng yên.
- Tab và Shift+Tab đổi bộ ngay, cũng qua `ChuyenBo`. Khi dòng lệnh đang trống, phím 1, 2, 3 đổi trang ngay, phím mũi tên phải và trái làm như `tiep` và `lui`.
- Máy không mở được cửa sổ thì chương trình báo lý do và thoát với mã 1.

Đi tới và đi lui giữa các trang, với `SoBuoc()` là số bước khử của bộ đang xem:

```
// Nghiệm thử ở trang 4 là của bộ cũ, nên không ở lại và cũng không quay về trang đó nữa
PROCEDURE ChuyenBo(BoMoi : INTEGER)
    BoDangXem ← BoMoi
    IF TrangTruoc = 4
      THEN
        TrangTruoc ← 3
    ENDIF
    IF Trang = 4
      THEN
        Trang ← 3
    ENDIF
    Buoc ← 1                                   // kể cả khi đang mở trang các lệnh
ENDPROCEDURE

PROCEDURE Tiep
    CASE OF Trang
      1 : CALL DenTrang(2, 1)
      2 : CALL BuocKe
      3 : OUTPUT "Hết ba trang. Bấm Tab để xem bộ khác, 1 để về đầu."
      5 : Trang ← TrangTruoc
      OTHERWISE CALL DenTrang(3, 1)            // trang 4, 6 và 7
    ENDCASE
ENDPROCEDURE

PROCEDURE BuocKe
    IF Buoc < SoBuoc()
      THEN
        Buoc ← Buoc + 1
      ELSE
        CALL DenTrang(3, 1)
    ENDIF
ENDPROCEDURE

PROCEDURE Lui
    CASE OF Trang
      2 : CALL BuocTruoc
      3 : CALL DenTrang(2, SoBuoc())
      4 : CALL DenTrang(3, 1)
      5 : Trang ← TrangTruoc
      6 : CALL DenTrang(3, 1)
      7 : CALL DenTrang(3, 1)
    ENDCASE                                    // trang 1 thì đứng yên
ENDPROCEDURE

PROCEDURE BuocTruoc
    IF Buoc > 1
      THEN
        Buoc ← Buoc - 1
      ELSE
        CALL DenTrang(1, 1)
    ENDIF
ENDPROCEDURE

PROCEDURE MoTrangLenh
    IF Trang <> 5
      THEN
        TrangTruoc ← Trang
    ENDIF
    Trang ← 5
ENDPROCEDURE
```

Cho Z3 hoặc Lean kiểm bộ đang xem:

```
PROCEDURE ChoMayKiem(May : INTEGER)
    CALL DenTrang(5 + May, 1)
    IF NOT DangChay[BoDangXem, May]
      THEN
        DangChay[BoDangXem, May] ← TRUE
        CALL ChayNen(BoDangXem, May)           // mục 9 hoặc 10, xong thì đặt lại thành FALSE
    ENDIF
ENDPROCEDURE

// Câu trạng thái ở trang 3, 6 và 7
FUNCTION CauTrangThai(May : INTEGER) RETURNS STRING
    DECLARE Cau : STRING
    IF DangChay[BoDangXem, May]
      THEN
        Cau ← "đang chạy"
      ELSE
        Cau ← KetQuaVuaChay(May)
        IF Cau = ""
          THEN
            Cau ← KetQuaDaLuu(May)
        ENDIF
        IF Cau = ""
          THEN
            Cau ← LyDoChuaKiem(May)
        ENDIF
    ENDIF
    RETURN Cau
ENDFUNCTION
```

- `ChayNen` chạy ở luồng riêng nên trong lúc chờ vẫn gõ lệnh được. Z3 có 30 giây, Lean có 300 giây. Z3 và Lean, hoặc hai bộ khác nhau, chạy cùng lúc được.
- `KetQuaVuaChay` rỗng khi chưa chạy hoặc chạy không được. `KetQuaDaLuu` chỉ có cho ví dụ bốn điểm, và chỉ khi mã SHA-256 đã lưu còn khớp với văn bản vừa sinh. Câu này ghi ngày chạy, để không lẫn với kết quả vừa chạy.
- `LyDoChuaKiem` ghi "chưa kiểm" kèm lý do, như máy chưa cài hoặc chạy quá giờ. Chưa ai gõ lệnh thì nó nhắc lệnh cần gõ.
- Trong lúc chờ, cứ 0,2 giây cửa sổ xem lại câu trạng thái, có đổi thì vẽ lại trang.

## 14. Đánh giá và chọn bậc

Trong code: `danh_gia.py`, các hàm `mse`, `r2`, `chia_tap`, `mse_kiem_cheo`, `them_bac`, `bac_toi_da`, `chon_bac` và `in_chon_bac`.

- **Vào:** `Goc` gồm `SoDiem` điểm, mỗi điểm một x và một y.
- **Ra:** bậc đa thức có sai số kiểm chéo nhỏ nhất, cùng MSE và R² trên tập kiểm tra để dành từ đầu.

Chấm điểm nghiệm `W` trên các hàng của `DuLieu`:

```
// MSE = SSE / số điểm
FUNCTION Mse RETURNS REAL
    CALL DungXY
    CALL TinhPhanDu
    RETURN TinhSse() / N
ENDFUNCTION

// R², bằng 1 khi mô hình đi qua mọi điểm
FUNCTION R2 RETURNS REAL
    DECLARE TrungBinh : REAL
    DECLARE Sst : REAL                         // tổng bình phương độ lệch của y so với trung bình
    DECLARE I : INTEGER
    CALL DungXY
    TrungBinh ← 0.0
    FOR I ← 1 TO N
        TrungBinh ← TrungBinh + Y[I] / N
    NEXT I
    Sst ← 0.0
    FOR I ← 1 TO N
        Sst ← Sst + (Y[I] - TrungBinh) ^ 2
    NEXT I
    IF Sst = 0.0
      THEN
        CALL BaoLoi("không xác định vì mọi y bằng nhau")
    ENDIF
    RETURN 1.0 - N * Mse() / Sst
ENDFUNCTION
```

Kiểm chéo và chọn bậc:

```
DECLARE Goc : ARRAY[1:100, 1:2] OF REAL        // x và y của từng điểm
DECLARE SoDiem : INTEGER                       // số điểm của Goc
DECLARE SoPhan : INTEGER                       // chia dữ liệu làm mấy phần
DECLARE PhanCua : ARRAY[1:100] OF INTEGER      // điểm thuộc phần nào, -1 là để dành
DECLARE BangMse : ARRAY[1:12] OF REAL          // MSE kiểm chéo của từng bậc

PROCEDURE ChonBacRoiCham
    DECLARE BacMax : INTEGER
    DECLARE Bac : INTEGER
    SoPhan ← 5
    CALL ChiaPhan(TRUE)
    BacMax ← 12
    IF BacToiDa() < BacMax
      THEN
        BacMax ← BacToiDa()
    ENDIF
    Bac ← ChonBac(BacMax)
    CALL LayTapHuanLuyen(-1, Bac)              // mọi điểm trừ các điểm để dành
    CALL HoiQuy
    CALL LayTapKiemTra(-1, Bac)                // chỉ các điểm để dành
    OUTPUT "Bậc ", Bac, ": MSE ", Mse(), ", R² ", R2()
ENDPROCEDURE

FUNCTION ChonBac(BacMax : INTEGER) RETURNS INTEGER
    DECLARE Bac : INTEGER
    DECLARE TotNhat : INTEGER
    IF (BacMax < 1) OR (BacMax > BacToiDa())
      THEN
        CALL BaoLoi("bậc tối đa không hợp lệ")
    ENDIF
    TotNhat ← 1
    FOR Bac ← 1 TO BacMax
        BangMse[Bac] ← MseKiemCheo(Bac)
        IF BangMse[Bac] < BangMse[TotNhat]     // bằng nhau thì giữ bậc nhỏ hơn
          THEN
            TotNhat ← Bac
        ENDIF
    NEXT Bac
    RETURN TotNhat
ENDFUNCTION

// Mỗi điểm được đoán đúng một lần, bởi nghiệm không học từ điểm đó
FUNCTION MseKiemCheo(Bac : INTEGER) RETURNS REAL
    DECLARE Tong : REAL
    DECLARE SoDaDoan : INTEGER
    DECLARE Phan : INTEGER
    Tong ← 0.0
    SoDaDoan ← 0
    FOR Phan ← 0 TO SoPhan - 1
        CALL LayTapHuanLuyen(Phan, Bac)
        CALL HoiQuy
        CALL LayTapKiemTra(Phan, Bac)
        Tong ← Tong + N * Mse()
        SoDaDoan ← SoDaDoan + N
    NEXT Phan
    RETURN Tong / SoDaDoan
ENDFUNCTION
```

Chia dữ liệu theo số thứ tự của điểm, không bốc ngẫu nhiên:

```
// Để dành thì cứ SoPhan điểm bỏ ra điểm cuối, các điểm còn lại lần lượt vào phần 0, 1, 2, …
PROCEDURE ChiaPhan(CoDeDanh : BOOLEAN)
    DECLARE I : INTEGER
    DECLARE Dem : INTEGER
    Dem ← 0
    FOR I ← 1 TO SoDiem
        IF CoDeDanh AND (MOD(I, SoPhan) = 0)
          THEN
            PhanCua[I] ← -1
          ELSE
            PhanCua[I] ← MOD(Dem, SoPhan)
            Dem ← Dem + 1
        ENDIF
    NEXT I
    IF (SoPhan < 2) OR (SoPhan > Dem)
      THEN
        CALL BaoLoi("số phần phải từ 2 tới số điểm")
    ENDIF
ENDPROCEDURE

PROCEDURE LayTapHuanLuyen(Phan : INTEGER, Bac : INTEGER)
    DECLARE I : INTEGER
    N ← 0
    FOR I ← 1 TO SoDiem
        IF (PhanCua[I] <> Phan) AND (PhanCua[I] <> -1)
          THEN
            CALL ThemHang(I, Bac)
        ENDIF
    NEXT I
ENDPROCEDURE

PROCEDURE LayTapKiemTra(Phan : INTEGER, Bac : INTEGER)
    DECLARE I : INTEGER
    N ← 0
    FOR I ← 1 TO SoDiem
        IF PhanCua[I] = Phan
          THEN
            CALL ThemHang(I, Bac)
        ENDIF
    NEXT I
ENDPROCEDURE

// Thêm hàng x, x², …, y của điểm thứ I vào cuối DuLieu
PROCEDURE ThemHang(I : INTEGER, Bac : INTEGER)
    DECLARE J : INTEGER
    N ← N + 1
    FOR J ← 1 TO Bac
        DuLieu[N, J] ← Goc[I, 1] ^ J
    NEXT J
    DuLieu[N, Bac + 1] ← Goc[I, 2]
    SoO[N] ← Bac + 1
ENDPROCEDURE

// Bậc d cần ít nhất d + 1 giá trị x khác nhau trong mỗi tập huấn luyện
FUNCTION BacToiDa RETURNS INTEGER
    DECLARE Phan : INTEGER
    DECLARE ItNhat : INTEGER
    ItNhat ← SoDiem
    FOR Phan ← 0 TO SoPhan - 1
        CALL LayTapHuanLuyen(Phan, 1)
        IF SoXKhacNhau() < ItNhat
          THEN
            ItNhat ← SoXKhacNhau()
        ENDIF
    NEXT Phan
    RETURN ItNhat - 1
ENDFUNCTION

FUNCTION SoXKhacNhau RETURNS INTEGER
    DECLARE Dem : INTEGER
    DECLARE I : INTEGER
    Dem ← 0
    FOR I ← 1 TO N
        IF ChuaGap(I)
          THEN
            Dem ← Dem + 1
        ENDIF
    NEXT I
    RETURN Dem
ENDFUNCTION

// TRUE khi các hàng phía trên hàng I không có x này
FUNCTION ChuaGap(I : INTEGER) RETURNS BOOLEAN
    DECLARE J : INTEGER
    DECLARE KetQua : BOOLEAN
    KetQua ← TRUE
    FOR J ← 1 TO I - 1
        IF DuLieu[J, 1] = DuLieu[I, 1]
          THEN
            KetQua ← FALSE
        ENDIF
    NEXT J
    RETURN KetQua
ENDFUNCTION
```

- Code đếm số x khác nhau bằng cách sắp xếp rồi gom nhóm (`groupby`), kết quả như nhau.
- Lệnh `python3 -m hoi_quy_chinh_xac.danh_gia` chỉ chọn bậc khi có từ 10 điểm trở lên và các biến là x, x², x³, … của cùng một x.
- Lệnh đó còn chọn bậc thêm một lượt với `HoiQuyFloat` của mục 7 thay cho `HoiQuy`. Điểm số vẫn tính bằng phân số. Bậc nào `float` không giải được thì coi MSE là vô hạn.

**Ví dụ bốn điểm.** SSE = 7/10 nên MSE = 7/40. Trung bình của y là 9/4, Sst = 19/4, nên R² = 1 − (7/10) / (19/4) = 81/95. Chia 2 phần thì học từ (1, 2), (3, 4) được y = 1 + x, đoán hai điểm kia sai 0 và 1. Học từ (0, 1), (2, 2) được y = 1 + x/2, đoán hai điểm kia sai −1/2 và −3/2. MSE kiểm chéo là (0 + 1 + 1/4 + 9/4) / 4 = 7/8, gấp 5 lần MSE trên dữ liệu đã học.

**Vì sao phải kiểm chéo.** Đa thức bậc thấp là trường hợp riêng của đa thức bậc cao hơn, nên trên dữ liệu đã học, tăng bậc thì MSE không bao giờ tăng. Chấm như vậy luôn thiên về bậc cao nhất. Kiểm chéo chấm trên điểm chưa học, nên MSE tăng lại khi mô hình bắt đầu học cả nhiễu.

**Vì sao `BacToiDa` đúng.** Một đa thức khác 0 có bậc không quá d có nhiều nhất d nghiệm. Có d + 1 giá trị x khác nhau thì không đa thức nào như vậy bằng 0 tại mọi x, tức các cột 1, x, …, xᵈ độc lập tuyến tính và nghiệm là duy nhất.

## 15. Code thay IF bằng gì

Nhóm tự đặt quy tắc không dùng `if`, `elif`, `else`. Quy tắc này áp dụng cho code, không áp dụng cho mã giả. Bảng dưới cho biết mỗi kiểu `IF` ở trên được viết thế nào trong code.

| Trong mã giả | Trong code | Ví dụ |
|---|---|---|
| `IF sai THEN CALL BaoLoi` | `điều_kiện and báo_lỗi()`, hoặc `assert` | `hoi_quy.py`, `ma_tran_X` |
| `IF ô này lớn hơn THEN` ghi nhớ hàng | `max(…, key=…)` | `giai_he.py`, `chon_chot` |
| `IF Chot = 0.0 THEN CALL BaoLoi` | `try … except ZeroDivisionError` | `giai_he.py`, `giai` |
| `IF I <> C THEN` | lặp trên `[*range(c), *range(c + 1, n)]` | `giai_he.py`, `giai` |
| `IF Tong <> 0.0 THEN BangKhong ← FALSE` | `all(x == 0 for x in …)` | `chung_chi.py`, `kiem_chung` |
| `IF … THEN` chữ này `ELSE` chữ kia | `[chữ_khi_sai, chữ_khi_đúng][điều_kiện]` | `main.py`, `giai_va_kiem_chung` |
| `CASE OF Ten` | tìm trong danh sách cặp (tên lệnh, hàm) bằng `next(filter(…))` | `trang.py`, `Phien.lenh` |
