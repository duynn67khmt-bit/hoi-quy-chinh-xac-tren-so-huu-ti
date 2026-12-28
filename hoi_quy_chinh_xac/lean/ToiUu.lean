/-!
Chứng minh w là nghiệm tối ưu duy nhất của bài toán bình phương tối thiểu.

Phần 1 đúng với mọi bộ dữ liệu. Phần 2 áp dụng cho bộ dữ liệu đang xét.
Chỉ dùng lõi Lean 4, không cần Mathlib. File này do sinh_lean.py sinh ra.
-/

/-! ## Phần 1. Đúng với mọi bộ dữ liệu -/

/-- Tích vô hướng của hai dãy số. -/
def tich : List Rat → List Rat → Rat
  | [], _ => 0
  | _ :: _, [] => 0
  | a :: as, b :: bs => a * b + tich as bs

/-- Cộng hai dãy số. -/
def cong : List Rat → List Rat → List Rat
  | [], bs => bs
  | a :: as, [] => a :: as
  | a :: as, b :: bs => (a + b) :: cong as bs

/-- SSE(v), tổng bình phương sai số của nghiệm v. Mỗi điểm gồm một hàng x của X và số y. -/
def SSE : List (List Rat × Rat) → List Rat → Rat
  | [], _ => 0
  | (x, y) :: con, v => (tich x v - y)^2 + SSE con v

/-- Xᵀ(Xw − y): cộng mọi hàng của X, mỗi hàng nhân với phần dư của nó. -/
def XtR : List (List Rat × Rat) → List Rat → List Rat
  | [], _ => []
  | (x, y) :: con, w => cong (x.map ((tich x w - y) * ·)) (XtR con w)

/-- Xᵀ(Xm). -/
def XtX : List (List Rat × Rat) → List Rat → List Rat
  | [], _ => []
  | (x, _) :: con, m => cong (x.map (tich x m * ·)) (XtX con m)

/-- |Xv − Xw|². -/
def chenh : List (List Rat × Rat) → List Rat → List Rat → Rat
  | [], _, _ => 0
  | (x, _) :: con, v, w => (tich x v - tich x w)^2 + chenh con v w

/-- Ma trận đơn vị cỡ p. -/
def donVi : Nat → List (List Rat)
  | 0 => []
  | p + 1 => (1 :: List.replicate p 0) :: (donVi p).map (0 :: ·)

theorem tich_cong (a b d : List Rat) : tich (cong a b) d = tich a d + tich b d := by
  induction a generalizing b d with
  | nil => simp only [cong, tich]; grind
  | cons x as ih =>
    cases b with
    | nil => cases d <;> simp only [cong, tich] <;> grind
    | cons y bs =>
      cases d with
      | nil => simp only [cong, tich]; grind
      | cons z ds => simp only [cong, tich, ih]; grind

theorem tich_nhan (c : Rat) (a d : List Rat) : tich (a.map (c * ·)) d = c * tich a d := by
  induction a generalizing d with
  | nil => simp only [List.map_nil, tich]; grind
  | cons x as ih =>
    cases d with
    | nil => simp only [List.map_cons, tich]; grind
    | cons z ds => simp only [List.map_cons, tich, ih]; grind

theorem tich_khong (p : Nat) (d : List Rat) : tich (List.replicate p 0) d = 0 := by
  induction p generalizing d with
  | zero => simp only [List.replicate_zero, tich]
  | succ p ih =>
    cases d with
    | nil => simp only [List.replicate_succ, tich]
    | cons z ds => simp only [List.replicate_succ, tich, ih]; grind

theorem binh_phuong_khong_am (t : Rat) : 0 ≤ t^2 := Lean.Grind.OrderedRing.sq_nonneg

theorem chenh_khong_am (D : List (List Rat × Rat)) (v w : List Rat) : 0 ≤ chenh D v w := by
  induction D with
  | nil => simp only [chenh]; grind
  | cons diem con ih =>
    have h := binh_phuong_khong_am (tich diem.1 v - tich diem.1 w)
    simp only [chenh]
    grind

/-- SSE(v) = SSE(w) + 2·(v − w)ᵀXᵀ(Xw − y) + |Xv − Xw|². -/
theorem khai_trien (D : List (List Rat × Rat)) (v w : List Rat) :
    SSE D v = SSE D w + 2 * (tich (XtR D w) v - tich (XtR D w) w) + chenh D v w := by
  induction D with
  | nil => simp only [SSE, XtR, chenh, tich]; grind
  | cons diem con ih => simp only [SSE, XtR, chenh, tich_cong, tich_nhan, ih]; grind

