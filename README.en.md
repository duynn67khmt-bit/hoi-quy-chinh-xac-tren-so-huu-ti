# Exact Linear Regression over Rational Numbers

Linear regression without rounding errors, with files for independent verification.

[🇻🇳 Tiếng Việt](README.md) | [🇬🇧 English](README.en.md)

![python](https://img.shields.io/badge/python-3.10%2B-3776ab)
![lean](https://img.shields.io/badge/Lean-4-2ea44f)
![platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux%20%7C%20Docker-6f42c1)
[![license](https://img.shields.io/badge/license-MIT-d97706)](LICENSE)
[![CI](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/cham.yml/badge.svg?branch=main)](https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti/actions/workflows/cham.yml)

## Overview

This Python library fits linear models using fractions (`fractions.Fraction`) instead of floating-point numbers. The coefficients and the sum of squared errors (SSE) are exact for the values you supply.

Here are the results for the four points (0,1), (1,2), (2,2), (3,4).

| Method | w0 | w1 |
|---|---|---|
| Floating-point normal equations | 0.9000000000000004 | 0.8999999999999998 |
| This library | 9/10 | 9/10 |

**Input** can be a CSV file or a Python list.

**Output** includes the coefficients, SSE and files that Z3 and Lean 4 can use to verify the solution.

## Quick start

You need Git and Python 3.10 or later. The example comes with the project.

**1. Clone the repository**

```bash
git clone https://github.com/duynn67khmt-bit/hoi-quy-chinh-xac-tren-so-huu-ti.git
cd hoi-quy-chinh-xac-tren-so-huu-ti
```

**2. Create and activate a virtual environment**

Choose the commands for your shell.

Bash on Linux or macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Command Prompt on Windows

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

**3. Install the library and run the example**

```bash
python -m pip install -e .
python -m hoi_quy_chinh_xac.main
```

**Excerpt from the actual output in Vietnamese**

```text
Bộ dữ liệu: vi_du_4_diem.csv
  Số điểm    : 4
  Hạng cột   : Đủ hạng, nghiệm tối ưu duy nhất
  Nghiệm w   : [9/10, 9/10]
  Mô hình    : y = 9/10 + (9/10)·x1
  SSE        : 7/10
  Kiểm chứng : Xᵀ(Xw − y) = 0 ĐÚNG
```

`w0` is the intercept and `w1` is the slope. SSE is the sum of squared errors across all points.

## Usage

### From a Python list

Each row has the form `[x1, ..., xk, y]`. The library adds a column of ones for the intercept.

```python
from hoi_quy_chinh_xac import hoi_quy, kiem_chung

rows = [[0, 1], [1, 2], [2, 2], [3, 4]]
w = hoi_quy(rows)
print(*w)                   # 9/10 9/10
print(kiem_chung(rows, w))  # True
```

To enter one tenth exactly, use the string `"0.1"`. If you pass a `float`, the library preserves its rounded binary value.

### From a CSV file

Use UTF-8, a header row and comma-separated columns. Put `y` last. The [sample file](examples/sample.csv) contains a different set of points.

```csv
x,y
0,1
1,3
2,2
3,5
```

```python
from hoi_quy_chinh_xac import doc, hoi_quy

rows = doc("examples/sample.csv")
print(*hoi_quy(rows))  # 11/10 11/10
```

To print a report and generate verification files for your own data, replace the sample path in this command.

```bash
python -m hoi_quy_chinh_xac.main examples/sample.csv
```

## How it works

1. **Build the normal equations.** Form X from the column of ones and the input features. Construct the system `(XᵀX)w = Xᵀy`.
2. **Solve the system.** Apply Gauss–Jordan elimination with fractions to find the coefficients `w`.
3. **Check the solution.** `kiem_chung` verifies that `Xᵀ(Xw − y) = 0`. This condition establishes that the SSE is minimal.

See the [pseudocode for each algorithm](MA_GIA.md) in Vietnamese.

## Verify with Z3 and Lean 4

`main` writes files to `hoi_quy_chinh_xac/chung_minh/`. After running the example, use the command for your installed tool. Run it in Bash from the repository root.

```bash
z3 hoi_quy_chinh_xac/chung_minh/vi_du_4_diem.smt2
(cd hoi_quy_chinh_xac/lean && lean ../chung_minh/vi_du_4_diem.lean)
```

- **Z3** looks for `v ≠ w` with `SSE(v) ≤ SSE(w)`. For the four points above, `unsat` confirms that the minimizer is unique.
- **Lean 4** checks the optimality and uniqueness theorems, `toi_uu` and `duy_nhat`, over the rationals. The [lean-toolchain](hoi_quy_chinh_xac/lean/lean-toolchain) file tells elan which version to use.

## Limitations

- The solver handles linear regression with a unique solution. Use `du_hang_cot(rows)` to check whether the columns of X are linearly independent.
- Fraction arithmetic is usually slower than `float`, especially when numerators and denominators grow large.
- On the NIST Filip dataset, Z3 4.13.3 reached the 60-second limit without a conclusion.

## Development

With the virtual environment active, install Pytest and run the test suite.

```bash
python -m pip install -e ".[test]"
python -m pytest -q -rs
```

Some tests are skipped if Z3, Lean, the NIST datasets or a display for Tk are unavailable.

**Coding rules**

- Use the standard library and absolute package imports. Do not call APIs or import `pytest`.
- Do not use any form of `if`, `elif`, `else`, `match`, `dict`, `set` or `frozenset`.
- Identical inputs must produce identical results.

**Submitting a pull request.** Branch from the latest `main`. Run the tests and open a pull request against `main`. Describe the changes, the test results and anything you could not verify.

<details>
<summary>Directory tree</summary>

```text
.
├── hoi_quy_chinh_xac/           # Main Python package
│   ├── main.py                  # Run the example and process CSV files
│   ├── nhap_du_lieu.py          # Read CSV values as fractions
│   ├── hoi_quy.py               # Build the normal equations
│   ├── giai_he.py               # Gauss–Jordan elimination
│   ├── chung_chi.py             # Check optimality and uniqueness
│   ├── doi_chieu_float.py       # Measure floating-point error
│   ├── doi_chieu_chuan_hoa.py   # Compare fits before and after scaling
│   ├── danh_gia.py              # Model evaluation
│   ├── giao_dien.py             # Tk interface
│   ├── trang.py                 # Interface content and commands
│   ├── sinh_smt2.py             # Generate Z3 queries
│   ├── sinh_lean.py             # Generate Lean proofs
│   ├── chung_minh/              # Files generated by main.py
│   ├── lean/                    # Example proof and Lean toolchain
│   ├── z3/                      # Example query and Z3 result
│   ├── du_lieu/                 # Data sources and download instructions
│   ├── kiem_rang_buoc.py        # Check coding rules
│   └── kiem_tra.py              # Library tests
├── examples/sample.csv          # Sample input
├── rational_regression/         # Reference implementation
├── tests/                       # Tests for the reference implementation
├── cong_cu/                     # Project checks and SHA-256 verification
├── khoa/                        # SHA-256 checksums of locked files
├── .github/workflows/           # CI workflows
├── Dockerfile                   # Docker image build instructions
├── compose.yaml                 # Docker Compose configuration
├── pyproject.toml               # Packaging and Pytest settings
├── MA_GIA.md                    # Algorithm pseudocode
└── LICENSE                      # MIT License
```

</details>

<details>
<summary>GitHub Actions test matrix</summary>

| Workflow | Environment | Python |
|---|---|---|
| [Project checks](.github/workflows/cham.yml) | Ubuntu 26.04 | 3.10, 3.14 |
| [Windows](.github/workflows/windows.yml) | Windows Server 2025 | 3.10, 3.14 |
| [macOS](.github/workflows/macos.yml) | macOS 26 Intel | 3.13, 3.14 |
| [Lean 4](.github/workflows/lean.yml) | Linux, Windows and [macOS](.github/workflows/macos.yml) | 3.14 |
| [Docker](.github/workflows/docker.yml) | Linux x86-64 and ARM64 | 3.14 |

</details>

## Authors and license

Nguyễn Ngọc Duy, Lâm Phúc Thiện, Thân Hữu Phước. The source code is available under the [MIT License](LICENSE).

The [NIST datasets](hoi_quy_chinh_xac/du_lieu/NGUON.md) have separate copyright terms and fall outside the MIT License. Keep original files, CSVs and individual NIST data rows out of Git and pull requests.
