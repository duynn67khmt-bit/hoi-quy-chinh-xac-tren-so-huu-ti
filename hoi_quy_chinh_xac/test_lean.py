"""Kiểm tra phần sinh văn bản, báo cáo và các chứng minh bằng Lean 4 thật."""
import hashlib
import re
import subprocess
import unittest
from datetime import date
from fractions import Fraction as F
from pathlib import Path

from hoi_quy_chinh_xac import sinh_lean as lean
from hoi_quy_chinh_xac.doi_chieu_float import hoi_quy_float, vi_du_bac_ba
from hoi_quy_chinh_xac.doi_nist import DU_LIEU
from hoi_quy_chinh_xac.hoi_quy import hoi_quy, tich_vo_huong
from hoi_quy_chinh_xac.nhap_du_lieu import doc

THU_MUC = Path(__file__).resolve().parent / "lean"
DAT = "biên dịch xong, không có sorryAx"
BON_DIEM = [[0, 1], [1, 2], [2, 2], [3, 4]]
NHIEU_BIEN = [[-1, 0, F(-10, 3)], [0, F(1, 3), F(-7, 3)], [0, -1, 2], [F(1, 2), -2, F(17, 3)]]
CHI_HE_SO_CHAN = [[-1], [2], [3]]


def _phien_ban():
    return (THU_MUC / "lean-toolchain").read_text(encoding="utf-8").strip().split(":v")[1]


def _mau():
    return lean.sinh_lean(BON_DIEM, hoi_quy(BON_DIEM))


def test_sinh_lean_trung_tung_byte_voi_mau():
    assert _mau().encode("utf-8") == (THU_MUC / "ToiUu.lean").read_bytes()


def test_lean_so_am_phan_so_va_float():
    rows = [[-3, "-6/20"], [0.1, 5], [F(1, 3), -0.1]]
    w = [-0.1, F(-4, 3)]
    ma = lean.sinh_lean(rows, w)
    q = "3602879701896397/36028797018963968"
    assert "([1, -3], -3/10)" in ma
    assert f"([1, {q}], 5)" in ma and f"([1, 1/3], -{q})" in ma
    assert f"def w : List Rat := [-{q}, -4/3]" in ma
    sse = sum((F(w[0]) + w[1] * F(x) - F(y)) ** 2 for x, y in rows)
    assert f"theorem gia_tri : SSE duLieu w = {sse} := by decide +kernel" in ma


def test_lean_khong_dung_lenh_cam():
    for rows in (BON_DIEM, NHIEU_BIEN, CHI_HE_SO_CHAN):
        ma = re.sub(r"/-.*?-/|--[^\n]*", "", lean.sinh_lean(rows, hoi_quy(rows)), flags=re.S)
        assert not re.search(r"\b(sorry|sorryAx|admit|native_decide|axiom|set_option|unsafe|implemented_by)\b", ma)


def test_lean_ma_tran_trong_chung_minh_nhan_xtx_ra_don_vi():
    for rows in (CHI_HE_SO_CHAN, BON_DIEM, NHIEU_BIEN, vi_du_bac_ba()):
        ma = lean.sinh_lean(rows, hoi_quy(rows))
        # Đọc lại M trong văn bản, độc lập với cách tính nghịch đảo của trình sinh.
        phan_M = ma.split("def M : List (List Rat) := ", 1)[1].split("\n\n", 1)[0]
        M = [list(map(F, hang.split(","))) for hang in re.findall(r"\[([^\[\]]+)\]", phan_M)]
        p = len(rows[0])
        X = [[F(1), *map(F, hang[:-1])] for hang in rows]
        XTX = [[sum(x[i] * x[j] for x in X) for j in range(p)] for i in range(p)]
        don_vi = [[int(i == j) for j in range(p)] for i in range(p)]
        assert [[tich_vo_huong(m, cot) for cot in zip(*XTX, strict=True)] for m in M] == don_vi
        assert f"XtR duLieu w = {[0] * p} := by decide +kernel" in ma
        assert f"M.map (XtX duLieu) = {don_vi} := by decide +kernel" in ma
        assert f"toi_uu_tong_quat duLieu v w {p} XtR_bang_0" in ma
        assert f"(hv : v.length = {p})" in ma and f"duy_nhat_tong_quat duLieu v w {p} M" in ma


def test_lean_sai_do_dai_nghiem():
    for w in ([], [0], [1, 2, 3]):
        with unittest.TestCase().assertRaises(AssertionError) as loi:
            lean.sinh_lean(BON_DIEM, w)
        assert str(loi.exception) == f"sinh_lean: w có {len(w)} phần tử, cần 2"


