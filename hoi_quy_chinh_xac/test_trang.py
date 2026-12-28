"""Test cho trang.py: phần tính, nội dung các trang và các lệnh của giao diện. Không cần mở cửa sổ."""
import hashlib
import random
import re
from fractions import Fraction as F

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


def test_khong_bao_gio_in_dau_bang_lien_voi_dau_xap_xi():
    for bo in tr.Phien().cac_bo:
        so = [F(1, 3)] * len(bo.sau.w)
        for trang in (tr.trang_chung_minh(bo, 100), tr.trang_thu(bo, so, 100), tr.trang_tung_buoc(bo, len(bo.cac_buoc) - 1, 100)):
            assert "= ≈" not in tr.chu(trang), bo.ten


def test_chung_minh_khi_float_khong_giai_duoc():
    chu = tr.chu(tr.trang_chung_minh(tr.Bo("x lớn", [[10**9 + x, y] for x, y in BON_DIEM]), 100))
    assert "không giải được" in chu and "khác 0, dừng ở đây" not in chu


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
                tr.trang_truoc_sau(bo, rong), tr.trang_chung_minh(bo, rong), tr.trang_giup(rong), tr.trang_may_kiem(0, rong), tr.trang_may_kiem(1, rong),
                tr.trang_thu(bo, [F(1)] * len(bo.sau.w), rong),
                *(tr.trang_tung_buoc(bo, k, rong) for k in range(len(bo.cac_buoc))),
            ]
            for trang in cac_trang:
                assert max(map(len, tr.chu(trang).splitlines())) <= rong, (bo.ten, rong)
                assert all(kieu in tr.KIEU for dong in trang for _, kieu in dong)
                assert not any(k in tr.chu(trang) for k in "⎡⎢⎣⎤⎥⎦‖✓✗"), "Consolas không có ký tự này"


# ---------- kết quả máy kiểm ----------

def test_chi_nhan_ket_qua_may_kiem_khi_ma_con_khop(tmp_path):
    tep, luu = tmp_path / "toi_uu.smt2", tmp_path / "ket_qua.txt"
    assert tr.may_kiem(tep, luu) == ("chưa kiểm", "mo")
    tep.write_bytes(b"(check-sat)\n")
    ma = hashlib.sha256(b"(check-sat)\n").hexdigest()
    luu.write_text(f"File: toi_uu.smt2\nSHA-256: {ma}\nZ3: 4.13.3 - 64 bit\nNgày chạy: 2026-12-28\nTrả lời: unsat\n", encoding="utf-8")
    assert tr.may_kiem(tep, luu) == ("unsat, bản 4.13.3 - 64 bit, chạy ngày 2026-12-28", "dung")
    tep.write_bytes(b"(check-sat)\r\n")
    assert tr.may_kiem(tep, luu)[1] == "dung", "Git trên Windows đổi LF thành CRLF, mã vẫn phải khớp"
    tep.write_bytes(b"(check-sat) \n")
    assert tr.may_kiem(tep, luu) == ("chưa kiểm, file đã đổi so với lần chạy đã lưu", "mo")
    luu.write_text("hỏng", encoding="utf-8")
    assert tr.may_kiem(tep, luu)[1] == "mo"


def ghi_chung_minh(thu_muc, ten, noi_dung, dong_ket_qua):
    thu_muc.mkdir(exist_ok=True)
    (thu_muc / ten).write_text(noi_dung, encoding="utf-8")
    ma = hashlib.sha256(noi_dung.encode("utf-8")).hexdigest()
    (thu_muc / "ket_qua.txt").write_text("\n".join([f"File: {ten}", f"SHA-256: {ma}", *dong_ket_qua, ""]), encoding="utf-8")


def test_cau_tra_loi_khac_mong_doi_thi_hien_mau_do(tmp_path):
    """Z3 trả sat nghĩa là có nghiệm tốt hơn, không được hiện màu xanh như unsat."""
    for thu_muc, ten, dung, sai in (("z3", "toi_uu.smt2", "unsat", "sat"), ("lean", "ToiUu.lean", "biên dịch xong, không có sorryAx", "không đạt")):
        for tra_loi, kieu in ((dung, "dung"), (sai, "sai"), ("unknown", "sai")):
            ghi_chung_minh(tmp_path / thu_muc, ten, "x\n", ["Bản: 1", "Ngày chạy: 2026-12-28", f"Trả lời: {tra_loi}"])
            chu, mau = tr.may_kiem(tmp_path / thu_muc / ten, tmp_path / thu_muc / "ket_qua.txt")
            assert chu.startswith(tra_loi) and mau == kieu, tra_loi


def test_trang_giup_ghi_dung_phim_cua_tung_may(monkeypatch):
    for mac, phim, khong in ((True, ("Cmd + và −", "Ctrl Cmd F"), "F11"), (False, ("Ctrl + và −", "F11"), "Cmd")):
        monkeypatch.setattr(tr, "MAC", mac)
        chu = tr.chu(tr.trang_giup(100))
        assert all(p in chu for p in phim) and khong not in chu


def test_trang_z3_va_lean_dan_nguyen_van_file_kem_ket_qua(tmp_path, monkeypatch):
    monkeypatch.setattr(tr, "THU_MUC", str(tmp_path))
    p = tr.Phien([bon_diem()])
    p.lenh("z3")
    assert p.trang == 6 and "chưa có nội dung" in tr.chu(p.ve(100)) and "chưa kiểm" in tr.chu(p.ve(100))
    ghi_chung_minh(tmp_path / "z3", "toi_uu.smt2", "(set-logic QF_NRA)\n(check-sat)\n", ["Z3: 4.13.3 - 64 bit", "Ngày chạy: 2026-12-28", "Trả lời: unsat"])
    ghi_chung_minh(tmp_path / "lean", "ToiUu.lean", "theorem toi_uu : 1 = 1 := rfl\n", ["Lean: 4.20.0", "Ngày chạy: 2027-01-02", "Trả lời: biên dịch xong, không có sorryAx"])
    z3 = tr.chu(p.ve(100))
    assert "(set-logic QF_NRA)\n" in z3 and "(check-sat)" in z3 and "unsat, bản 4.13.3 - 64 bit, chạy ngày 2026-12-28" in z3
    p.lenh("Lean")
    assert p.trang == 7 and "theorem toi_uu" in tr.chu(p.ve(100)) and "không có sorryAx" in tr.chu(p.ve(100))
    p.lenh("")
    chung_minh = tr.chu(p.ve(100))
    assert p.trang == 3 and "unsat" in chung_minh and "chưa kiểm" not in chung_minh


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


def test_mo_csv(tmp_path):
    p = tr.Phien([bon_diem()])
    tep = tmp_path / "của tôi.csv"
    tep.write_text("x,y\n0,1\n1,3\n2,5.5\n", encoding="utf-8")
    p.lenh(f'mo "{tep}"')
    assert p.bo.ten == "của tôi" and p.trang == 1 and len(p.cac_bo) == 2
    p.lenh("mo")
    assert p.can_mo_tep is True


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
