"""Chạy cả quy trình hồi quy chính xác bằng một lệnh.

    python3 main.py               ví dụ 4 điểm, rồi mọi file .csv trong du_lieu/
    python3 main.py a.csv b.csv   các file CSV chỉ định, để thử dữ liệu của mình

Mỗi bộ dữ liệu đi qua 5 bước:
1. Đọc CSV thành số Fraction (nhap_du_lieu).
2. Kiểm tra hạng cột của X để biết nghiệm tối ưu có duy nhất hay không (chung_chi).
3. Giải hồi quy khi nghiệm là duy nhất (hoi_quy, bên trong gọi giai_he).
4. Kiểm chứng nghiệm là tối ưu: Xᵀ(Xw − y) = 0 (chung_chi).
5. Ghi bài toán cho Z3 và chứng minh cho Lean vào chung_minh/ (sinh_smt2, sinh_lean).
Sau đó kiểm quy tắc của nhóm (kiem_rang_buoc) và chạy mọi test (kiem_tra, bằng Pytest).
Thoát với mã 0 khi mọi phần đều đạt, mã 1 khi có phần chưa đạt.
"""
import csv
import glob
import importlib.util
import os
import subprocess
import sys
import tempfile
from decimal import Decimal
from fractions import Fraction
from itertools import chain, count
from pathlib import Path

from hoi_quy_chinh_xac.nhap_du_lieu import doc
from hoi_quy_chinh_xac.hoi_quy import hoi_quy, ma_tran_X, vector_y, tich_vo_huong
from hoi_quy_chinh_xac.chung_chi import du_hang_cot, kiem_chung
from hoi_quy_chinh_xac.kiem_rang_buoc import kiem_tra_tep
from hoi_quy_chinh_xac.sinh_lean import sinh_lean
from hoi_quy_chinh_xac.sinh_smt2 import sinh_smt2

# Thư mục chứa main.py, để tìm du_lieu/ đúng chỗ dù chạy lệnh từ thư mục nào.
THU_MUC = os.path.dirname(os.path.abspath(__file__))

# Ví dụ 4 điểm (0,1), (1,2), (2,2), (3,4): nghiệm đúng là y = 9/10 + 9/10·x.
VI_DU_4_DIEM = "x,y\n0,1\n1,2\n2,2\n3,4\n"


# ---------- Bước 1: chọn dữ liệu ----------

def ghi_vi_du(thu_muc):
    """Ghi ví dụ 4 điểm ra file CSV, để bước đọc dữ liệu cũng được chạy thật."""
    print("Chạy ví dụ 4 điểm có sẵn trước các file CSV trong du_lieu/.\n")
    tep = os.path.join(thu_muc, "vi_du_4_diem.csv")
    with open(tep, "w", encoding="utf-8") as f:
        f.write(VI_DU_4_DIEM)
    return [tep]


def cac_tep_csv(thu_muc):
    """Lấy các file CSV trong du_lieu/ theo thứ tự tên."""
    return sorted(filter(Path.is_file, (Path(thu_muc) / "du_lieu").glob("*.csv")))


# ---------- Bước 2 tới 4: giải và kiểm chứng ----------

def tong_binh_phuong_sai_so(rows, w):
    """SSE = tổng (x·w − y)² trên mọi điểm, tính chính xác bằng Fraction."""
    du_doan = [tich_vo_huong(hang, w) for hang in ma_tran_X(rows)]
    return sum(((d - y) ** 2 for d, y in zip(du_doan, vector_y(rows), strict=True)), Fraction(0))


def _hien_thi(q, chu_so=7):
    """Chỉ làm tròn khi in. Decimal tránh in nhầm số rất nhỏ thành 0."""
    return format(Decimal(q.numerator) / Decimal(q.denominator), f".{chu_so}g")


def so_gon(x):
    """Giữ nguyên số ngắn, đánh dấu ≈ khi phải rút gọn phân số dài."""
    try:
        chuoi = str(x)
    except ValueError:  # Python giới hạn số chữ số khi in số nguyên rất lớn.
        chuoi = ""
    return chuoi and len(chuoi) <= 24 and chuoi or "≈" + _hien_thi(Fraction(x), 15)


