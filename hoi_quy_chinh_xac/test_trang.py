"""Test cho trang.py: phần tính, nội dung các trang và các lệnh của giao diện. Không cần mở cửa sổ."""
import hashlib
import random
import re
import subprocess
import threading
import time
import unittest
from fractions import Fraction as F
from pathlib import Path

from hoi_quy_chinh_xac import trang as tr
from hoi_quy_chinh_xac.chung_chi import kiem_chung
from hoi_quy_chinh_xac.hoi_quy import hoi_quy
from hoi_quy_chinh_xac.main import tong_binh_phuong_sai_so

BON_DIEM = [[F(0), F(1)], [F(1), F(2)], [F(2), F(2)], [F(3), F(4)]]


def bon_diem():
    return tr.Bo("Ví dụ 4 điểm", BON_DIEM)


def manh(trang, kieu):
    """Mọi mảnh chữ mang một kiểu, theo thứ tự trên trang."""
    return [chu for dong in trang for chu, k in filter(lambda m: m[1] == kieu, dong)]


# ---------- tính ----------

def test_tach_chu_so_dung_va_sai():
    q = F(9, 10)
    assert tr.tach_chu_so(0.9000000000000004, q) == ("0.900000000000000", "4")
    assert tr.tach_chu_so(0.8999999999999998, q) == ("0.899999999999999", "8")
    assert tr.tach_chu_so(-101.27421602809554, F(-146748961422980, 10**11)) == ("-", "101.27421602809554")
    assert tr.tach_chu_so(0.5, F(1, 2)) == ("0.5", "")
    assert tr.tach_chu_so(3.0e-06, F(3, 10**6)) == ("3e-06", "")
    assert tr.tach_chu_so(3.4e-06, F(3, 10**6)) == ("3", ".4e-06")


def test_xt_r_bang_khong_khi_va_chi_khi_kiem_chung_dung():
    bo = bon_diem()
    assert bo.sau.du == [0, 0] and bo.sau.dung is True
    assert any(bo.truoc.du) and bo.truoc.dung is False
    assert tr.phan_du(BON_DIEM, bo.sau.w) == [F(-1, 10), F(-1, 5), F(7, 10), F(-2, 5)]


def test_cac_buoc_khu_bat_dau_tu_he_chuan_va_ket_thuc_o_nghiem():
    buoc = bon_diem().cac_buoc
    assert buoc[0].M == [[4, 6, 9], [6, 14, 18]]
    assert buoc[1].M == [[6, 14, 18], [4, 6, 9]] and "đổi hàng 1 với hàng 2" in buoc[1].loi
    assert buoc[2].M == [[1, F(7, 3), 3], [4, 6, 9]]
    assert buoc[3].M == [[1, F(7, 3), 3], [0, F(-10, 3), -3]]
    assert buoc[-1].M == [[1, 0, F(9, 10)], [0, 1, F(9, 10)]]


def test_moi_buoc_giu_nguyen_nghiem():
    g = random.Random(7)
    for _ in range(40):
        k = g.randint(1, 3)
        rows = [[F(g.randint(-9, 9), g.randint(1, 5)) for _ in range(k + 1)] for _ in range(k + 6)]
        bo = tr.Bo("ngẫu nhiên", rows)
        w = hoi_quy(rows)
        for buoc in bo.cac_buoc:
            assert all(sum(a * b for a, b in zip(hang, w)) == hang[-1] for hang in buoc.M)
        assert [hang[-1] for hang in bo.cac_buoc[-1].M] == w


# ---------- các trang ----------

def test_trang_truoc_sau_bon_diem():
    trang = tr.trang_truoc_sau(bon_diem(), 100)
    chu = tr.chu(trang)
    assert "0.9000000000000004" in chu and "9/10" in chu and "7/10" in chu
    assert "4" in manh(trang, "sai") and "8" in manh(trang, "sai")
    assert "SAI" in "".join(manh(trang, "sai")) and "ĐÚNG" in "".join(manh(trang, "dung"))
    assert "đúng 15 chữ số" in chu


