"""Đổi các file StRD gốc của NIST thành CSV cho thư viện.

Chạy python3 -m hoi_quy_chinh_xac.doi_nist sau khi tải theo du_lieu/NGUON.md.
"""
import csv
import hashlib
import re
import sys
from pathlib import Path

from hoi_quy_chinh_xac.nhap_du_lieu import doc_so

DU_LIEU = Path(__file__).resolve().parent / "du_lieu"

# Tên file gốc, bậc đa thức và SHA-256 của nguyên bản, kể cả ký tự xuống dòng.
BO_NIST = [
    ("Norris", 1, "5ab6906c68a9c4b2eb1661c0cd7d2a09f5a469a6d4e05b6b691f190f5f7b944f"),
    ("Longley", 1, "fc4b0c824f8f0b834eb8e7d1c4c7e0b3cebdd7987bcb085e8f5e1007582480ea"),
    ("Filip", 10, "403b34689e401d915cb28bd69311d3ca5c3007d88d3b670b00e3203042315072"),
]


def _bao_loi(thong_bao):
    raise ValueError(thong_bao)


def doc_goc(tep, sha256):
    """Kiểm tra byte gốc trước khi giải mã hoặc tách dòng."""
    noi_dung = Path(tep).read_bytes()
    hashlib.sha256(noi_dung).hexdigest() != sha256 and _bao_loi(f"{tep}: sai SHA-256")
    return noi_dung.decode("ascii").splitlines()


def trich_muc(cac_dong, ten_muc):
    """NIST đánh số từ 1 và tính cả dòng cuối của mỗi mục."""
    mau = re.compile(rf"\s*{re.escape(ten_muc)}\s+\(lines\s+(\d+)\s+to\s+(\d+)\)\s*")
    khop = next(filter(None, map(mau.fullmatch, cac_dong)), None)
    khop or _bao_loi(f"Không tìm thấy phạm vi dòng của mục {ten_muc}")
    dau, cuoi = map(int, khop.groups())
    1 <= dau <= cuoi or _bao_loi(f"Phạm vi dòng không hợp lệ cho mục {ten_muc}")
    cuoi > len(cac_dong) and _bao_loi(f"Thiếu dòng trong mục {ten_muc}, cần tới dòng {cuoi}")
    return cac_dong[dau - 1:cuoi]


def _doi_hang(dong, so_cot, bac):
    """Giữ nguyên chuỗi số gốc, chỉ tính các cột lũy thừa mới."""
    o = dong.split()
    (so_cot < 2 or len(o) != so_cot) and _bao_loi("Dòng dữ liệu thiếu hoặc thừa cột")
    y, *x = o
    bac > 1 and len(x) != 1 and _bao_loi("Đa thức bậc cao cần đúng một biến x")
    _, gia_tri, *_ = [doc_so(chu) for chu in o]   # ô nào không phải số thì dừng ở đây
    luy_thua = [gia_tri ** k for k in range(2, bac + 1)]
    return x + [f"{q.numerator}/{q.denominator}" for q in luy_thua] + [y]


def doi_tep(tep_goc, tep_csv, bac, sha256):
    """Chỉ mở CSV để ghi sau khi đã kiểm tra và chuyển được tất cả các hàng."""
    dong = trich_muc(doc_goc(tep_goc, sha256), "Data")
    so_cot = len(dong[0].split())
    hang = [_doi_hang(d, so_cot, bac) for d in dong]
    tieu_de = [f"x{i}" for i in range(1, len(hang[0]))] + ["y"]
    with Path(tep_csv).open("w", encoding="utf-8", newline="") as f:
        ghi = csv.writer(f, lineterminator="\n")
        ghi.writerow(tieu_de)
        ghi.writerows(hang)
    return len(hang)


def _doi_mot_bo(ten, bac, sha256):
    goc = DU_LIEU / "goc" / f"{ten}.dat"
    dich = DU_LIEU / f"{ten.lower()}.csv"
    try:
        n = doi_tep(goc, dich, bac, sha256)
        print(f"{ten}: đã ghi {n} điểm vào {dich.name}")
        return True
    except (OSError, ValueError, ArithmeticError, csv.Error) as loi:
        print(f"{ten}: không đổi được. {loi}", file=sys.stderr)
        return False


def main():
    for luong in (sys.stdout, sys.stderr):
        hasattr(luong, "reconfigure") and luong.reconfigure(encoding="utf-8")
    # Cần thử hết danh sách ngay cả khi bộ đầu tiên lỗi.
    ket_qua = [_doi_mot_bo(*bo) for bo in BO_NIST]
    return int(not all(ket_qua))


__name__ == "__main__" and sys.exit(main())
