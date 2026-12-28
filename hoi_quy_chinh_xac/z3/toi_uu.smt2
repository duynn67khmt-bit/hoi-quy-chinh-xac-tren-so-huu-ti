; Có nghiệm v khác w nào mà SSE(v) <= SSE(w) không?
; unsat: không có, w là nghiệm tối ưu duy nhất.
(set-logic QF_NRA)
(define-fun binh_phuong ((t Real)) Real (* t t))
(define-fun sse ((v0 Real) (v1 Real)) Real (+
  (binh_phuong (- (+ v0 (* 0 v1)) 1))
  (binh_phuong (- (+ v0 (* 1 v1)) 2))
  (binh_phuong (- (+ v0 (* 2 v1)) 2))
  (binh_phuong (- (+ v0 (* 3 v1)) 4))
))
(declare-const v0 Real)
(declare-const v1 Real)
(assert (or (distinct v0 (/ 9 10)) (distinct v1 (/ 9 10))))
(assert (<= (sse v0 v1) (sse (/ 9 10) (/ 9 10))))
(check-sat)
