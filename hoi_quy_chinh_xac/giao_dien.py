"""Cửa sổ của dự án: nền đen, trông và gõ lệnh như terminal.

    python3 -m hoi_quy_chinh_xac.giao_dien               các ví dụ có sẵn và CSV trong du_lieu/
    python3 -m hoi_quy_chinh_xac.giao_dien a.csv b.csv   mở thêm file của mình

File này chỉ lo phần nhìn và phím bấm. Phép tính, nội dung các trang và lệnh nằm trong trang.py.
"""
import math
import sys
import textwrap

from hoi_quy_chinh_xac.trang import Phien

# ---------- Bảng màu ----------

BANG = KHAY = "#0C0C0C"             # đen của Windows Terminal, dùng cho mọi vùng nên nhìn liền một khối
TRANG, MO, VANG = "#EDEDED", "#9E9E9E", "#FFD75F"
CON_TRO = "#FFB454"                 # khối "đang ở đây": con trỏ dòng lệnh và ô chốt trong ma trận
VET_CHON = "#264F78"                # chữ đang kéo chuột chọn

NHE, DAM, GACH = 0, 1, 2            # nét chữ: thường, đậm, đậm kèm gạch chân

# (kiểu trong trang.py, màu chữ, màu nền, nét). Mỗi màu chỉ mang một nghĩa.
KIEU_CHU = (
    ("thuong", TRANG, "", NHE),
    ("mo", MO, "", NHE),
    ("tieu_de", TRANG, "", DAM),
    ("truoc", "#7CC7FF", "", NHE),     # xanh dương: số của float
    ("sau", VANG, "", DAM),            # vàng: số của thư viện
    ("dung", "#6FE07A", "", DAM),      # xanh lá: đã kiểm và đúng
    ("sai", "#FF8A80", "", GACH),      # đỏ, thêm gạch chân để không chỉ dựa vào màu
    ("chot", KHAY, CON_TRO, DAM),
    ("ke", "#7A7A7A", "", NHE),
    ("phim", TRANG, "", DAM),
)

# ---------- Cỡ và phông ----------

COT, DONG = 100, 29               # cửa sổ lúc mở. Cộng các khoảng đệm thì cao chừng 32 dòng
COT_IT_NHAT = 80                  # bảng của trang 1 cần gần 80 cột, chữ không được to quá mức này
DONG_CHIEU = 24                   # toàn màn hình: chữ to nhất mà trang Chứng minh vẫn hiện hết
CO_NHO, CO_MO, CO_TO = 9, 20, 48  # cỡ chữ nhỏ nhất, lớn nhất lúc mở, lớn nhất
LE, DEM = 14, 6                   # lề trái phải và khoảng đệm trên dưới, tính bằng pixel
TONG_DEM = 13 * DEM               # mọi khoảng đệm trên dưới cộng lại

PHONG = ("Cascadia Mono", "Consolas", "Menlo", "Liberation Mono", "DejaVu Sans Mono", "Courier New")
# Chữ có trong các trang mà phông hay thiếu. Thiếu thì máy mượn phông khác và cột bị lệch.
CHU_KHO = "ếộựẵỳĐᵀ≈−·≥²⁹…─│┌┘"

# ---------- Khi không mở được cửa sổ ----------

CACH_CAI = (
    ("win", "chạy lại bộ cài Python, chọn Modify rồi đánh dấu tcl/tk and IDLE"),
    ("darwin", f"brew install python-tk@{sys.version_info[0]}.{sys.version_info[1]}   (Python tải từ python.org thì đã có sẵn)"),
    ("", "sudo apt install python3-tk   (Fedora: sudo dnf install python3-tkinter)"),
)


class KhongMoDuoc(RuntimeError):
    """Máy thiếu tkinter hoặc không có màn hình. Nội dung lỗi là hướng dẫn sửa."""


def _nap_tkinter():
    """Chỉ nạp tkinter lúc mở cửa sổ, để máy thiếu tkinter vẫn import được file này."""
    try:
        import tkinter
        import tkinter.filedialog
        import tkinter.font
    except ImportError:
        cach = next(filter(lambda c: sys.platform.startswith(c[0]), CACH_CAI))[1]
        raise KhongMoDuoc(f"Python trên máy này chưa có tkinter nên không mở được cửa sổ.\nCách sửa: {cach}") from None
    return tkinter


