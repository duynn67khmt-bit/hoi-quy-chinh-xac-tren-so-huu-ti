"""Sinh câu hỏi SMT-LIB về tính tối ưu duy nhất và chạy Z3 cho ví dụ 4 điểm.

    python3 -m hoi_quy_chinh_xac.sinh_smt2
"""
import hashlib
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from fractions import Fraction
from pathlib import Path

from hoi_quy_chinh_xac.hoi_quy import hoi_quy, ma_tran_X, vector_y

THU_MUC_Z3 = Path(__file__).resolve().parent / "z3"
BON_DIEM = [[0, 1], [1, 2], [2, 2], [3, 4]]


def so_smt2(x):
    """Viết số hữu tỉ chính xác, kể cả giá trị nhị phân thật của float."""
    q = Fraction(x)
    tu, mau = abs(q.numerator), q.denominator
    tri_tuyet_doi = mau == 1 and str(tu) or f"(/ {tu} {mau})"
    return q < 0 and f"(- {tri_tuyet_doi})" or tri_tuyet_doi


def _binh_phuong_sai_so(hang, y, bien):
    # Cột đầu của X là cột 1 nên số hạng đầu tiên luôn là v0.
    tich = [f"(* {so_smt2(x)} {v})" for x, v in zip(hang[1:], bien[1:], strict=True)]
    du_doan = tich and f"(+ v0 {' '.join(tich)})" or "v0"
    return f"  (binh_phuong (- {du_doan} {so_smt2(y)}))"


def sinh_smt2(rows, w):
    """Hỏi liệu có v khác w với SSE(v) <= SSE(w). Z3 tự tính cả hai vế."""
    X = ma_tran_X(rows)
    n = len(X[0])
    w = list(w)
    assert len(w) == n, f"sinh_smt2: w có {len(w)} phần tử, cần {n}"
    bien = [f"v{i}" for i in range(n)]
    nghiem = [so_smt2(x) for x in w]
    tham_so = " ".join(f"({v} Real)" for v in bien)
    khac = " ".join(f"(distinct {v} {q})" for v, q in zip(bien, nghiem, strict=True))

    dong = [
        "; Có nghiệm v khác w nào mà SSE(v) <= SSE(w) không?",
        "; unsat: không có, w là nghiệm tối ưu duy nhất.",
        "(set-logic QF_NRA)",
        "(define-fun binh_phuong ((t Real)) Real (* t t))",
        f"(define-fun sse ({tham_so}) Real (+",
    ]
    dong.extend(_binh_phuong_sai_so(hang, y, bien) for hang, y in zip(X, vector_y(rows), strict=True))
    dong.append("))")
    dong.extend(f"(declare-const {v} Real)" for v in bien)
    dong.append(f"(assert (or {khac}))")
    dong.append(f"(assert (<= (sse {' '.join(bien)}) (sse {' '.join(nghiem)})))")
    dong.append("(check-sat)")
    return "\n".join(dong) + "\n"


def _het_gio(giay):
    raise subprocess.TimeoutExpired("z3", giay)


def chay_z3(noi_dung, giay=60):
    """Đưa bài toán cho Z3, trả về (câu trả lời, phiên bản). Quá `giay` giây thì ném TimeoutExpired."""
    phien_ban = subprocess.run(
        ["z3", "-version"], capture_output=True, encoding="utf-8", timeout=giay, check=True,
    )
    # -in: đưa thẳng nội dung, vì trên Windows Z3 không mở được file nằm trong thư mục có dấu tiếng Việt.
    # -T: Z3 tự dừng khi hết giờ, nên đóng chương trình này giữa chừng thì không còn z3 chạy ngầm.
    kq = subprocess.run(
        ["z3", f"-T:{giay}", "-smt2", "-in"], input=noi_dung,
        capture_output=True, encoding="utf-8", timeout=giay + 5, check=True,
    )
    kq.stdout.strip() == "timeout" and _het_gio(giay)
    return kq.stdout.strip(), phien_ban.stdout.strip()


def ma_sha256(tep):
    """Chuẩn hóa CRLF thành LF trước khi băm như cong_cu/khoa.py."""
    return hashlib.sha256(tep.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main():
    for luong in (sys.stdout, sys.stderr):
        hasattr(luong, "reconfigure") and luong.reconfigure(encoding="utf-8")
    THU_MUC_Z3.mkdir(exist_ok=True)
    tep = THU_MUC_Z3 / "toi_uu.smt2"
    tep.write_text(sinh_smt2(BON_DIEM, hoi_quy(BON_DIEM)), encoding="utf-8", newline="\n")
    try:
        tra_loi, phien_ban = chay_z3(tep.read_text(encoding="utf-8"))
    except FileNotFoundError:
        print("chưa kiểm vì không tìm thấy chương trình z3 trong PATH.")
        return 1
    except OSError as loi:
        print(f"chưa kiểm vì máy không cho chạy z3. {loi}")
        return 1
    except subprocess.TimeoutExpired:
        print("chưa kiểm vì Z3 quá giờ.")
        return 1
    except subprocess.CalledProcessError as loi:
        print("chưa kiểm vì Z3 báo lỗi.", loi.stderr or loi.stdout, file=sys.stderr)
        return 1

    ngay = datetime.now(timezone(timedelta(hours=7))).date()
    bao_cao = (
        f"File: {tep.name}\n"
        f"SHA-256: {ma_sha256(tep)}\n"
        f"Z3: {phien_ban.removeprefix('Z3 version ')}\n"
        f"Ngày chạy: {ngay}\n"
        f"Trả lời: {tra_loi}\n"
    )
    (THU_MUC_Z3 / "ket_qua.txt").write_text(bao_cao, encoding="utf-8", newline="\n")
    print(bao_cao, end="")
    return int(tra_loi != "unsat")


__name__ == "__main__" and sys.exit(main())