def mo_ta_mo_hinh(w):
    """Viết nghiệm thành công thức, ví dụ: y = 9/10 + (9/10)·x1."""
    cac_so_hang = [so_gon(w[0])] + [f"({so_gon(he_so)})·x{i}" for i, he_so in enumerate(w[1:], start=1)]
    bieu_thuc = " + ".join(cac_so_hang)
    dau = "≈" in bieu_thuc and "≈" or "="
    return f"y {dau} {bieu_thuc.replace('≈', '')}"


def giai_va_kiem_chung(rows):
    """Giải, in nghiệm và kết quả kiểm chứng. Trả True khi nghiệm qua được kiểm chứng."""
    w = hoi_quy(rows)
    dung = kiem_chung(rows, w)
    # Định dạng đủ các số trước khi in, tránh in dở nếu số quá dài.
    print(
        f"  Nghiệm w   : [{', '.join(map(so_gon, w))}]",
        f"  Mô hình    : {mo_ta_mo_hinh(w)}",
        f"  SSE        : {so_gon(tong_binh_phuong_sai_so(rows, w))}",
        f"  Kiểm chứng : Xᵀ(Xw − y) = 0 {['SAI', 'ĐÚNG'][dung]}",
        sep="\n",
    )
    return dung


# ---------- Bước 5: file cho Z3 và Lean ----------

def ghi_chung_minh(ten, rows, thu_muc):
    """Ghi <ten>.smt2 và <ten>.lean để Z3 và Lean kiểm lại nghiệm. Không ghi được thì chỉ báo, vì nghiệm vẫn đúng."""
    w = hoi_quy(rows)
    try:
        noi_dung = [(ten + ".smt2", sinh_smt2(rows, w)), (ten + ".lean", sinh_lean(rows, w))]
        thu_muc.mkdir(exist_ok=True)
        for ten_tep, chu in noi_dung:
            (thu_muc / ten_tep).write_text(chu, encoding="utf-8", newline="\n")
        print("  Đã ghi     :", ", ".join(f"{thu_muc.name}/{ten_tep}" for ten_tep, _ in noi_dung))
    except OSError as loi:
        print(f"  Z3 và Lean : không ghi được file ({loi})")
    except ValueError:   # Python không viết số nguyên dài hơn 4.300 chữ số
        print("  Z3 và Lean : không ghi được file vì có số quá dài")


# ---------- Chạy một file ----------

def _bao_tep_rong():
    raise ValueError("Cần ít nhất một hàng dữ liệu sau tiêu đề")


def ten_khong_trung(cac_tep):
    """Tên file chứng minh cho từng bộ. CSV trùng tên ở thư mục khác thì thêm _2, _3, … để không ghi đè nhau."""
    ten = []
    for goc in (Path(tep).stem for tep in cac_tep):
        thu = chain([goc], (f"{goc}_{lan}" for lan in count(2)))
        # So chữ thường, vì Windows và macOS coi So.lean và so.lean là một file.
        ten.append(next(filter(lambda t: t.lower() not in [cu.lower() for cu in ten], thu)))
    return ten


def chay_mot_tep(tep, cho_ghi=None, ten=""):
    """Chạy các bước cho một file CSV. Trả False khi file hỏng hoặc nghiệm không qua kiểm chứng.

    `cho_ghi` là thư mục nhận file cho Z3 và Lean, để trống thì bỏ qua bước 5.
    `ten` là tên hai file đó, để trống thì lấy tên file CSV.

    File hỏng chỉ bị báo lỗi, không làm dừng chương trình, để các file sau vẫn được giải.
    Bộ thiếu hạng không phải lỗi: chỉ báo là nghiệm không duy nhất rồi thôi, không giải.
    """
    print(f"Bộ dữ liệu: {os.path.basename(tep)}")
    try:
        rows = doc(tep) or _bao_tep_rong()
        du_hang = du_hang_cot(rows)
        print(f"  Số điểm    : {len(rows)}")
        print("  Hạng cột   :", ["Thiếu hạng, nghiệm tối ưu không duy nhất", "Đủ hạng, nghiệm tối ưu duy nhất"][du_hang])
        dat = not du_hang or giai_va_kiem_chung(rows)
        dat and du_hang and cho_ghi and ghi_chung_minh(ten or Path(tep).stem, rows, cho_ghi)
        return dat
    except (OSError, csv.Error, ValueError, ArithmeticError) as loi:
        print(f"  Lỗi dữ liệu: {loi}")
        return False


