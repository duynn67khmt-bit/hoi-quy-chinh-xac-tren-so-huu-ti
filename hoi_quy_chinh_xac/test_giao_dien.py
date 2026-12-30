"""Test cửa sổ bằng một tkinter giả, nên chạy được cả trên máy không có tkinter hay màn hình.

Bản giả khó tính như Tk thật: tuỳ chọn, kiểu chữ hoặc tên phím không có thật đều bị từ chối.
Riêng test cuối mở cửa sổ thật khi máy có màn hình. CI chạy nó trên màn hình ảo.
"""
import ctypes
import sys
import threading
import time
import types
import unittest
from collections import namedtuple

from hoi_quy_chinh_xac import giao_dien, trang
from hoi_quy_chinh_xac.trang import KIEU, Phien, vi_du_co_san


# ---------- tkinter giả ----------

SuKien = namedtuple("SuKien", "char delta time", defaults=("", 0, 0))


class LoiTcl(Exception):
    """Đóng vai tkinter.TclError."""


def tu_choi(loi):
    raise LoiTcl(loi)


def kiem_ten(cac_ten, duoc_phep):
    for ten in cac_ten:
        ten in duoc_phep.split() or tu_choi(f'unknown option "-{ten}"')


class Vat:
    """Phần chung của các widget giả. TUY_CHON lấy theo tài liệu Tk 8.6."""

    TUY_CHON = "bg"

    def __init__(self, cha=None, **tuy_chon):
        self.cha, self.da_dat, self.da_gan = cha, [], []
        self.configure(**tuy_chon)

    def configure(self, **tuy_chon):
        kiem_ten(tuy_chon, self.TUY_CHON)
        self.da_dat += tuy_chon.items()

    def xem(self, ten):
        return next(filter(lambda o: o[0] == ten, reversed(self.da_dat)), (ten, None))[1]

    def bind(self, su_kien, viec):
        su_kien == "<ISO_Left_Tab>" and tu_choi("bad event type or keysym")   # Windows không có phím này
        "TouchpadScroll" in su_kien and self.goc().ban_tk < 9 and tu_choi("bad event type or keysym")   # chỉ Tk 9 có
        self.da_gan.append((su_kien, viec))

    def viec(self, su_kien):
        return next(filter(lambda g: g[0] == su_kien, self.da_gan), (su_kien, None))[1]

    def goc(self):
        return self.cha and self.cha.goc() or self

    def pack(self, **cach):
        kiem_ten(cach, "side fill expand anchor padx pady")

    def focus_set(self):
        self.goc().focus = self

    focus_force = focus_set


class Nhan(Vat):
    TUY_CHON = "bg fg bd font text padx pady"


class VungChu(Vat):
    """Text giả: nhớ các mảnh (chữ, kiểu) và dòng trên cùng, mỗi lúc chỉ hiện CAO dòng."""

    TUY_CHON = (
        "bg fg bd font width height padx pady wrap state cursor takefocus highlightthickness yscrollcommand"
        " selectbackground selectforeground inactiveselectbackground"
        " blockcursor insertbackground insertunfocussed insertontime insertofftime"
    )
    CAO = 10

    def __init__(self, cha, **tuy_chon):
        self.manh, self.kieu, self.tren, self.chon = [], [("", None)], 0, ""
        super().__init__(cha, **tuy_chon)

    def tag_configure(self, kieu, **tuy_chon):
        kiem_ten(tuy_chon, "foreground background font lmargin2")
        self.kieu.append((kieu, tuy_chon.get("font")))

    def tag_add(self, kieu, *_):
        pass

    def phong_cua(self, kieu):
        """Phông đặt sau cùng cho một kiểu chữ."""
        return next(filter(lambda k: k[0] == kieu and k[1], reversed(self.kieu)))[1]

    def insert(self, _, *manh):
        self.xem("state") == "disabled" and tu_choi("vùng chỉ đọc")
        self.manh += zip(manh[::2], manh[1::2], strict=True)
        co = [kieu for kieu, _ in self.kieu]
        all(kieu in co for _, kieu in self.manh) or tu_choi("có kiểu chữ chưa đặt màu")

    def delete(self, *_):
        self.manh, self.tren = [], 0

    def chu(self):
        return "".join(chu for chu, _ in self.manh)

    def get(self, dau, _):
        return [self.chu, lambda: self.chon or tu_choi("chưa chọn chữ nào")][dau == "sel.first"]()

    def index(self, _):
        return f"{self.tren + 1}.0"

    def yview_moveto(self, _):
        self.tren = 0

    def yview_scroll(self, so, don_vi):
        don_vi in ("units", "pages", "pixels") or tu_choi(f'bad argument "{don_vi}"')
        self.diem = getattr(self, "diem", 0) + so * (don_vi == "pixels")
        so = so * (don_vi != "pixels")
        tong = self.chu().count("\n") + 1
        self.tren = max(0, min(tong - self.CAO, self.tren + so * [1, self.CAO - 2][don_vi == "pages"]))
        self.xem("yscrollcommand")(str(self.tren / tong), str(min(1, (self.tren + self.CAO) / tong)))

    def winfo_width(self):
        return self.goc().rong