def _chu_net_tren_windows():
    """Không gọi hàm này thì ở tỉ lệ 125% tới 150% Windows phóng to ảnh của cửa sổ, chữ bị nhoè."""
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(2)   # 2: kéo sang máy chiếu chữ vẫn nét
    except (ImportError, AttributeError, OSError):
        pass


# ---------- Cửa sổ ----------

def _tach(dong):
    """Các mảnh (chữ, kiểu) sẵn sàng để tô. Dòng chỉ có tên trang thì viết chữ to.

    Khoảng trắng đầu mảnh không mang kiểu, để gạch chân và chữ to không ăn vào lề.
    Riêng ô chốt giữ nguyên, để cả ô được tô chứ không chỉ con số.
    """
    chi_co_ten = all(kieu == "tieu_de" for _, kieu in dong)
    for chu, kieu in dong:
        than = [chu.lstrip(), chu][kieu == "chot"]
        yield chu[:len(chu) - len(than)], "thuong"
        yield than, kieu + "_to" * chi_co_ten


class CuaSo:
    """Vẽ một Phien lên cửa sổ. Phím nào cũng tới dòng lệnh, vì dòng lệnh luôn giữ focus."""

    def __init__(self, tkinter, goc, phien):
        self.tkinter, self.goc, self.phien = tkinter, goc, phien
        self.he = goc.tk.call("tk", "windowingsystem")   # win32, aqua hoặc x11
        self.hen = self.noi = self.nhip = None
        self.toan, self.khung = False, ""   # đang chiếu toàn màn hình hay không, và khung cửa sổ trước lúc chiếu
        self.cot, self.co_that, self.so_dong, self.khoang = 0, 0, 1, (0, 1)
        self.luc_xoa, self.lan_du = -1000, 0
        self._chon_phong()
        self._dung_khung()
        self._gan_phim()
        self._mo_vua_man_hinh()
        self._tieu_de_den()
        self.lenh.focus_force()

    # ---------- Dựng ----------

    def _chon_phong(self):
        """Phông đầu tiên giữ được lưới ký tự, kể cả với chữ Việt có dấu và ký hiệu toán."""
        def tao(ten, net=NHE):
            return self.tkinter.font.Font(
                self.goc, family=ten, size=CO_MO, weight=["bold", "normal"][net == NHE], underline=int(net == GACH))

        def so_chu_lech(ten):
            chuan = tao(ten).measure("0")
            return sum(phong.measure(k) != chuan for phong in (tao(ten), tao(ten, DAM)) for k in CHU_KHO)

        may_co = self.tkinter.font.families(self.goc)
        # Tên "Courier" lúc nào cũng dùng được, Tk tự thay bằng một phông đều có trên máy.
        ten = min(list(filter(lambda p: p in may_co, PHONG)) or ["Courier"], key=so_chu_lech)
        # Gạch chân nằm trong phông chứ không trong kiểu chữ: Tk trên Windows không tính lại chỗ đặt
        # nét gạch của kiểu chữ khi đổi cỡ, nên ở cỡ nhỏ nét đó rơi ra ngoài dòng và biến mất.
        self.chu, self.dam, self.gach, self.to = tao(ten), tao(ten, DAM), tao(ten, GACH), tao(ten, DAM)
        self.thuoc = tao(ten)   # chỉ để đo thử cỡ khác, không vùng nào dùng

    def _vung(self, cha, nen):
        """Một vùng chữ chỉ đọc cao một dòng, dùng chung bảng kiểu chữ."""
        vung = self.tkinter.Text(
            cha, width=1, height=1, bg=nen, fg=TRANG, font=self.chu, bd=0, highlightthickness=0,
            padx=LE, pady=DEM, wrap="word", state="disabled", cursor="arrow", takefocus=False,
            selectbackground=VET_CHON, selectforeground=TRANG, inactiveselectbackground=VET_CHON,
        )
        for kieu, mau, nen_chu, net in KIEU_CHU:
            vung.tag_configure(kieu, foreground=mau, background=nen_chu, font=(self.chu, self.dam, self.gach)[net])
        vung.tag_configure("tieu_de_to", foreground=TRANG, font=self.to)
        return vung

    def _dung_khung(self):
        tk, goc = self.tkinter, self.goc
        goc.title("Hồi quy chính xác trên số hữu tỉ")
        goc.configure(bg=BANG)
        # Hình một phân số thay cho hình mặc định của Tk. Phải giữ lại, không thì Python xoá mất ảnh.
        self.hinh = tk.PhotoImage(master=goc, width=32, height=32)
        for mau, *o in ((KHAY, 0, 0, 32, 32), (VANG, 11, 4, 21, 12), (TRANG, 5, 15, 27, 17), (VANG, 11, 20, 21, 28)):
            self.hinh.put(mau, to=tuple(o))
        goc.iconphoto(True, self.hinh)

        # Khay được đặt trước, nên cửa sổ có thấp tới đâu thì dòng lệnh vẫn còn chỗ.
        khay = tk.Frame(goc, bg=KHAY)
        khay.pack(side="bottom", fill="x")
        dong_nhac = tk.Frame(khay, bg=KHAY)
        dong_nhac.pack(side="bottom", fill="x", padx=LE, pady=(DEM, 2 * DEM))
        self.goi_y = self._vung(khay, KHAY)
        self.goi_y.pack(side="bottom", fill="x")
        self.con = tk.Label(khay, bg=KHAY, fg=MO, font=self.chu, bd=0, padx=0, pady=DEM)
        self.con.pack(side="right", anchor="n")
        self.bao = self._vung(khay, KHAY)
        self.bao.tag_configure("sai", font=self.dam)   # lời báo đã nói rõ, gạch chân lại giống đường link
        self.bao.pack(side="left", fill="x", expand=True)

        self.dau = self._vung(goc, KHAY)
        self.dau.pack(side="top", fill="x")
        self.man = self._vung(goc, BANG)
        self.man.configure(pady=2 * DEM, yscrollcommand=self._bao_con_lai)
        self.man.pack(side="top", fill="both", expand=True)

        nhac = tk.Label(dong_nhac, text=" hoi_quy> ", bg=KHAY, fg=MO, font=self.dam, bd=0, padx=0, pady=0)
        nhac.pack(side="left")
        self.lenh = tk.Text(
            dong_nhac, width=1, height=1, bg=KHAY, fg=TRANG, font=self.chu, bd=0, highlightthickness=0,
            padx=0, pady=0, wrap="none", blockcursor=True, insertbackground=CON_TRO, insertunfocussed="hollow",
            insertontime=600, insertofftime=400, selectbackground=VET_CHON, selectforeground=TRANG,
        )
        self.lenh.pack(side="left", fill="x", expand=True)

    def _tieu_de_den(self):
        """Thanh tiêu đề đen theo cửa sổ. Máy không có chức năng này thì giữ màu mặc định."""
        def macos():
            self.goc.tk.call("::tk::unsupported::MacWindowStyle", "appearance", ".", "darkaqua")

        def windows():
            import ctypes
            khung = ctypes.c_void_p(int(self.goc.wm_frame(), 16))
            for so, muc in ((20, 1), (35, 0x0C0C0C)):   # 20: kiểu tối của Windows 10, 35: đúng màu nền, từ Windows 11
                muc = ctypes.c_int(muc)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(khung, so, ctypes.byref(muc), ctypes.sizeof(muc))

        self.goc.update_idletasks()   # cửa sổ phải hiện ra rồi mới đổi được
        try:
            [macos, windows][self.he == "win32"]()
        except (self.tkinter.TclError, ImportError, AttributeError, OSError):   # Linux và máy đời cũ
            pass

    # ---------- Phím và chuột ----------

    def _gan(self, vat, su_kien, viec):
        """Có tên phím chỉ tồn tại trên một hệ điều hành, ví dụ ISO_Left_Tab trên Linux."""
        try:
            vat.bind(su_kien, viec)
        except self.tkinter.TclError:
            pass

    def _gan_phim(self):
        phien, mac = self.phien, self.he == "aqua"
        luon = lambda viec, *so: lambda _: self._lam(viec, *so)
        khi_trong = lambda viec: lambda _: self._trong() and self._lam(viec)
        phong = lambda them: lambda _: self._phong(them)
        cuon = lambda so, don_vi: lambda _: self._cuon(so, don_vi)
        for su_kien, viec in (
            ("<Key>", self._go_so), ("<Return>", self._gui), ("<KP_Enter>", self._gui),
            ("<Left>", khi_trong(phien.lui)), ("<Right>", khi_trong(phien.tiep)), ("<BackSpace>", self._xoa_lui),
            ("<Tab>", luon(phien.doi_bo, 1)), ("<Shift-Tab>", luon(phien.doi_bo, -1)), ("<ISO_Left_Tab>", luon(phien.doi_bo, -1)),
            ("<Prior>", cuon(-1, "pages")), ("<Next>", cuon(1, "pages")),
            ("<F11>", self._doi_toan_man), ("<Escape>", self._thoat_bot), ("<<Copy>>", self._chep),
        ):
            self._gan(self.lenh, su_kien, viec)

        to_hop = (
            ("o", luon(self._chon_tep)), ("O", luon(self._chon_tep)),
            ("plus", phong(2)), ("equal", phong(2)), ("KP_Add", phong(2)),
            ("minus", phong(-2)), ("KP_Subtract", phong(-2)), ("Key-0", phong(0)),
        )
        dong = lambda *_: self.goc.destroy()
        rieng_macos = (("w", dong), ("Control-f", self._doi_toan_man))   # macOS giữ F11 cho việc khác
        for nut, cac_phim in (("Control", to_hop), ("Command", (to_hop + rieng_macos) * mac)):
            for phim, viec in cac_phim:
                self._gan(self.lenh, f"<{nut}-{phim}>", viec)
        mac and self.goc.createcommand("tk::mac::Quit", dong)   # Cmd Q, và mục Quit trên thanh menu

        # Windows gửi sự kiện lăn tới ô đang giữ focus, máy khác gửi tới vùng dưới con chuột.
        for vat in (self.lenh, self.man, self.dau, self.bao, self.goi_y, self.goc):
            self._gan(vat, "<MouseWheel>", self._lan)
            self._gan(vat, "<TouchpadScroll>", self._luot)
            self._gan(vat, "<Control-MouseWheel>", lambda sk: self._phong([-2, 2][sk.delta > 0]))
            for nut, chieu in ((4, -1), (5, 1)):   # Linux với Tk 8.6 coi bánh lăn là nút 4 và nút 5
                self._gan(vat, f"<Button-{nut}>", cuon(3 * chieu, "units"))
                self._gan(vat, f"<Control-Button-{nut}>", phong(-2 * chieu))
        self.goc.bind("<ButtonRelease-1>", lambda _: self.lenh.focus_set())
        self.man.bind("<Configure>", self._hen_xep)

    def _trong(self):
        return self.lenh.get("1.0", "end-1c") == ""

    def _xoa_lenh(self):
        self.lenh.delete("1.0", "end")

    def _go_so(self, su_kien):
        """Số 1, 2, 3 đổi trang ngay, trừ khi đang gõ dở một lệnh như `thu 1 1`."""
        return self._trong() and su_kien.char in ("1", "2", "3") and self._lam(self.phien.doi_trang, int(su_kien.char))

    def _xoa_lui(self, su_kien):
        """Backspace khi trống là lùi. Giữ phím để xoá cả lệnh thì xoá hết rồi dừng, không lùi trang theo."""
        cach, self.luc_xoa = su_kien.time - self.luc_xoa, su_kien.time
        return self._trong() and (cach > 100 and self._lam(self.phien.lui) or "break")

    def _gui(self, _):
        dong = self.lenh.get("1.0", "end-1c").replace("\n", " ")
        self._xoa_lenh()
        return self._lam(self.phien.lenh, dong)

    def _thoat_bot(self, _):
        """Esc xoá dòng lệnh trước, dòng lệnh trống rồi mới thoát toàn màn hình."""
        [self._xoa_lenh, lambda: self._toan_man() and self._doi_toan_man()][self._trong()]()
        return "break"

    def _chep(self, _):
        """Ctrl+C chép phần kéo chuột chọn trên trang, dù focus đang ở dòng lệnh."""
        try:
            chu = self.man.get("sel.first", "sel.last")
        except self.tkinter.TclError:   # không chọn gì trên trang, để Tk tự chép trong dòng lệnh
            return ""
        self.goc.clipboard_clear()
        self.goc.clipboard_append(chu)
        return "break"

    def _lam(self, viec, *tham_so):
        """Làm một việc của phiên rồi vẽ lại. Trả "break" để Tk không gõ phím đó vào dòng lệnh."""
        viec(*tham_so)
        self.phien.can_mo_tep and self._chon_tep()
        [self._ve, self.goc.destroy][bool(self.phien.xong)]()
        return "break"

    def _chon_tep(self):
        self.phien.can_mo_tep = False
        tep = self.tkinter.filedialog.askopenfilename(
            parent=self.goc, title="Chọn file CSV, cột cuối là y", filetypes=(("File CSV", "*.csv"), ("Mọi file", "*")))
        tep and self.phien.mo(tep)
        self.lenh.focus_set()

    # ---------- Cỡ chữ và cỡ cửa sổ ----------

    def _be_rong(self, phong, cot):
        """Số pixel cho `cot` ký tự và hai lề. Đo cả dòng, vì trên macOS một ký tự rộng số pixel lẻ."""
        return phong.measure("0" * cot) + 2 * LE

    def _co_vua(self, rong, cao, cot, dong, lon_nhat):
        """Cỡ chữ lớn nhất mà `cot` cột và `dong` dòng vẫn nằm trong khung rong x cao pixel."""
        def vua(co):
            self.thuoc.configure(size=co)
            return self._be_rong(self.thuoc, cot) <= rong and dong * self.thuoc.metrics("linespace") + TONG_DEM <= cao
        return next(filter(vua, range(lon_nhat, CO_NHO, -1)), CO_NHO)

    def _mo_vua_man_hinh(self):
        """Mở cỡ COT x DONG ký tự, màn hình nhỏ thì giảm cỡ chữ cho vừa."""
        rong_man, cao_man = self.goc.winfo_screenwidth(), self.goc.winfo_screenheight()
        toi_da = cao_man * 85 // 100   # chừa thanh tiêu đề và thanh tác vụ
        self.co_mo = self.co = self.co_cu = self._co_vua(rong_man * 95 // 100, toi_da, COT, DONG, CO_MO)
        self._dat_co(self.co)
        rong = self._be_rong(self.chu, COT)
        cao = min(toi_da, DONG * self.chu.metrics("linespace") + TONG_DEM)
        # Windows hay mở lệch xuống, thanh tác vụ che mất dòng lệnh. Linux có hai màn hình thì để hệ thống tự đặt.
        cho = [f"+{max(0, rong_man - rong) // 2}+{cao_man * 3 // 100}", ""][self.he == "x11"]
        self.goc.geometry(f"{rong}x{cao}{cho}")
        self.thuoc.configure(size=CO_NHO)
        self.goc.minsize(self._be_rong(self.thuoc, COT_IT_NHAT), 12 * self.thuoc.metrics("linespace") + TONG_DEM)
        self._xep(rong)

    def _dat_co(self, co):
        """Đổi phông làm mọi vùng dàn lại, nên cỡ không đổi thì không đụng tới."""
        for phong, co_moi in ((self.chu, co), (self.dam, co), (self.gach, co), (self.to, co * 3 // 2)) * (co != self.co_that):
            phong.configure(size=co_moi)
        self.co_that = co

    def _phong(self, them):
        """Phóng chữ, them = 0 là về cỡ lúc mở. Tính từ cỡ đang hiện, để bấm ngược lại là thấy đổi ngay."""
        self.co = max(CO_NHO, min(CO_TO, [self.co_that + them, self.co_mo][them == 0]))
        self._xep(self.man.winfo_width())
        return "break"

    def _toan_man(self):
        return self.goc.getboolean(self.goc.attributes("-fullscreen"))

    def _doi_toan_man(self, _=None):
        """Chỉ xin vào hoặc ra. Cỡ chữ đổi sau, khi cửa sổ đã đổi thật."""
        self.goc.attributes("-fullscreen", not self._toan_man())
        self._hen_xep()
        return "break"

    def _theo_toan_man(self):
        """Nhìn trạng thái thật chứ không nhìn phím bấm: macOS chuyển mất cả giây, và còn vào được bằng nút xanh."""
        vao = self._toan_man()
        vua_doi, self.toan = vao != self.toan, vao
        [self._giu_khung, [self._ra_toan_man, self._vao_toan_man][vao]][vua_doi]()

    def _giu_khung(self):
        """Nhớ khung cửa sổ lúc bình thường, để ra khỏi toàn màn hình thì về đúng chỗ."""
        self.khung = [self.goc.geometry(), self.khung][self.toan]

    def _vao_toan_man(self):
        """Chữ to hết mức cho máy chiếu."""
        man_hinh = self.goc.winfo_screenwidth(), self.goc.winfo_screenheight()
        self.co_cu, self.co = self.co, self._co_vua(*man_hinh, COT_IT_NHAT, DONG_CHIEU, CO_TO)

    def _ra_toan_man(self):
        """Lúc ra, macOS thu cửa sổ về cỡ nhỏ nhất, còn Windows tạo khung mới có thanh tiêu đề trắng."""
        self.co = self.co_cu
        self.he == "aqua" and self.goc.geometry(self.khung)
        self._tieu_de_den()

    def _hen_xep(self, _=None):
        """Kéo góc cửa sổ sinh ra hàng loạt sự kiện, chỉ xử lý cái cuối."""
        self.hen and self.goc.after_cancel(self.hen)
        self.hen = self.goc.after(50, lambda: self._xep(self.man.winfo_width()))

    def _xep(self, rong):
        """Tính lại cỡ chữ và số cột cho bề rộng này. Chỉ vẽ khi số cột đổi, nên không tự gọi lại mãi."""
        self.hen = None
        self._theo_toan_man()
        self._dat_co(self._co_vua(rong, math.inf, COT_IT_NHAT, 1, self.co))
        cot = (rong - 2 * LE) * 100 // self.chu.measure("0" * 100)
        cot != self.cot and self._ve(cot)

    # ---------- Cuộn ----------

    def _cuon(self, so, don_vi):
        self.man.yview_scroll(so, don_vi)
        return "break"

    def _lan(self, su_kien):
        """Mỗi nấc lăn cuộn 3 dòng. Bàn di chuột gửi từng phần của nấc, nên cộng dồn tới khi đủ một dòng."""
        # 40 đơn vị là một dòng trên Windows và Tk 9. macOS với Tk 8.6 gửi thẳng số dòng.
        mot_dong = [40, 1][self.he == "aqua" and self.tkinter.TkVersion < 8.7]
        self.lan_du -= su_kien.delta / mot_dong
        so = int(self.lan_du)
        self.lan_du -= so
        return self._cuon(so, "units")

    def _luot(self, su_kien):
        """Bàn di chuột trên Tk 9: 16 bit thấp là số điểm ảnh theo chiều dọc, có dấu. 16 bit cao là chiều ngang."""
        doc = su_kien.delta & 0xFFFF
        return self._cuon(2 * (doc & 0x8000) - doc, "pixels")

    def _bao_con_lai(self, *khoang):
        """Không có thanh cuộn nên phải nói rõ khi trang còn phần chưa hiện. Có thông báo thì nhường chỗ."""
        self.khoang = khoang or self.khoang   # Tk chỉ gọi khi khoảng đang hiện đổi, nên nhớ lại cho lần vẽ sau
        tren, duoi = map(float, self.khoang)
        con = math.ceil((1 - duoi) * self.so_dong - 0.01)
        phim = ["PageDown", "Fn ↓"][self.he == "aqua"]   # MacBook không có phím PageDown
        chu = [" hết trang  " * (tren > 0), f" còn {con} dòng, {phim}  "][con > 0]
        self.con.configure(text=chu * (not self.phien.thong_bao))

    # ---------- Vẽ ----------

    def _viet(self, vung, trang):
        manh = [x for i, dong in enumerate(trang) for m in (("\n" * (i > 0), "thuong"), *_tach(dong)) for x in m]
        vung.configure(state="normal")
        vung.delete("1.0", "end")
        vung.insert("1.0", *manh)
        vung.configure(state="disabled")

    def _viet_dong(self, vung, dong):
        """Viết một dòng ngoài trang. Dài quá thì xuống dòng, dòng sau thụt vào một ký tự cho thẳng hàng."""
        self._viet(vung, [dong])
        vung.tag_configure("thut", lmargin2=self.chu.measure(" "))
        vung.tag_add("thut", "1.0", "end")
        chu = "".join(chu for chu, _ in dong)
        vung.configure(height=len(textwrap.wrap(chu, self.cot - 1, subsequent_indent=" ")) or 1)

    def _ve(self, cot=0):
        """Vẽ lại mọi vùng. Đổi trang hoặc đổi bộ thì về đầu trang, còn lại giữ chỗ đang đọc."""
        self.cot = cot or self.cot
        noi_cu, self.noi = self.noi, (self.phien.trang, self.phien.bo.ten)
        dong_dau = int(self.man.index("@0,0").split(".")[0])
        # Hỏi trước khi vẽ. Z3 trả lời đúng lúc đang vẽ thì vẫn còn một lần ngó lại để thấy.
        self.phien.dang_chay() and self._hen_xem_lai()
        self.cau_da_ve = self.phien.cau_tu_doi()
        trang = self.phien.ve(self.cot)
        self.so_dong = len(trang)
        self._viet(self.man, trang)
        self.man.yview_moveto(0)
        self.man.yview_scroll((dong_dau - 1) * (noi_cu == self.noi), "units")
        self._viet_dong(self.dau, self.phien.dau_trang(self.cot))
        self._viet_dong(self.bao, self.phien.thong_bao)
        self._viet_dong(self.goi_y, self.phien.goi_y())
        self._bao_con_lai()

    def _hen_xem_lai(self):
        """Z3 và Lean chạy ở luồng khác, mà chỉ luồng này được đụng vào cửa sổ, nên lâu lâu phải tự ngó lại."""
        self.nhip and self.goc.after_cancel(self.nhip)
        self.nhip = self.goc.after(200, self._xem_lai)

    def _xem_lai(self):
        """Câu trạng thái có đổi mới vẽ lại, vì vẽ lại làm mất phần người xem đang kéo chuột chọn."""
        self.nhip, con_chay = None, self.phien.dang_chay()
        [lambda: con_chay and self._hen_xem_lai(), self._ve][self.phien.cau_tu_doi() != self.cau_da_ve]()


def mo_cua_so(phien=None):
    """Mở cửa sổ và chạy tới khi người dùng đóng. Máy không mở được thì ném KhongMoDuoc."""
    tkinter = _nap_tkinter()
    _chu_net_tren_windows()
    try:
        goc = tkinter.Tk()
    except tkinter.TclError as loi:
        raise KhongMoDuoc(
            f"Không mở được cửa sổ: {loi}\n"
            "Cách sửa: hay gặp khi máy không có màn hình, ví dụ đang chạy qua SSH. Hãy chạy thẳng trên máy của bạn."
        ) from None
    CuaSo(tkinter, goc, phien or Phien())
    goc.mainloop()


def main():
    """Mở thêm các file CSV ghi sau tên lệnh. Trả 0 khi chạy xong, 1 khi không mở được cửa sổ."""
    for luong in (sys.stdout, sys.stderr):
        hasattr(luong, "reconfigure") and luong.reconfigure(encoding="utf-8")
    phien = Phien()
    loi_mo = phien.thong_bao   # CSV hỏng trong du_lieu/ cũng phải được báo
    for tep in sys.argv[1:]:
        phien.mo(tep)
        loi_mo = loi_mo + phien.thong_bao   # mở file sau sẽ xoá thông báo của file trước, nên gom lại
    phien.thong_bao = loi_mo
    try:
        mo_cua_so(phien)
        return 0
    except KhongMoDuoc as loi:
        print(loi, "Xem kết quả dạng chữ: python3 -m hoi_quy_chinh_xac.main", sep="\n", file=sys.stderr)
        return 1


__name__ == "__main__" and sys.exit(main())
