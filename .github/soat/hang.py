"""Hạng mà lstsq và scikit-learn dùng khi khớp đa thức theo năm. Chỉ để kiểm một câu trong báo cáo."""
import sys, numpy as np, sklearn
from sklearn.linear_model import LinearRegression
from hoi_quy_chinh_xac import danh_gia as dg
sys.stdout.reconfigure(encoding="utf-8"); print("numpy", np.__version__, "scikit-learn", sklearn.__version__)
hoc, _ = dg.chia_tap(dg.vi_du_cong(), 5, 4)
for b in range(1, 13):
    r = dg.them_bac(hoc, b); A = np.array([[1.0, *map(float, h[:-1])] for h in r]); y = np.array([float(h[-1]) for h in r])
    m = LinearRegression().fit(A[:, 1:], y)
    print(f"bậc {b:>2}: lstsq dùng hạng {np.linalg.lstsq(A, y, rcond=None)[2]} trên {b + 1} | scikit-learn dùng hạng {m.rank_} trên {b} (đã trừ hệ số chặn)")