# ---------- Kiểm tra dự án ----------

def kiem_quy_tac_du_an():
    """In kết quả kiểm quy tắc cho các file .py đã có code. Trả True khi mọi file đều sạch."""
    print("Quy tắc của nhóm (kiem_rang_buoc):")
    da_co_code = filter(lambda tep: os.path.getsize(tep) > 0, sorted(glob.glob(os.path.join(THU_MUC, "*.py"))))
    ket_qua = [(os.path.basename(tep), kiem_tra_tep(tep)) for tep in da_co_code]
    for ten, vi_pham in ket_qua:
        print(f"  {ten:20}: {'; '.join(vi_pham) or 'sạch'}")
    return not any(vi_pham for _, vi_pham in ket_qua)


def chay_test():
    """Chạy mọi test trong kiem_tra.py bằng Pytest. Trả True khi tất cả đều đạt."""
    kq = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", os.path.join(THU_MUC, "kiem_tra.py")],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    dong = kq.stdout.strip().splitlines() or [kq.stderr.strip()]
    # Dòng cuối của Pytest có thời gian chạy ("... in 0.05s"): bỏ đi để lần nào cũng in giống nhau.
    print("Test của nhóm (kiem_tra, bằng Pytest):", dong[-1].partition(" in ")[0])
    for test_hong in filter(lambda d: d.startswith(("FAILED", "ERROR")), dong):
        print(" ", test_hong)
    return kq.returncode == 0


def bo_qua_test():
    """Dùng khi máy chưa cài Pytest, hoặc khi chính Pytest đang gọi main (tránh gọi nhau vô tận)."""
    print("Test của nhóm (kiem_tra, bằng Pytest): bỏ qua, chưa cài Pytest hoặc đang chạy trong Pytest")
    return True


# ---------- Chạy tất cả ----------

def chay(cac_tep=(), cho_ghi=None):
    """Chạy toàn bộ quy trình. Trả list tên các phần chưa đạt, rỗng nếu mọi phần đều đạt."""
    with tempfile.TemporaryDirectory() as thu_muc_tam:
        tep_csv = list(cac_tep) or ghi_vi_du(thu_muc_tam) + cac_tep_csv(THU_MUC)
        ket_qua = []
        for tep, ten in zip(tep_csv, ten_khong_trung(tep_csv), strict=True):
            ket_qua.append((os.path.basename(tep), chay_mot_tep(tep, cho_ghi, ten)))
            print()
    ket_qua.append(("quy tắc của nhóm", kiem_quy_tac_du_an()))
    print()
    chay_duoc_test = importlib.util.find_spec("pytest") is not None and "PYTEST_CURRENT_TEST" not in os.environ
    ket_qua.append(("test của nhóm", [bo_qua_test, chay_test][chay_duoc_test]()))
    return [ten for ten, _ in filter(lambda k: not k[1], ket_qua)]


def main():
    """Chạy với các file CSV ghi sau tên lệnh, in kết luận và thoát với mã 0 hoặc 1."""
    for luong in (sys.stdout, sys.stderr):
        hasattr(luong, "reconfigure") and luong.reconfigure(encoding="utf-8")
    chua_dat = chay(sys.argv[1:], Path(THU_MUC) / "chung_minh")
    co_loi = len(chua_dat) > 0
    ket_luan = ["mọi phần đã chạy đều đạt", f"chưa đạt ở: {', '.join(chua_dat)}"][co_loi]
    print(f"\nKẾT LUẬN: {ket_luan}", file=[sys.stdout, sys.stderr][co_loi])
    sys.exit(int(co_loi))


# Chỉ chạy khi gọi trực tiếp `python3 main.py`, không chạy khi file khác import main.
# Viết bằng `and` thay cho `if __name__ == "__main__":` vì nhóm không dùng if.
__name__ == "__main__" and main()