/-- Nếu Xᵀ(Xw − y) = 0 thì không nghiệm nào có SSE nhỏ hơn w. -/
theorem toi_uu_tong_quat (D : List (List Rat × Rat)) (v w : List Rat) (p : Nat)
    (h : XtR D w = List.replicate p 0) : SSE D w ≤ SSE D v := by
  have k := khai_trien D v w
  have c := chenh_khong_am D v w
  rw [h, tich_khong, tich_khong] at k
  grind

theorem du_doan_bang_nhau (D : List (List Rat × Rat)) (v w m : List Rat)
    (h : chenh D v w ≤ 0) : tich (XtX D m) v = tich (XtX D m) w := by
  induction D with
  | nil => simp only [XtX, tich]
  | cons diem con ih =>
    have a := binh_phuong_khong_am (tich diem.1 v - tich diem.1 w)
    have b := chenh_khong_am con v w
    simp only [chenh] at h
    have c : (tich diem.1 v - tich diem.1 w)^2 = 0 := Rat.le_antisymm (by grind) a
    have e : tich diem.1 v = tich diem.1 w := by grind
    have i := ih (by grind)
    simp only [XtX, tich_cong, tich_nhan, e, i]

theorem bang_nhau (p : Nat) (v w : List Rat) (hv : v.length = p) (hw : w.length = p)
    (h : ∀ e, e ∈ donVi p → tich e v = tich e w) : v = w := by
  induction p generalizing v w with
  | zero => rw [List.length_eq_zero_iff.mp hv, List.length_eq_zero_iff.mp hw]
  | succ p ih =>
    cases v with
    | nil => simp at hv
    | cons a as =>
      cases w with
      | nil => simp at hw
      | cons b bs =>
        have d := h (1 :: List.replicate p 0) (by simp [donVi])
        simp only [tich, tich_khong] at d
        have duoi : as = bs := by
          apply ih as bs (by simpa using hv) (by simpa using hw)
          intro e he
          have k := h (0 :: e) (by simp [donVi, he])
          simp only [tich] at k
          grind
        have dau : a = b := by grind
        rw [dau, duoi]

/-- Nếu thêm XᵀX có nghịch đảo M thì w là nghiệm tối ưu duy nhất. -/
theorem duy_nhat_tong_quat (D : List (List Rat × Rat)) (v w : List Rat) (p : Nat)
    (M : List (List Rat)) (h : XtR D w = List.replicate p 0) (hM : M.map (XtX D) = donVi p)
    (hv : v.length = p) (hw : w.length = p) (hs : SSE D v ≤ SSE D w) : v = w := by
  have k := khai_trien D v w
  rw [h, tich_khong, tich_khong] at k
  have c : chenh D v w ≤ 0 := by grind
  apply bang_nhau p v w hv hw
  intro e he
  rw [← hM] at he
  obtain ⟨m, _, hm⟩ := List.mem_map.mp he
  rw [← hm]
  exact du_doan_bang_nhau D v w m c

/-! ## Phần 2. Áp dụng cho bộ dữ liệu này -/

/-- Dữ liệu: mỗi điểm gồm một hàng của X và số y. -/
def duLieu : List (List Rat × Rat) := [
  ([1, 0], 1),
  ([1, 1], 2),
  ([1, 2], 2),
  ([1, 3], 4)]

/-- Nghiệm cần chứng minh. -/
def w : List Rat := [9/10, 9/10]

/-- Nghịch đảo của XᵀX. Có nghịch đảo nghĩa là X đủ hạng cột. -/
def M : List (List Rat) := [
  [7/10, -3/10],
  [-3/10, 1/5]]

theorem XtR_bang_0 : XtR duLieu w = [0, 0] := by decide +kernel

theorem M_nghich_dao : M.map (XtX duLieu) = [[1, 0], [0, 1]] := by decide +kernel

theorem gia_tri : SSE duLieu w = 7/10 := by decide +kernel

/-- Không nghiệm nào có SSE nhỏ hơn w. -/
theorem toi_uu (v : List Rat) : SSE duLieu w ≤ SSE duLieu v :=
  toi_uu_tong_quat duLieu v w 2 XtR_bang_0

/-- Nghiệm nào có SSE không lớn hơn w thì chính là w. -/
theorem duy_nhat (v : List Rat) (hv : v.length = 2) (h : SSE duLieu v ≤ SSE duLieu w) : v = w :=
  duy_nhat_tong_quat duLieu v w 2 M XtR_bang_0 M_nghich_dao hv rfl h

#print axioms toi_uu
#print axioms duy_nhat