class Goc(Vat):
    """Cửa sổ gốc giả trên màn hình 1920 x 1080."""

    tieu_de_hong = False   # True: đóng vai máy đời cũ, không cho đổi màu thanh tiêu đề

    def __init__(self, he="win32", ban_tk=8.6):
        super().__init__()
        self.ban_tk = ban_tk
        self.hen, self.toan, self.mo, self.bo_nho_tam = [], False, True, ""
        self.da_goi, self.lenh_tcl = [], []
        hong = lambda lenh: self.tieu_de_hong and "MacWindowStyle" in lenh[0] and tu_choi("invalid command name")
        self.tk = types.SimpleNamespace(call=lambda *lenh: hong(lenh) or self.da_goi.append(lenh) or he)
        self.createcommand = lambda ten, viec: self.lenh_tcl.append((ten, viec))
        self.update_idletasks, self.wm_frame = lambda: None, lambda: "0x10"
        self.winfo_screenwidth, self.winfo_screenheight = lambda: 1920, lambda: 1080
        self.title = self.minsize = self.iconphoto = self.mainloop = lambda *_: None
        self.getboolean = bool

    def geometry(self, co=""):
        self.rong, self.cao = map(int, (co or f"{self.rong}x{self.cao}").partition("+")[0].split("x"))
        return f"{self.rong}x{self.cao}+0+0"

    def after(self, _, viec):
        self.hen.append(viec)
        return len(self.hen)

    def after_cancel(self, so):
        self.hen[so - 1] = lambda: None

    def attributes(self, _, *moi):
        self.toan = (*moi, self.toan)[0]
        return self.toan

    def clipboard_clear(self):
        self.bo_nho_tam = ""

    def clipboard_append(self, chu):
        self.bo_nho_tam += chu

    def destroy(self):
        self.mo = False


class Phong:
    """Phông giả: ký tự rộng bằng cỡ chữ, cao gấp đôi. Cascadia Mono giả thiếu chữ ᵀ nên bị lệch cột."""

    def __init__(self, _, family, size, weight, underline):
        self.family, self.size, self.weight, self.underline = family, size, weight, underline

    def configure(self, size):
        self.size = size

    def measure(self, chu):
        return len(chu) * self.size + chu.count("ᵀ") * (self.family == "Cascadia Mono")

    def metrics(self, _):
        return 2 * self.size


def tkinter_gia(tep_chon="", Tk=Goc, ban_tk=8.6):
    return types.SimpleNamespace(
        Tk=Tk, Text=VungChu, Label=Nhan, Frame=Vat, TclError=LoiTcl, TkVersion=ban_tk,
        PhotoImage=lambda **_: types.SimpleNamespace(put=lambda *_, **__: None),
        font=types.SimpleNamespace(Font=Phong, families=lambda _: ("Arial", "Cascadia Mono", "Consolas")),
        filedialog=types.SimpleNamespace(askopenfilename=lambda **_: tep_chon),
    )


def dat_tkinter(monkeypatch, gia):
    for ten in ("tkinter", "tkinter.font", "tkinter.filedialog"):
        monkeypatch.setitem(sys.modules, ten, gia)
    monkeypatch.setattr(sys, "argv", ["giao_dien"])