def test_lean_thieu_hang_cot():
    with unittest.TestCase().assertRaises(ZeroDivisionError) as loi:
        lean.sinh_lean([[0, 0, 1], [1, 2, 3], [2, 4, 5]], [1, 2, 0])
    assert str(loi.exception) == "ma trận suy biến, hệ không có nghiệm duy nhất"


def test_lean_kiem_ma_thoat_va_tien_de_cua_tung_dinh_ly(monkeypatch):
    a = "'toi_uu' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
    b = "'duy_nhat' depends on axioms: [propext, Classical.choice, Quot.sound]\n"

    def chay(lenh, *, cwd, timeout, stdout, stderr, encoding, input):
        assert cwd == THU_MUC and timeout == 17 and encoding == "utf-8"
        assert stdout == subprocess.PIPE and stderr == subprocess.STDOUT
        kq, dau_vao = next(hai_lenh)
        assert lenh == kq.args and input == dau_vao
        return kq

    monkeypatch.setattr(lean.subprocess, "run", chay)
    for ma, dau_ra, ket_luan in (
        (0, a + b, DAT),
        (1, a + b, "không đạt"),
        (0, "", "không đạt"),
        (0, a, "không đạt"),
        (0, b, "không đạt"),
        (0, a + a, "không đạt"),
        (0, a + b + b, "không đạt"),
        (0, a.replace("]", ", sorryAx]") + b, "không đạt"),
        (0, a + b.replace("]", ", M._native.native_decide.ax_1_1]"), "không đạt"),
        (0, a + b.replace("]", ", tu_dat]"), "không đạt"),
        (0, a.replace("Quot.sound", "Quot.soundGia") + b, "không đạt"),
    ):
        hai_lenh = iter((
            (subprocess.CompletedProcess(["lean", "--version"], 0, "Lean (version 4.37.1, x86_64)\n"), ""),
            (subprocess.CompletedProcess(["lean", "--stdin"], ma, dau_ra), "chứng minh"),
        ))
        assert lean.chay_lean("chứng minh", giay=17) == (ket_luan, "4.37.1", dau_ra)


def test_lean_bao_cao_khop_file_va_toolchain(tmp_path):
    ma = (THU_MUC / "ToiUu.lean").read_bytes().replace(b"\r\n", b"\n")
    bam = hashlib.sha256(ma).hexdigest()
    crlf = tmp_path / "CRLF.lean"
    crlf.write_bytes(ma.replace(b"\n", b"\r\n"))
    assert lean.ma_sha256(crlf) == bam
    bao_cao = (THU_MUC / "ket_qua.txt").read_bytes()
    assert b"\r" not in bao_cao and bao_cao.endswith(b"\n")
    dong = bao_cao.decode("utf-8").splitlines()
    assert len(dong) == 5 and dong[:3] == ["File: ToiUu.lean", f"SHA-256: {bam}", f"Lean: {_phien_ban()}"]
    ngay = date.fromisoformat(dong[3].removeprefix("Ngày chạy: "))
    assert dong[3] == f"Ngày chạy: {ngay}" and dong[4] == f"Trả lời: {DAT}"


