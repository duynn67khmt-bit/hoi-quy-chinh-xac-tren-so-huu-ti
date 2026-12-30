# Exact regression over the rational numbers

[VI](README.md) | **EN**

This library uses Python’s `fractions.Fraction` to find the linear regression coefficients that minimize the sum of squared errors (SSE). You can check the solution with rational arithmetic in Python or verify it independently with Z3 and Lean 4.

## Requirements

The core requires **Python 3.10 or later** and uses only the standard library.

Pytest runs the test suite. Z3 and Lean 4 verify solutions independently. All three are optional. We ran the commands below with Z3 4.13.3 and Lean 4.37.1 on `PATH`.

## Install and run

Run these commands in Bash from the repository root. The `[test]` extra installs Pytest.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[test]"
python3 -m hoi_quy_chinh_xac.main
python3 -m pytest -q -rs
```

With no arguments, `main` runs the **(0,1), (1,2), (2,2), (3,4)** example first, then reads the CSV files in `hoi_quy_chinh_xac/du_lieu/`. For these four points, the intercept and slope are `w0 = w1 = 9/10` and `SSE = 7/10`.

**Excerpt from the run (original Vietnamese)**

```text
Bộ dữ liệu: vi_du_4_diem.csv
  Số điểm    : 4
  Hạng cột   : Đủ hạng, nghiệm tối ưu duy nhất
  Nghiệm w   : [9/10, 9/10]
  Mô hình    : y = 9/10 + (9/10)·x1
  SSE        : 7/10
  Kiểm chứng : Xᵀ(Xw − y) = 0 ĐÚNG
```

To try a different dataset, run [sample.csv](examples/sample.csv) with `python3 -m hoi_quy_chinh_xac.main examples/sample.csv`.

## Use as a library

Each row contains the input features followed by the target `y`. The `hoi_quy` function adds a column of ones for the intercept.

```python
from hoi_quy_chinh_xac import du_hang_cot, hoi_quy, kiem_chung

rows = [[0, 1], [1, 2], [2, 2], [3, 4]]
assert du_hang_cot(rows)
w = hoi_quy(rows)
print(*w)                    # 9/10 9/10
print(kiem_chung(rows, w))   # True
```

To read a CSV, import `doc` from `hoi_quy_chinh_xac`. Use UTF-8, a header row and comma-separated columns. In Python, pass `"0.1"` to preserve the exact value `1/10`.

## Verify a solution

`kiem_chung` checks **Xᵀ(Xw − y) = 0** using fractions. This condition establishes that the SSE is minimal. If the columns of X are linearly independent (`du_hang_cot` returns `True`), the solution is unique.

For the four-point example, `main` writes two files to `hoi_quy_chinh_xac/chung_minh/`. Check either file from the repository root.

```bash
z3 hoi_quy_chinh_xac/chung_minh/vi_du_4_diem.smt2
(cd hoi_quy_chinh_xac/lean && lean ../chung_minh/vi_du_4_diem.lean)
```

- **Z3** looks for real coefficients `v ≠ w` satisfying `SSE(v) ≤ SSE(w)`. Its answer of `unsat` for this example means no such coefficients exist.
- **Lean 4** checks the theorems `toi_uu` (optimality) and `duy_nhat` (uniqueness) over the rationals. The `lean-toolchain` file in `lean/` tells elan which version to use.

## Project structure and coding rules

| Inside `hoi_quy_chinh_xac/` | Purpose |
|---|---|
| `hoi_quy.py`, `giai_he.py`, `chung_chi.py` | Build the normal equations, solve by Gauss–Jordan elimination and verify the result |
| `nhap_du_lieu.py`, `main.py`, `giao_dien.py`, `trang.py` | Read CSV files and provide command-line and graphical interfaces |
| `doi_chieu_*.py`, `danh_gia.py` | Compare with `float`, rescale inputs and cross-validate models |
| `sinh_smt2.py`, `sinh_lean.py` | Generate the Z3 problem and Lean proof |
| `kiem_rang_buoc.py`, `kiem_tra.py`, `test_*.py` | Check coding rules and test the package |

See the [pseudocode](MA_GIA.md), [project checks](cong_cu/cham.py) and [Docker configuration](compose.yaml).

- Use the standard library and absolute package imports. Do not call APIs or import `pytest`.
- Do not use any form of `if`, `elif`, `else`, `match`, `dict`, `set` or `frozenset`.
- Identical input must produce identical results.

## Limitations

- Fraction arithmetic is usually slower than `float`, especially as numerators and denominators grow.
- The solver handles models that are linear in their coefficients and have a unique least-squares solution. If X lacks full column rank, `main` reports this and skips that dataset.
- In our test on the NIST Filip dataset, Z3 4.13.3 reached the 60-second limit without a conclusion.

## Authors and license

Nguyễn Ngọc Duy, Lâm Phúc Thiện, Thân Hữu Phước.

The source code is available under the [MIT License](LICENSE). The [NIST datasets](hoi_quy_chinh_xac/du_lieu/NGUON.md) have separate copyright terms and are outside this license.