def mo(tep_chon="", he="win32", ban_tk=8.6):
    gia = tkinter_gia(tep_chon, ban_tk=ban_tk)
    return giao_dien.CuaSo(gia, gia.Tk(he, ban_tk), Phien(vi_du_co_san()))


def bam(cs, phim, chu="", luc=0):
    """Bấm một phím vào dòng lệnh. Không bị chặn thì gõ hoặc xoá chữ như Text thật."""
    viec = cs.lenh.viec(phim) or cs.lenh.viec("<Key>")
    mac_dinh = [lambda: cs.lenh.insert("end", chu, ""), lambda: cs.lenh.manh and cs.lenh.manh.pop()][phim == "<BackSpace>"]
    viec(SuKien(chu, 0, luc)) == "break" or mac_dinh()


def go(cs, dong):
    for chu in dong:
        bam(cs, "<Key>", chu)


def doi_be_rong(cs, rong):
    cs.goc.rong = rong
    cs.man.viec("<Configure>")(SuKien())
    chay_hen(cs)


def chay_hen(cs):
    viec, cs.goc.hen = cs.goc.hen, []
    for v in viec:
        v()


# ---------- Màu ----------

def do_sang(mau):
    """Độ sáng tương đối theo WCAG 2."""
    kenh = [int(mau[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = ([x / 12.92, ((x + 0.055) / 1.055) ** 2.4][x > 0.04045] for x in kenh)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def tuong_phan(a, b):
    toi, sang = sorted(map(do_sang, (a, b)))
    return (sang + 0.05) / (toi + 0.05)


def test_moi_kieu_cua_trang_deu_co_mau():
    assert tuple(k[0] for k in giao_dien.KIEU_CHU) == KIEU


def test_mau_du_tuong_phan_de_chieu():
    for kieu, mau, nen, _ in giao_dien.KIEU_CHU:
        can = [4.5, 3.5][kieu in ("mo", "ke")]
        for mat in (giao_dien.BANG, giao_dien.KHAY):
            assert tuong_phan(mau, nen or mat) >= can, f"{kieu} khó đọc trên nền {nen or mat}"
    assert tuong_phan(giao_dien.CON_TRO, giao_dien.BANG) >= 4.5, "ô chốt chìm vào nền"


def test_moi_mau_chi_mang_mot_nghia():
    co_nghia = filter(lambda k: k[0] in ("thuong", "truoc", "sau", "dung", "sai"), giao_dien.KIEU_CHU)
    mau = [k[1] for k in co_nghia] + [giao_dien.CON_TRO]
    assert [mau.count(m) for m in mau] == [1] * 6


def test_dung_va_sai_khac_nhau_ca_khi_khong_thay_mau():
    """Gạch chân phải nằm trong phông, vì gạch chân của kiểu chữ biến mất trên Windows khi đổi cỡ."""
    cs = mo()
    assert cs.man.phong_cua("sai").underline and not cs.man.phong_cua("dung").underline
    assert not cs.bao.phong_cua("sai").underline, "thông báo gạch chân trông như đường link"


# ---------- Phím ----------

def test_phim_so_doi_trang_khi_dong_lenh_trong():
    cs = mo()
    for so in ("3", "2", "1"):
        bam(cs, "<Key>", so)
        assert (cs.phien.trang, cs.lenh.chu()) == (int(so), "")


def test_phim_so_la_chu_binh_thuong_khi_dang_go_lenh():
    cs = mo()
    go(cs, "thu 1 2")
    assert (cs.phien.trang, cs.lenh.chu()) == (1, "thu 1 2")


def test_enter_gui_lenh_roi_xoa_dong_lenh():
    cs = mo()
    go(cs, "thu 1 1")
    bam(cs, "<Return>")
    assert (cs.phien.trang, cs.lenh.chu()) == (4, "")
    assert "Thử nghiệm" in cs.man.chu()


def test_mui_ten_buoc_toi_va_lui_chi_khi_dong_lenh_trong():
    cs = mo()
    bam(cs, "<Right>")
    assert cs.phien.trang == 2
    bam(cs, "<Left>")
    assert cs.phien.trang == 1
    go(cs, "x")
    bam(cs, "<Right>")
    assert cs.phien.trang == 1


def test_giu_backspace_xoa_het_lenh_roi_dung():
    cs = mo()
    bam(cs, "<Key>", "3")
    go(cs, "bo")
    for luc in (1000, 1030, 1060, 1090):   # phím giữ lặp mỗi 30 mili giây
        bam(cs, "<BackSpace>", luc=luc)
    assert (cs.phien.trang, cs.lenh.chu()) == (3, "")
    bam(cs, "<BackSpace>", luc=2000)
    assert cs.phien.trang == 2


def test_tab_doi_bo_du_lieu():
    cs = mo()
    dau = cs.phien.bo.ten
    bam(cs, "<Tab>")
    assert cs.phien.bo.ten != dau and cs.phien.bo.ten in cs.dau.chu()
    bam(cs, "<Shift-Tab>")
    assert cs.phien.bo.ten == dau


def test_esc_xoa_lenh_truoc_roi_moi_thoat_toan_man_hinh():
    cs = mo()
    co = cs.chu.size
    bam(cs, "<F11>")
    doi_be_rong(cs, 1920)
    assert cs.goc.toan and cs.chu.size > co, "toàn màn hình phải cho chữ to hơn"
    go(cs, "bo")
    bam(cs, "<Escape>")
    assert cs.goc.toan and cs.lenh.chu() == ""
    bam(cs, "<Escape>")
    chay_hen(cs)
    assert not cs.goc.toan and cs.chu.size == co


def test_ctrl_c_chep_chu_chon_tren_trang():
    cs = mo()
    assert cs.lenh.viec("<<Copy>>")(SuKien()) != "break"
    cs.man.chon = "9/10"
    cs.lenh.viec("<<Copy>>")(SuKien())
    assert cs.goc.bo_nho_tam == "9/10"


def test_bam_chuot_xong_thi_dong_lenh_giu_lai_focus():
    cs = mo()
    cs.man.focus_set()
    cs.goc.viec("<ButtonRelease-1>")(SuKien())
    assert cs.goc.focus is cs.lenh


# ---------- Cỡ chữ và cuộn ----------

def test_cua_so_mo_vua_man_hinh():
    cs = mo()
    assert cs.cot == giao_dien.COT
    assert cs.goc.rong <= 1920 and cs.goc.cao <= 1080


def test_phong_chu_co_gioi_han():
    cs = mo()
    co = cs.chu.size
    for _ in range(40):
        bam(cs, "<Control-plus>")
    assert co < cs.chu.size <= giao_dien.CO_TO and cs.cot >= giao_dien.COT_IT_NHAT
    for _ in range(40):
        bam(cs, "<Control-minus>")
    assert cs.chu.size == giao_dien.CO_NHO
    bam(cs, "<Control-Key-0>")
    assert cs.chu.size == co


def test_doi_co_cua_so_chi_ve_lai_khi_so_cot_doi():
    cs = mo()
    lan_ve, ve = [], cs.phien.ve
    cs.phien.ve = lambda cot: lan_ve.append(cot) or ve(cot)
    doi_be_rong(cs, cs.goc.rong)
    assert lan_ve == [], "cỡ không đổi mà vẽ lại thì dễ lặp vô hạn"
    doi_be_rong(cs, cs.goc.rong + 10 * cs.chu.size)
    assert lan_ve == [giao_dien.COT + 10]


def test_giu_cho_dang_doc_khi_ve_lai_va_ve_dau_khi_doi_trang():
    cs = mo()
    cs.lenh.viec("<Next>")(SuKien())
    cho = cs.man.tren
    doi_be_rong(cs, cs.goc.rong + 10 * cs.chu.size)
    assert cs.man.tren == cho > 0
    bam(cs, "<Key>", "3")
    assert cs.man.tren == 0


def test_bao_con_bao_nhieu_dong_chua_hien():
    cs = mo()
    tong = cs.man.chu().count("\n") + 1
    assert f"còn {tong - VungChu.CAO} dòng" in cs.con.xem("text")
    cs.lenh.viec("<Next>")(SuKien())
    assert "hết trang" in cs.con.xem("text")


def test_co_thong_bao_thi_nhuong_cho_va_du_dong():
    cs = mo()
    go(cs, "bo 9")
    bam(cs, "<Return>")
    assert cs.con.xem("text") == "" and cs.bao.chu().startswith(" Không có bộ 9")
    cs.phien.thong_bao = [(" " + "rất dài " * 30, "sai")]
    cs._ve()
    assert cs.bao.xem("height") * cs.cot >= len(cs.bao.chu().strip()), "thông báo dài bị cắt mất chữ"
    bam(cs, "<Key>", "1")
    assert cs.bao.xem("height") == 1 and "PageDown" in cs.con.xem("text")


def test_lan_chuot_cong_don_tung_phan_cua_nac():
    cs = mo()
    for _ in range(3):
        cs.man.viec("<MouseWheel>")(SuKien(delta=-20))
    assert cs.man.tren == 1
    cs.lenh.viec("<MouseWheel>")(SuKien(delta=120))
    assert cs.man.tren == 0


def test_chon_phong_khong_lam_lech_cot():
    assert mo().chu.family == "Consolas"


# ---------- macOS ----------

def test_macos_phim_tat_di_voi_command():
    cs = mo(he="aqua")
    co = cs.chu.size
    bam(cs, "<Command-plus>")
    assert cs.chu.size == co + 2
    bam(cs, "<Command-minus>")
    bam(cs, "<Command-minus>")
    assert cs.chu.size == co - 2
    bam(cs, "<Command-Key-0>")
    assert cs.chu.size == co
    bam(cs, "<Command-equal>")
    assert cs.chu.size == co + 2, "Cmd và phím = phải phóng to được mà không cần giữ Shift"
    bam(cs, "<Command-Control-f>")
    assert cs.goc.toan
    bam(cs, "<Command-Control-f>")
    assert not cs.goc.toan


def test_macos_command_o_mo_hop_thoai(tmp_path):
    tep = tmp_path / "cua_toi.csv"
    tep.write_text("x,y\n0,1\n1,3\n", encoding="utf-8")
    cs = mo(str(tep), he="aqua")
    bam(cs, "<Command-o>")
    assert cs.phien.bo.ten == "cua_toi"


def test_macos_command_w_va_command_q_dong_cua_so():
    cs = mo(he="aqua")
    bam(cs, "<Command-w>")
    assert not cs.goc.mo
    cs = mo(he="aqua")
    ten, viec = cs.goc.lenh_tcl[0]
    viec()
    assert ten == "tk::mac::Quit" and not cs.goc.mo


def test_may_khac_khong_gan_phim_command():
    cs = mo()
    assert not list(filter(lambda g: "Command" in g[0], cs.lenh.da_gan)) and cs.goc.lenh_tcl == []


def test_macos_chi_duong_toi_phim_co_that_tren_macbook():
    """MacBook không có phím PageDown, phải bấm Fn và mũi tên xuống."""
    assert "Fn ↓" in mo(he="aqua").con.xem("text") and "PageDown" in mo().con.xem("text")


def test_macos_tk_8_gui_thang_so_dong_khi_lan():
    cs = mo(he="aqua")
    cs.man.viec("<MouseWheel>")(SuKien(delta=-2))
    assert cs.man.tren == 2
    moi = mo(he="aqua", ban_tk=9.0)
    moi.man.viec("<MouseWheel>")(SuKien(delta=-120))
    assert moi.man.tren == 3


def test_ban_di_chuot_cua_tk_9_cuon_theo_diem_anh():
    """Tk 9 gói hai độ lệch ngang và dọc vào một số: 16 bit cao là ngang, 16 bit thấp là dọc."""
    cs = mo(he="aqua", ban_tk=9.0)
    gui = lambda ngang, doc: cs.man.viec("<TouchpadScroll>")(SuKien(delta=(ngang << 16) | (doc & 0xFFFF)))
    assert gui(0, -30) == "break" and cs.man.diem == 30
    gui(5, 12)
    assert cs.man.diem == 18
    assert mo(he="aqua").man.viec("<TouchpadScroll>") is None, "Tk 8.6 không có sự kiện này"


def test_thanh_tieu_de_den_theo_cua_so(monkeypatch):
    cs = mo(he="aqua")
    assert ("::tk::unsupported::MacWindowStyle", "appearance", ".", "darkaqua") in cs.goc.da_goi
    goi = []
    dwm = types.SimpleNamespace(DwmSetWindowAttribute=lambda khung, so, gia_tri, co: goi.append((khung.value, so, gia_tri._obj.value)))
    monkeypatch.setattr(ctypes, "windll", types.SimpleNamespace(dwmapi=dwm), raising=False)
    mo()
    assert goi == [(0x10, 20, 1), (0x10, 35, 0x0C0C0C)]


def test_nut_xanh_tren_macos_cung_lam_chu_to_va_ra_thi_ve_khung_cu():
    """Vào toàn màn hình bằng nút trên thanh tiêu đề thì không có phím nào được bấm."""
    cs = mo(he="aqua")
    chay_hen(cs)
    doi_be_rong(cs, cs.goc.rong)
    co, khung = cs.chu.size, (cs.goc.rong, cs.goc.cao)
    cs.goc.toan = True
    doi_be_rong(cs, 1920)
    assert cs.chu.size > co
    cs.goc.toan = False
    doi_be_rong(cs, 588)   # macOS thu cửa sổ về cỡ nhỏ nhất khi ra khỏi toàn màn hình
    assert (cs.goc.rong, cs.goc.cao) == khung
    doi_be_rong(cs, cs.goc.rong)
    assert cs.chu.size == co


def test_windows_ra_khoi_toan_man_hinh_thi_thanh_tieu_de_van_den(monkeypatch):
    """Windows tạo khung cửa sổ mới khi ra khỏi toàn màn hình, nên phải đặt màu lại."""
    goi = []
    dwm = types.SimpleNamespace(DwmSetWindowAttribute=lambda *so: goi.append(so[1]))
    monkeypatch.setattr(ctypes, "windll", types.SimpleNamespace(dwmapi=dwm), raising=False)
    cs = mo()
    bam(cs, "<F11>")
    chay_hen(cs)
    dau = len(goi)
    bam(cs, "<F11>")
    chay_hen(cs)
    assert goi[dau:] == [20, 35]


def test_may_cu_khong_doi_duoc_mau_tieu_de_van_mo_duoc(monkeypatch):
    monkeypatch.setattr(Goc, "tieu_de_hong", True)
    assert all(mo(he=he).goc.mo for he in ("aqua", "win32", "x11"))


# ---------- Z3 và Lean chạy nền ----------

def z3_cho_lenh(monkeypatch):
    """Z3 giả chỉ trả lời khi được mở khoá, kèm đồng hồ chỉnh tay được."""
    mo_khoa, gio = threading.Event(), [100.0]
    monkeypatch.setattr(trang, "chay_z3", lambda noi_dung, giay: mo_khoa.wait(20) and ("unsat", "Z3 version 9.9.9"))
    monkeypatch.setattr(trang.time, "monotonic", lambda: gio[0])
    return mo_khoa, gio


def cho_z3(cs):
    for _ in range(2000):
        cs.phien.dang_chay() and threading.Event().wait(0.01)
    assert not cs.phien.dang_chay()


def test_dang_chay_thi_tu_ve_lai_toi_khi_xong(monkeypatch):
    mo_khoa, gio = z3_cho_lenh(monkeypatch)
    cs = mo()
    go(cs, "z3")
    bam(cs, "<Return>")
    assert "đang chạy, 0 giây" in cs.man.chu() and "Nguyên văn đưa cho Z3" in cs.man.chu()
    lan_viet = []
    viet = cs._viet
    monkeypatch.setattr(cs, "_viet", lambda vung, trang: lan_viet.append(vung) or viet(vung, trang))
    chay_hen(cs)
    assert lan_viet == [] and len(cs.goc.hen) == 1, "chữ chưa đổi mà vẽ lại thì mất phần người xem đang bôi đen"
    gio[0] += 1
    chay_hen(cs)
    assert "đang chạy, 1 giây" in cs.man.chu()
    bam(cs, "<Key>", "1")
    lan_viet.clear()
    gio[0] += 1
    chay_hen(cs)
    assert lan_viet == [], "trang trước và sau không có câu nào của Z3 nên không vẽ lại"
    bam(cs, "<Key>", "3")
    mo_khoa.set()
    cho_z3(cs)
    chay_hen(cs)
    assert "unsat, bản 9.9.9, vừa chạy hết 2.0 giây" in cs.man.chu()
    assert cs.goc.hen == [], "xong rồi thì thôi không hẹn nữa"


def test_xong_ngay_luc_dang_ve_thi_khong_bi_bo_sot(monkeypatch):
    """Trang vẽ ra còn ghi đang chạy thì phải ngó lại thêm một lần, dù lúc vẽ xong Z3 đã trả lời."""
    mo_khoa, _ = z3_cho_lenh(monkeypatch)
    cs = mo()
    ve = cs.phien.ve

    def ve_roi_xong(cot):
        noi_dung = ve(cot)
        mo_khoa.set()
        cho_z3(cs)
        return noi_dung

    monkeypatch.setattr(cs.phien, "ve", ve_roi_xong)
    go(cs, "z3")
    bam(cs, "<Return>")
    assert "đang chạy" in cs.man.chu()
    chay_hen(cs)
    assert "unsat, bản 9.9.9" in cs.man.chu() and "đang chạy" not in cs.man.chu()


def test_bam_nhieu_phim_luc_dang_chay_chi_giu_mot_lan_hen(monkeypatch):
    mo_khoa, _ = z3_cho_lenh(monkeypatch)
    cs = mo()
    go(cs, "z3")
    bam(cs, "<Return>")
    for phim in "121":
        bam(cs, "<Key>", phim)
    chay_hen(cs)
    assert len(cs.goc.hen) == 1, "mỗi lần bấm phím lại thêm một vòng hẹn thì cửa sổ chậm dần"
    mo_khoa.set()
    cho_z3(cs)


# ---------- File và đóng mở ----------

def test_lenh_mo_hien_hop_thoai_chon_file(tmp_path):
    tep = tmp_path / "cua_toi.csv"
    tep.write_text("x,y\n0,1\n1,3\n", encoding="utf-8")
    cs = mo(str(tep))
    go(cs, "mo")
    bam(cs, "<Return>")
    assert cs.phien.bo.ten == "cua_toi" and not cs.phien.can_mo_tep

    huy = mo("")
    bam(huy, "<Control-o>")
    assert huy.phien.bo.ten == vi_du_co_san()[0].ten


def test_lenh_thoat_dong_cua_so():
    cs = mo()
    go(cs, "thoat")
    bam(cs, "<Return>")
    assert not cs.goc.mo


def test_main_giu_loi_cua_moi_file_khong_mo_duoc(monkeypatch):
    dat_tkinter(monkeypatch, tkinter_gia())
    nhan = []
    monkeypatch.setattr(giao_dien, "mo_cua_so", nhan.append)
    monkeypatch.setattr(sys, "argv", ["giao_dien", "khong_co_1.csv", "khong_co_2.csv"])
    assert giao_dien.main() == 0
    bao = "".join(chu for chu, _ in nhan[0].thong_bao)
    assert "khong_co_1.csv" in bao and "khong_co_2.csv" in bao


def test_main_giu_ca_loi_cua_csv_hong_trong_du_lieu(tmp_path, monkeypatch):
    (tmp_path / "du_lieu").mkdir()
    (tmp_path / "du_lieu" / "hong.csv").write_text("x,y\n0,a\n", encoding="utf-8")
    monkeypatch.setattr("hoi_quy_chinh_xac.trang.THU_MUC", str(tmp_path))
    dat_tkinter(monkeypatch, tkinter_gia())
    nhan = []
    monkeypatch.setattr(giao_dien, "mo_cua_so", nhan.append)
    for tham_so, can in ([], ["hong.csv"]), (["khong_co.csv"], ["hong.csv", "khong_co.csv"]):
        monkeypatch.setattr(sys, "argv", ["giao_dien", *tham_so])
        assert giao_dien.main() == 0
        bao = "".join(chu for chu, _ in nhan[-1].thong_bao)
        assert all(ten in bao for ten in can), bao


def test_main_mo_duoc_cua_so_thi_tra_0(monkeypatch):
    dat_tkinter(monkeypatch, tkinter_gia())
    assert giao_dien.main() == 0


def test_thieu_tkinter_thi_huong_dan_dung_he_dieu_hanh(monkeypatch, capsys):
    dat_tkinter(monkeypatch, None)
    for he, cach in (("win32", "Modify"), ("darwin", f"brew install python-tk@{sys.version_info[0]}.{sys.version_info[1]}"), ("linux", "apt install python3-tk")):
        monkeypatch.setattr(sys, "platform", he)
        assert giao_dien.main() == 1
        ra, loi = capsys.readouterr()
        assert ra == "" and cach in loi and "Traceback" not in loi


def test_khong_co_man_hinh_thi_bao_ro(monkeypatch, capsys):
    dat_tkinter(monkeypatch, tkinter_gia(Tk=lambda: tu_choi("no display name")))
    assert giao_dien.main() == 1
    loi = capsys.readouterr().err
    assert "no display name" in loi and "không có màn hình" in loi and "Traceback" not in loi


# ---------- Tk thật ----------

def _tkinter_that():
    try:
        tkinter = giao_dien._nap_tkinter()
        tkinter.Tk().destroy()
        return tkinter
    except Exception as loi:   # thiếu tkinter là KhongMoDuoc, thiếu màn hình là TclError
        raise unittest.SkipTest(f"không mở được cửa sổ thật: {loi}") from None


def test_cua_so_that_nhan_du_cac_phim(monkeypatch):
    """Mở cửa sổ thật rồi bấm như người dùng."""
    tkinter = _tkinter_that()
    loi = []
    monkeypatch.setattr(tkinter.Tk, "report_callback_exception", lambda self, *e: loi.append(e[1]))
    bon_diem, bac_ba = vi_du_co_san()[:2]
    phien = Phien([bon_diem, bac_ba])
    goc = tkinter.Tk()
    cua_so = giao_dien.CuaSo(tkinter, goc, phien)

    def bam(*cac_phim):
        for phim in cac_phim:
            cua_so.lenh.focus_force()
            cua_so.lenh.event_generate(f"<{phim}>")
            goc.update()

    dang_go = lambda: cua_so.lenh.get("1.0", "end-1c")
    tren_man_hinh = lambda: cua_so.man.get("1.0", "end")
    goc.update()
    assert "0.9000000000000004" in tren_man_hinh() and "9/10" in tren_man_hinh()
    bam("Key-2", "Return")
    assert (phien.trang, phien.buoc, dang_go()) == (2, 1, "") and "vế phải" in tren_man_hinh()
    bam("Left")
    assert (phien.trang, phien.buoc) == (2, 0)
    bam("Key-t", "Key-h", "Key-u", "Key-space", "Key-1", "Key-space", "Key-1")
    assert (phien.trang, dang_go()) == (2, "thu 1 1"), "đang gõ dở thì phím số không được đổi trang"
    bam("Return")
    assert phien.trang == 4 and phien.v == [1, 1] and dang_go() == "" and "3/10" in tren_man_hinh()
    bam("Tab")
    assert phien.bo is bac_ba and phien.trang == 3 and dang_go() == ""
    truoc = cua_so.chu.metrics("linespace")
    bam("Control-minus", "Control-minus")
    assert cua_so.chu.metrics("linespace") < truoc
    goc.geometry("700x420")
    goc.update()
    bam("Key-1")
    assert "133784093447/37700" in tren_man_hinh()
    bam("Key-z", "Key-3", "Return")
    het_gio = time.monotonic() + 40
    while "đang chạy" in tren_man_hinh() and time.monotonic() < het_gio:
        goc.update()
        time.sleep(0.01)
    assert "vừa chạy hết" in tren_man_hinh() or "máy này chưa cài Z3" in tren_man_hinh()
    bam("Key-t", "Key-h", "Key-o", "Key-a", "Key-t", "Return")
    assert phien.xong is True and loi == []