def test_trang_truoc_sau_khi_float_khong_giai_duoc():
    rows = [[10**9 + x, y] for x, y in BON_DIEM]
    bo = tr.Bo("x lớn", rows)
    chu = tr.chu(tr.trang_truoc_sau(bo, 100))
    assert bo.truoc is None and "không giải được" in chu and "9/10" in chu


def test_trang_dau_noi_ro_du_lieu_va_mo_hinh():
    chu = tr.chu(tr.trang_truoc_sau(bon_diem(), 100))
    assert "y = w0 + w1·x1" in chu and "(0, 1), (1, 2), (2, 2), (3, 4)" in chu
    nhieu = [[F(i), F(i * i), F(i % 3), F(i % 2), F(i)] for i in range(9)]
    dai = tr.Bo("dài", [[F(10**9 + i**k, 10**9 + 7 * k + i) for k in (1, 2, 3)] + [F(i)] for i in range(9)])
    assert "khớp nhất với 9 điểm dữ liệu" in tr.chu(tr.trang_truoc_sau(dai, 80))
    assert "y = w0 + w1·x1 + … + w4·x4" in tr.chu(tr.trang_truoc_sau(tr.Bo("nhiều", nhieu), 100))


def test_phan_tram_tu_100_tro_len_viet_so_thuong():
    assert tr.phan_tram(F(10073, 10000)) == "101 %" and tr.phan_tram(F(9309881, 10**7)) == "93.1 %"
    assert tr.phan_tram(F(63, 10**10)) == "6.3e-7 %" and tr.phan_tram(F(1234)) == "123400 %"
    assert tr.phan_tram(F(10**30 + 1)) == "1.00e+32 %", "sai quá xa thì viết gọn, không thì tràn khỏi cột"


def test_khong_bao_gio_in_dau_bang_lien_voi_dau_xap_xi():
    for bo in tr.Phien().cac_bo:
        so = [F(1, 3)] * len(bo.sau.w)
        for trang in (tr.trang_chung_minh(bo, 100), tr.trang_thu(bo, so, 100), tr.trang_tung_buoc(bo, len(bo.cac_buoc) - 1, 100)):
            assert "= ≈" not in tr.chu(trang), bo.ten


def test_chung_minh_khi_float_khong_giai_duoc():
    chu = tr.chu(tr.trang_chung_minh(tr.Bo("x lớn", [[10**9 + x, y] for x, y in BON_DIEM]), 100))
    assert "không giải được" in chu and "khác 0, dừng ở đây" not in chu


def test_float_dung_tuyet_doi_thi_khong_bao_la_sai():
    bo = tr.Bo("thẳng", [[F(0), F(1)], [F(1), F(2)]])
    assert bo.truoc.w == [1.0, 1.0] and bo.truoc.du == [0, 0] and bo.truoc.dung is True
    dau, chung_minh = tr.trang_truoc_sau(bo, 100), tr.trang_chung_minh(bo, 100)
    assert "".join(manh(dau, "sai")) == "" and manh(chung_minh, "sai") == []
    assert "khác 0" not in tr.chu(dau) + tr.chu(chung_minh) and "chữ số sai" not in tr.chu(dau)
    assert tr.chu(dau).count("bằng 0 ở mọi dòng") == 2 and tr.chu(chung_minh).count("(0, 0)    bằng 0") == 2
    # Đúng cả 17 chữ số mà vẫn chưa đúng tuyệt đối thì vẫn phải nói là khác 0.
    gan = tr.Bo("gần", [[F(0), F(1, 10)], [F(1), F(1, 10)]])
    assert gan.truoc.dung is False and "khác 0, dừng ở đây" in tr.chu(tr.trang_chung_minh(gan, 100))


def test_dong_nghiem_o_buoc_cuoi_khong_cat_giua_so():
    q = F(1, 1234567890123456789012)
    dai = tr.Bo("dài", [[F(0), F(0), q], [F(1), F(0), 2 * q], [F(0), F(1), 2 * q]])
    for bo in (dai, *tr.vi_du_co_san()):
        dung = [f"w{i} {tr.bang(x)}" for i, x in enumerate(bo.sau.w)]
        for rong in range(80, 131):
            dong = tr.chu(tr.trang_tung_buoc(bo, len(bo.cac_buoc) - 1, rong)).splitlines()[-1]
            muc = dong.strip().split("   ")
            hien = list(filter(lambda chu: chu != "…", muc))
            assert hien == dung[:len(hien)] and len(hien) > 0 and len(dong) <= rong, (bo.ten, rong, dong)
            assert muc == hien + ["…"] * (len(hien) < len(dung)), (bo.ten, rong, dong)