def test_lean_chua_kiem_giu_nguyen_bao_cao(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(lean, "THU_MUC_LEAN", tmp_path)
    cu = tmp_path / "ket_qua.txt"
    cu.write_bytes(b"bao cao cu\r\n")

    def khong_chay_duoc(noi_dung):
        raise loi

    monkeypatch.setattr(lean, "chay_lean", khong_chay_duoc)
    for loi in (FileNotFoundError("lean"), PermissionError("lean"), subprocess.TimeoutExpired("lean", 300)):
        assert lean.main() == 1
        assert "chưa kiểm vì" in capsys.readouterr().out
        assert cu.read_bytes() == b"bao cao cu\r\n"
        assert (tmp_path / "ToiUu.lean").read_bytes() == _mau().encode("utf-8")


def test_lean_khong_khoi_dong_duoc_thi_chua_kiem(tmp_path, monkeypatch, capsys):
    """Có elan nhưng chưa tải được Lean: chưa kiểm gì cả, nên không được ghi đè báo cáo cũ thành không đạt."""
    monkeypatch.setattr(lean, "THU_MUC_LEAN", tmp_path)
    (tmp_path / "ket_qua.txt").write_bytes(b"bao cao cu\r\n")
    monkeypatch.setattr(lean.subprocess, "run", lambda lenh, **_: subprocess.CompletedProcess(lenh, 1, "error: could not download\n"))
    assert lean.main() == 1 and "chưa kiểm vì" in capsys.readouterr().out
    assert (tmp_path / "ket_qua.txt").read_bytes() == b"bao cao cu\r\n"


def test_lean_khong_dat_ghi_dung_ket_luan(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(lean, "THU_MUC_LEAN", tmp_path)
    monkeypatch.setattr(lean, "chay_lean", lambda noi_dung: ("không đạt", "4.37.1", "lỗi chứng minh\n"))
    assert lean.main() == 1
    bao_cao = (tmp_path / "ket_qua.txt").read_bytes()
    assert b"\r" not in bao_cao and bao_cao.count(b"\n") == 5
    assert bao_cao.decode("utf-8").endswith("Trả lời: không đạt\n")
    assert "lỗi chứng minh" in capsys.readouterr().err


# ---------- Kiểm chứng minh với Lean thật ----------

def _kiem_bang_lean(van_ban, mong_doi):
    try:
        ket_luan, phien_ban, dau_ra = lean.chay_lean(van_ban)
    except OSError as loi:   # chưa cài, hoặc máy không cho chạy
        raise unittest.SkipTest(f"Không chạy được lean: {loi}") from None
    assert phien_ban == _phien_ban()
    assert ket_luan == mong_doi, dau_ra
    return dau_ra


def _nhan_nghiem_dung(rows):
    dau_ra = _kiem_bang_lean(lean.sinh_lean(rows, hoi_quy(rows)), DAT)
    for ten in ("toi_uu", "duy_nhat"):
        assert f"'{ten}' depends on axioms:" in dau_ra


def test_lean_bon_diem():
    _nhan_nghiem_dung(BON_DIEM)


def test_lean_bac_ba_theo_nam():
    _nhan_nghiem_dung(vi_du_bac_ba())


def test_lean_nhieu_bien_co_so_am():
    _nhan_nghiem_dung(NHIEU_BIEN)


def test_lean_khop_tuyet_doi():
    _nhan_nghiem_dung([[-2, -7], [0, -1], [3, 8], [5, 14]])


def test_lean_chi_co_he_so_chan():
    _nhan_nghiem_dung(CHI_HE_SO_CHAN)


def _tu_choi_nghiem_sai(w):
    dau_ra = _kiem_bang_lean(lean.sinh_lean(BON_DIEM, w), "không đạt")
    assert "error:" in dau_ra and "XtR duLieu w" in dau_ra


def test_lean_tu_choi_nghiem_1_1():
    _tu_choi_nghiem_sai([1, 1])


def test_lean_tu_choi_nghiem_lech_10_mu_am_30():
    w = hoi_quy(BON_DIEM)
    w[1] += F(1, 10**30)
    _tu_choi_nghiem_sai(w)


def test_lean_tu_choi_nghiem_float():
    _tu_choi_nghiem_sai(hoi_quy_float(BON_DIEM))


def test_lean_tu_choi_sorry_da_tat_canh_bao():
    ma = _mau().replace("theorem XtR_bang_0", "set_option warn.sorry false\ntheorem XtR_bang_0")
    ma = ma.replace("by decide +kernel", "by sorry", 1)
    dau_ra = _kiem_bang_lean(ma, "không đạt")
    assert "sorryAx" in dau_ra and "error:" not in dau_ra and "warning:" not in dau_ra


def test_lean_tu_choi_tien_de_tu_dat():
    # Chỉ duy_nhat phụ thuộc M_nghich_dao. Danh sách của toi_uu vẫn hợp lệ.
    menh_de = "M_nghich_dao : M.map (XtX duLieu) = [[1, 0], [0, 1]]"
    ma = _mau().replace(f"theorem {menh_de} := by decide +kernel", f"axiom {menh_de}")
    dau_ra = _kiem_bang_lean(ma, "không đạt")
    assert "M_nghich_dao" in dau_ra and "error:" not in dau_ra


def test_lean_tu_choi_native_decide():
    ma = _mau().replace("by decide +kernel", "by native_decide", 1)
    dau_ra = _kiem_bang_lean(ma, "không đạt")
    assert "_native.native_decide.ax_" in dau_ra and "error:" not in dau_ra


def _kiem_nist(ten):
    try:
        rows = doc(DU_LIEU / ten)
    except FileNotFoundError:
        raise unittest.SkipTest(f"Chưa có {ten}") from None
    _nhan_nghiem_dung(rows)


def test_lean_norris():
    _kiem_nist("norris.csv")


def test_lean_longley():
    _kiem_nist("longley.csv")


def test_lean_filip():
    _kiem_nist("filip.csv")