def test_ma_tran_vua_ca_khi_cua_so_hep_nhat():
    g = random.Random(5)
    so = lambda: F(g.randint(-10**g.randint(1, 60), 10**g.randint(1, 60)), g.randint(1, 10**g.randint(1, 60)))
    for n in range(1, 12):
        M = [[so() for _ in range(n + 1)] for _ in range(n)]
        for rong in (80, 81, 82, 90, 100):
            for chot in ((), (0, 0), (n // 2, n // 2), (n - 1, n - 1)):
                assert max(map(len, tr.chu(tr.ve_ma_tran(M, chot, rong)).splitlines())) <= rong, (n, rong, chot)
    assert tr.vua(F(-7, 10**6), 8) == "≈-7e-6" and tr.vua(F(2, 3) * 10**99, 8) == "≈6.7e+98"


def test_trang_tung_buoc_danh_dau_o_chot():
    bo = bon_diem()
    dau = tr.trang_tung_buoc(bo, 0, 100)
    assert "4" in tr.chu(dau) and "18" in tr.chu(dau) and manh(dau, "chot") == []
    hai = tr.trang_tung_buoc(bo, 2, 100)
    assert [o.strip() for o in manh(hai, "chot")] == ["1"] and "7/3" in tr.chu(hai)
    cuoi = tr.chu(tr.trang_tung_buoc(bo, len(bo.cac_buoc) - 1, 100))
    assert "w0 = 9/10" in cuoi and "w1 = 9/10" in cuoi


def test_trang_chung_minh(tmp_path, monkeypatch):
    monkeypatch.setattr(tr, "THU_MUC", str(tmp_path))
    trang = tr.trang_chung_minh(bon_diem(), 100)
    chu = tr.chu(trang)
    assert "(-1/10, -1/5, 7/10, -2/5)" in chu and "Xᵀr = (0, 0)" in chu
    assert "SSE(v)" in chu and "≥" in chu and "7/10" in chu
    bac_3 = tr.chu(tr.trang_chung_minh(tr.vi_du_co_san()[1], 100))
    assert "SSE(w) = 36894913039/1560780000" in bac_3, "phải là SSE của nghiệm Fraction, không phải của float"
    assert "chưa kiểm" in chu


def test_ket_luan_cua_buoc_2_dat_ngay_sau_bieu_thuc():
    for rong in (80, 100, 160):
        chu = tr.chu(tr.trang_chung_minh(bon_diem(), rong))
        assert re.search(r"\) {4}khác 0, dừng ở đây", chu) and re.search(r"\(0, 0\) +bằng 0, đi tiếp", chu), rong
        cot = [d.index(k) for d in chu.splitlines() for k in filter(lambda k: k in d, ("bằng 0, đi", "khác 0, dừng"))]
        assert len(cot) == 2 and cot[0] == cot[1], "hai kết luận phải thẳng cột"


def test_trang_thu_nghiem_cua_nguoi_xem():
    bo = bon_diem()
    chu = tr.chu(tr.trang_thu(bo, [F(1), F(1)], 100))
    assert "3/10" in chu and "7/10" in chu and "(1/10, 1/10)" in chu
    assert tong_binh_phuong_sai_so(BON_DIEM, [F(1), F(1)]) == F(3, 10) + F(7, 10)
    assert "chính là" in tr.chu(tr.trang_thu(bo, bo.sau.w, 100))


def test_moi_trang_vua_cua_so_va_chi_dung_kieu_da_khai_bao():
    phien = tr.Phien()
    for vi_tri in range(len(phien.cac_bo)):
        bo = phien.cac_bo[vi_tri]
        for rong in (80, 100, 140):
            cac_trang = [
                tr.trang_truoc_sau(bo, rong), tr.trang_chung_minh(bo, rong), tr.trang_giup(rong),
                *(tr.trang_may_kiem(bo, so, rong)[:9] for so in (0, 1)),   # nguyên văn ở dưới thì cửa sổ tự xuống dòng
                tr.trang_thu(bo, [F(1)] * len(bo.sau.w), rong),
                *(tr.trang_tung_buoc(bo, k, rong) for k in range(len(bo.cac_buoc))),
            ]
            for trang in cac_trang:
                assert max(map(len, tr.chu(trang).splitlines())) <= rong, (bo.ten, rong)
                assert all(kieu in tr.KIEU for dong in trang for _, kieu in dong)
                assert not any(k in tr.chu(trang) for k in "⎡⎢⎣⎤⎥⎦‖✓✗"), "Consolas không có ký tự này"


# ---------- máy kiểm ----------

def luu(tmp_path, monkeypatch, so, tra_loi, van_ban):
    """Ghi một kết quả đã lưu vào thư mục tạm, đúng dạng mà sinh_smt2 và sinh_lean ghi ra."""
    monkeypatch.setattr(tr, "THU_MUC", str(tmp_path))
    thu_muc = tmp_path / tr.MAY_KIEM[so].lenh
    thu_muc.mkdir(exist_ok=True)
    ma = hashlib.sha256(van_ban.encode("utf-8")).hexdigest()
    dong = ["File: a", f"SHA-256: {ma}", "Bản: 1.2.3", "Ngày chạy: 2026-12-28", f"Trả lời: {tra_loi}", ""]
    (thu_muc / "ket_qua.txt").write_text("\n".join(dong), encoding="utf-8")


def cho_xong(phien):
    """Chờ luồng chạy nền, tối đa 20 giây."""
    for _ in range(2000):
        phien.dang_chay() and time.sleep(0.01)
    assert not phien.dang_chay()


def may_gia(monkeypatch, z3=None, lean=None):
    """Thay Z3 và Lean bằng hàm giả. Để None thì coi như máy chưa cài."""
    def khong_co(*_, **__):
        raise FileNotFoundError("không có chương trình này")

    monkeypatch.setattr(tr, "chay_z3", z3 or khong_co)
    monkeypatch.setattr(tr, "chay_lean", lean or khong_co)


def test_chi_nhan_ket_qua_da_luu_khi_ma_con_khop(tmp_path, monkeypatch):
    bo = bon_diem()
    monkeypatch.setattr(tr, "THU_MUC", str(tmp_path))
    assert tr.trang_thai(bo, 0) == ("chưa kiểm, gõ z3 để chạy", "mo")
    luu(tmp_path, monkeypatch, 0, "unsat", bo.smt2)
    assert tr.trang_thai(bo, 0) == ("unsat, bản 1.2.3, chạy ngày 2026-12-28", "dung")
    luu(tmp_path, monkeypatch, 0, "unsat", bo.smt2 + " ")
    assert tr.trang_thai(bo, 0) == ("chưa kiểm, gõ z3 để chạy", "mo"), "file đã đổi thì kết quả cũ hết giá trị"
    (tmp_path / "z3" / "ket_qua.txt").write_text("hỏng", encoding="utf-8")
    assert tr.trang_thai(bo, 0)[1] == "mo"


def test_ket_qua_da_luu_chi_dung_cho_dung_bo_do(tmp_path, monkeypatch):
    bo = bon_diem()
    luu(tmp_path, monkeypatch, 1, "biên dịch xong, không có sorryAx", bo.lean)
    assert tr.trang_thai(bo, 1)[1] == "dung"
    assert tr.trang_thai(tr.vi_du_co_san()[1], 1) == ("chưa kiểm, gõ lean để chạy", "mo")


def test_ket_qua_trong_repo_dung_duoc_cho_vi_du_4_diem():
    for so, dau in enumerate(("unsat, bản 4.13.3", "biên dịch xong, không có sorryAx, bản 4.37.1")):
        chu, kieu = tr.trang_thai(tr.vi_du_co_san()[0], so)
        assert chu.startswith(dau) and kieu == "dung"


def test_cau_tra_loi_khac_mong_doi_thi_hien_mau_do(tmp_path, monkeypatch):
    """Z3 trả sat nghĩa là có nghiệm tốt hơn, không được hiện màu xanh như unsat."""
    bo = bon_diem()
    for so, dung, sai in ((0, "unsat", "sat"), (1, "biên dịch xong, không có sorryAx", "không đạt")):
        for tra_loi, kieu in ((dung, "dung"), (sai, "sai"), ("unknown", "sai")):
            luu(tmp_path, monkeypatch, so, tra_loi, [bo.smt2, bo.lean][so])
            chu, mau = tr.trang_thai(bo, so)
            assert chu.startswith(tra_loi) and mau == kieu, tra_loi


def test_lenh_z3_chay_cho_dung_bo_dang_xem(monkeypatch):
    nhan = []

    def z3(noi_dung, giay):
        nhan.append((noi_dung, giay))
        return "unsat", "Z3 version 9.9.9 - 64 bit"

    may_gia(monkeypatch, z3=z3)
    p = tr.Phien(tr.vi_du_co_san())
    p.doi_bo(1)
    p.lenh("z3")
    cho_xong(p)
    assert p.trang == 6 and nhan == [(p.bo.smt2, tr.MAY_KIEM[0].giay)]
    chu = tr.chu(p.ve(100))
    assert "unsat, bản 9.9.9 - 64 bit, vừa chạy hết 0.0 giây" in chu and "(check-sat)" in chu
    assert "SHA-256 " + hashlib.sha256(p.bo.smt2.encode("utf-8")).hexdigest() in chu
    p.lenh("")
    assert p.trang == 3 and "vừa chạy" in tr.chu(p.ve(100))
    p.doi_bo(1)
    assert "vừa chạy" not in tr.chu(p.ve(100)), "kết quả của bộ này không được hiện ở bộ khác"


def test_lenh_lean_chay_cho_dung_bo_dang_xem(monkeypatch):
    nhan = []

    def lean(noi_dung, giay):
        nhan.append(noi_dung)
        return "biên dịch xong, không có sorryAx", "9.9.9", "nguyên văn"

    may_gia(monkeypatch, lean=lean)
    p = tr.Phien(tr.vi_du_co_san())
    p.lenh("Lean")
    cho_xong(p)
    chu = tr.chu(p.ve(100))
    assert p.trang == 7 and nhan == [p.bo.lean] and "theorem toi_uu" in chu
    assert "biên dịch xong, không có sorryAx, bản 9.9.9, vừa chạy hết 0.0 giây" in chu


def test_trang_chung_minh_ghi_rieng_tung_may(monkeypatch):
    may_gia(monkeypatch, z3=lambda *_: ("unsat", "Z3 version 1.1"), lean=lambda *_: ("không đạt", "2.2", ""))
    p = tr.Phien(tr.vi_du_co_san()[1:2])
    for lenh in ("z3", "lean", "3"):
        p.lenh(lenh)
        cho_xong(p)
    dong = [d.split() for d in tr.chu(p.ve(100)).splitlines()]
    assert ["z3", "unsat,", "bản", "1.1,"] in [d[:4] for d in dong]
    assert ["lean", "không", "đạt,", "bản", "2.2,"] in [d[:5] for d in dong]
    assert p.cau_tu_doi() == [tr.trang_thai(p.bo, 0), tr.trang_thai(p.bo, 1)], "trang này phải theo dõi cả hai máy"


def test_dang_chay_thi_hien_so_giay_va_khong_chay_chong(monkeypatch):
    mo_khoa, lan = threading.Event(), []

    def z3(noi_dung, giay):
        lan.append(1)
        mo_khoa.wait(10)
        return "unsat", "Z3 version 1"

    may_gia(monkeypatch, z3=z3)
    p = tr.Phien([bon_diem()])
    p.lenh("z3")
    p.lenh("z3")
    assert p.dang_chay() and "đang chạy, 0 giây" in tr.chu(p.ve(100))
    mo_khoa.set()
    cho_xong(p)
    assert len(lan) == 1 and "unsat" in tr.chu(p.ve(100))
    p.lenh("z3")
    cho_xong(p)
    assert len(lan) == 2, "xong rồi mà gõ lại thì phải chạy lại"


def test_khong_chay_duoc_thi_noi_ro_vi_sao(monkeypatch):
    def loi_nay(loi):
        def chay(noi_dung, giay):
            raise loi
        return chay

    p = tr.Phien(tr.vi_du_co_san()[1:2])
    for loi, cau in (
        (FileNotFoundError("z3"), "chưa kiểm, máy này chưa cài Z3"),
        (PermissionError("z3"), "chưa kiểm, máy này không cho chạy Z3"),
        (subprocess.TimeoutExpired("z3", 30), "chưa kiểm, Z3 chạy quá 30 giây"),
        (subprocess.CalledProcessError(1, "z3"), "chưa kiểm, Z3 báo lỗi"),
        (UnicodeDecodeError("utf-8", b"x", 0, 1, "hỏng"), "chưa kiểm, Z3 báo lỗi"),
    ):
        may_gia(monkeypatch, z3=loi_nay(loi))
        p.lenh("z3")
        cho_xong(p)
        assert cau in tr.chu(p.ve(100))
        assert "đã lưu" not in tr.chu(p.ve(100)), "bộ này không có kết quả nào được lưu"
        assert "chưa kiểm" in tr.chu(tr.trang_chung_minh(p.bo, 100))


def test_may_thieu_cong_cu_thi_dung_ket_qua_da_luu(monkeypatch):
    may_gia(monkeypatch)
    p = tr.Phien(tr.vi_du_co_san())
    p.lenh("z3")
    cho_xong(p)
    chu = tr.chu(p.ve(100))
    assert "unsat, bản 4.13.3" in chu and "chạy ngày" in chu and "máy này chưa cài Z3" in chu
    ma = (Path(tr.THU_MUC) / "z3" / "ket_qua.txt").read_text(encoding="utf-8").splitlines()[1]
    assert ma.replace(":", "") in chu, "mã trên trang phải trùng mã trong ket_qua.txt"


def test_so_qua_dai_khong_lam_hong_trang(monkeypatch):
    """Python không in số nguyên dài hơn vài nghìn chữ số, nên có bộ không viết ra file được."""
    may_gia(monkeypatch)
    bo = tr.Bo("số dài", [[F(0), F(1, 10**5000)], [F(1), F(2)], [F(2), F(3)]])
    p = tr.Phien([bo])
    for lenh in ("3", "z3", "lean"):
        p.lenh(lenh)
        cho_xong(p)
        assert "chưa kiểm" in tr.chu(p.ve(100)) and "SHA-256" not in tr.chu(p.ve(100))
    assert "chưa kiểm, bộ này có số quá dài" in tr.chu(p.ve(100)), "chưa đưa gì cho Lean thì không được đổ lỗi cho Lean"


def _that(lenh, thieu):
    """Chạy thật cả ba ví dụ có sẵn qua lệnh của giao diện."""
    p = tr.Phien(tr.vi_du_co_san())
    for _ in p.cac_bo:
        p.lenh(lenh)
        cho_xong(p)
        chu = tr.chu(p.ve(100))
        re.search(thieu, chu) and bo_qua(thieu)
        assert "vừa chạy hết" in chu and tr.trang_thai(p.bo, p.trang - 6)[1] == "dung", chu[:400]
        p.doi_bo(1)


def bo_qua(ly_do):
    raise unittest.SkipTest(ly_do)


def test_lenh_z3_that():
    _that("z3", "máy này (chưa cài|không cho chạy) Z3")


def test_lenh_lean_that():
    _that("lean", "máy này (chưa cài|không cho chạy) Lean")


def test_trang_giup_ghi_dung_phim_cua_tung_may(monkeypatch):
    for mac, phim, khong in ((True, ("Cmd + và −", "Ctrl Cmd F"), "F11"), (False, ("Ctrl + và −", "F11"), "Cmd")):
        monkeypatch.setattr(tr, "MAC", mac)
        chu = tr.chu(tr.trang_giup(100))
        assert all(p in chu for p in phim) and khong not in chu


# ---------- lệnh ----------

def test_enter_di_het_ba_trang_va_lui_ve_dau():
    p = tr.Phien([bon_diem()])
    so_buoc = len(p.bo.cac_buoc)
    di = []
    for _ in range(so_buoc + 3):
        di.append((p.trang, p.buoc))
        p.tiep()
    assert di[0] == (1, 0) and di[1] == (2, 0) and di[so_buoc] == (2, so_buoc - 1)
    assert p.trang == 3 and p.thong_bao
    for _ in range(so_buoc + 3):
        p.lui()
    assert (p.trang, p.buoc) == (1, 0)


def test_lenh_co_dau_hay_khong_dau_deu_duoc():
    p = tr.Phien([bon_diem()])
    p.lenh("3")
    assert p.trang == 3
    p.lenh("  Thử 1 1 ")
    assert p.trang == 4 and p.v == [1, 1]
    p.lenh("thu 0,5 1/3")
    assert p.v == [F(1, 2), F(1, 3)]
    p.lenh("giúp")
    assert p.trang == 5
    p.lenh("lui")
    assert p.trang == 4
    p.lenh("")
    assert p.trang == 3
    p.lenh("thoát")
    assert p.xong is True


def test_lenh_sai_thi_bao_va_giu_nguyen_trang():
    p = tr.Phien([bon_diem()])
    for dong, can in (("abc", "abc"), ("thu 1", "2 số"), ("thu 1 x", "x"), ("thu 1/0 1", "1/0"), ("bo 9", "9")):
        p.lenh(dong)
        assert p.trang == 1 and can in tr.chu([p.thong_bao]), dong
    p.lenh("2")
    assert p.thong_bao == []


def test_doi_bo_quay_vong_va_ve_buoc_dau():
    p = tr.Phien([bon_diem(), tr.Bo("Hai", BON_DIEM[:3])])
    p.doi_trang(2)
    p.tiep()
    p.doi_bo()
    assert p.bo.ten == "Hai" and (p.trang, p.buoc) == (2, 0)
    p.doi_bo()
    assert p.bo.ten == "Ví dụ 4 điểm"
    p.lenh("bo 2")
    assert p.bo.ten == "Hai"
    p.lenh("bộ ví")
    assert p.bo.ten == "Ví dụ 4 điểm"


def test_doi_bo_khi_dang_thu_thi_ve_trang_chung_minh():
    p = tr.Phien([bon_diem(), tr.Bo("Hai biến", [[F(1), F(2), F(3)], [F(0), F(1), F(1)], [F(4), F(0), F(2)], [F(5), F(5), F(1)]])])
    p.lenh("thu 1 1")
    p.doi_bo()
    assert p.trang == 3 and tr.chu(p.ve(100))


def test_doi_bo_o_trang_lenh_thi_khong_quay_ve_nghiem_thu_cua_bo_cu():
    p = tr.Phien(tr.vi_du_co_san())
    [p.lenh(dong) for dong in ("thu 1 1", "giup", "bo 2", "")]   # bộ 2 có 4 hệ số, v đang thử chỉ có 2 số
    assert p.trang == 3 and p.bo.ten == "Bậc 3 theo năm" and p.ve(80)


def test_mo_csv(tmp_path):
    p = tr.Phien([bon_diem()])
    tep = tmp_path / "của tôi.csv"
    tep.write_text("x,y\n0,1\n1,3\n2,5.5\n", encoding="utf-8")
    p.lenh(f'mo "{tep}"')
    assert p.bo.ten == "của tôi" and p.trang == 1 and len(p.cac_bo) == 2
    p.lenh("mo")
    assert p.can_mo_tep is True


def test_nguyen_van_cho_may_kiem_khong_mat_chu_nao():
    for bo in tr.vi_du_co_san():
        for so, may in enumerate(tr.MAY_KIEM):
            trang = tr.chu(tr.trang_may_kiem(bo, so, 80)).splitlines()
            vach = [d.strip("─ ") == "" and "─" in d for d in trang].index(True)
            assert trang[vach + 1:] == [(" " + d).rstrip() for d in may.viet(bo).splitlines()], (bo.ten, may.ten)


def test_thu_so_mu_qua_lon_thi_bao_ngay():
    p = tr.Phien([bon_diem()])
    for so in ("1e99999", "1e-100000", "1e999999999"):
        p.lenh(f"thu {so} 1")
        assert p.trang == 1 and "số mũ" in tr.chu([p.thong_bao]), so
    p.lenh("thu 1e999 1")
    assert p.trang == 4 and p.ve(80)


def test_mo_cua_so_bao_moi_csv_hong_trong_du_lieu(tmp_path, monkeypatch):
    tot, hong_1, hong_2 = (tmp_path / ten for ten in ("tot.csv", "hong_1.csv", "hong_2.csv"))
    tot.write_text("x,y\n0,1\n1,3\n", encoding="utf-8")
    hong_1.write_text("x,y\n0,a\n", encoding="utf-8")
    hong_2.write_text("0,1\n1,3\n", encoding="utf-8")
    monkeypatch.setattr(tr, "cac_tep_csv", lambda _: [hong_1, hong_2, tot])
    p = tr.Phien()
    chu = tr.chu([p.thong_bao])
    assert "hong_1.csv" in chu and "hong_2.csv" in chu and p.cac_bo[-1].ten == "tot" and p.vi_tri == 0


def test_mo_csv_hong_thi_bao_loi_va_giu_bo_cu(tmp_path):
    p = tr.Phien([bon_diem()])
    (tmp_path / "chu.csv").write_text("x,y\n0,a\n", encoding="utf-8")
    (tmp_path / "rong.csv").write_text("x,y\n", encoding="utf-8")
    (tmp_path / "thieu_hang.csv").write_text("a,b,y\n1,2,1\n2,4,3\n3,6,2\n", encoding="utf-8")
    (tmp_path / "nhi_phan.csv").write_bytes(b"\xff\xfe\x00\x01")
    for ten in ("chu.csv", "rong.csv", "thieu_hang.csv", "nhi_phan.csv", "khong_co.csv"):
        p.mo(tmp_path / ten)
        assert p.bo.ten == "Ví dụ 4 điểm" and ten in tr.chu([p.thong_bao]), ten
        assert manh([p.thong_bao], "sai"), ten


def test_loi_mo_file_bang_tieng_viet(tmp_path):
    p = tr.Phien([bon_diem()])
    (tmp_path / "chu.csv").write_text("x,y\n0,abc\n", encoding="utf-8")
    (tmp_path / "nhi_phan.csv").write_bytes(b"\xff\xfe\x00\x01")
    (tmp_path / "lech.csv").write_text("x,y\n0,1\n1\n", encoding="utf-8")
    for ten, can in (("khong_co.csv", "không tìm thấy file"), ("chu.csv", "không đọc được số 'abc'"),
                     ("nhi_phan.csv", "không phải file chữ UTF-8"), ("lech.csv", "dòng 3 có 1 cột, cần 2 cột")):
        p.mo(tmp_path / ten)
        assert can in tr.chu([p.thong_bao]), ten
    p.lenh("thu 1 abc")
    assert "Không đọc được số 'abc'" in tr.chu([p.thong_bao])


def test_dau_trang_va_goi_y():
    p = tr.Phien([bon_diem()])
    dau = tr.chu([p.dau_trang(100)])
    assert "Ví dụ 4 điểm" in dau and "4 điểm, 2 hệ số" in dau and len(dau.rstrip("\n")) <= 100
    p.doi_trang(2)
    assert "bước 1/" in tr.chu([p.dau_trang(100)])
    assert "Enter" in tr.chu([p.goi_y()])


def test_bo_co_san_co_du_ba_vi_du_va_nghiem_dung():
    p = tr.Phien()
    assert [bo.ten for bo in p.cac_bo[:3]] == ["Ví dụ 4 điểm", "Bậc 3 theo năm", "x lớn thêm 10⁹"]
    assert all(kiem_chung(bo.rows, bo.sau.w) for bo in p.cac_bo)
