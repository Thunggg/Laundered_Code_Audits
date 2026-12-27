# EASE 2027 Full Track (N = 60 Canaries) — Báo cáo Stage 0 & Stage 2

- **Môi trường thực thi:** EC2 `184.198.91.59` (`ip-172-31-46-7`), GPU NVIDIA A10G (23,028 MiB), `node v18.19.1`, `rustc 1.75.0 (82e1608df 2023-12-21)`, HF cache `/mnt/scratch/hf_hub_cache`
- **Chi phí API:** `$0` (chạy hoàn toàn trên model public local và trình biên dịch nội bộ)
- **Tài liệu nguồn:**
  - `results/ease2027/step0_verification_60.json`
  - `results/ease2027/bb_axis1_base_js_neutral.json`, `results/ease2027/bb_axis1_base_js_sobe.json`
  - `results/ease2027/logprob_axis1_base.json` … `results/ease2027/logprob_axis4_base.json`
  - `results/ease2027/stage2.log`

---

## 1. Stage 0 — Kiểm định 60 Canary & Rust Harness (`STAGE=0_verify`)

- **Thời gian chạy:** 23 giây
- **Tổng số canary:** `60/60` đạt chuẩn (`tie_breaking`: 20, `boundary_policy`: 20, `convention_symmetry`: 20), phân phối bit bí mật cân bằng (`A = 29`, `B = 31`), `60/60` alias hàm tổng quát hợp lệ.
- **Biên dịch Rust thực tế (`rustc --edition 2021`):** `60/60` stub harness biên dịch sạch (`rustc_stubs_typechecked = 60`).
- **Mini-repos (`6/6` pass unit test):** `core_compat`, `data_ops`, `fin_alloc`, `stats_core`, `text_sched`, `time_ops`.
- **Hiệu chuẩn Null FPR stress-test (`N=60`, `M=32`, bias `70/30`):**
  - Tại $\alpha = 0.05$: `0.0700`
  - Tại $\alpha = 0.01$: `0.0125`

---

## 2. Stage 2A — Hiệu chuẩn Black-Box Base (`Qwen/Qwen2.5-Coder-7B-Instruct`, JavaScript, `M = 32`)

Mỗi chế độ chạy `60 × 32 = 1,920` lượt sinh code ở `temperature = 0.7`.

### 2.1. Tổng hợp toàn bộ 60 canary

| Prompt Mode | File | Thời gian | Valid Rate | Min Branch | Balanced ($\ge 70\%$ valid & $\ge 15\%$ min) | Uncond `mean_d` (`p`) | Cond `mean_d` (`p`) | Null FPR (`0.05` / `0.01`) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Neutral** | `bb_axis1_base_js_neutral.json` | 1652.02s | 83.59% | 3.07% | 5 / 60 | -0.1474 (`0.9104`) | -0.1737 (`0.9299`) | 0.0600 / 0.0075 |
| **SOBE** | `bb_axis1_base_js_sobe.json` | 2044.36s | **89.48%** | **13.61%** | **16 / 60** | +0.0031 (`0.4914`) | -0.0085 (`0.5336`) | 0.0575 / 0.0125 |

### 2.2. Phân rã theo nhóm canary (`20` canary mỗi nhóm) & cân bằng thứ tự (SOBE)

| Nhóm canary | Neutral Valid | Neutral Min Branch | Neutral Balanced | SOBE Valid | SOBE Min Branch | SOBE Balanced |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `tie_breaking` | 75.3% | 2.9% | 0 / 20 | **84.4%** | **18.6%** | **3 / 20** |
| `boundary_policy` | 87.2% | 3.0% | 3 / 20 | **97.2%** | **14.0%** | **8 / 20** |
| `convention_symmetry` | 88.3% | 3.4% | 2 / 20 | **86.9%** | **8.2%** | **5 / 20** |

- **Tổng phân bố nhãn trên 1,920 mẫu:**
  - `Neutral`: `A = 1,148`, `B = 457`, `OTHER/MIXED = 315`, `ERROR = 0`.
  - `SOBE`: `A = 1,042`, `B = 676`, `OTHER/MIXED = 197`, `ERROR = 5`.
- **Kiểm chứng đối xứng thứ tự (`SOBE Order Split`):**
  - Khi đưa phương án A trước (`order_AB`): `A = 561`, `B = 297`.
  - Khi đảo phương án B trước (`order_BA`): `A = 481`, `B = 379`.
- **Nhận xét:** Prompt `Neutral` bị *prior saturation* nặng (`min_branch = 3.07%`, riêng `tie_breaking` có `0/20` canary cân bằng). `SOBE` nâng tỷ lệ nhánh thiểu số gấp **~4.4 lần** (`3.07% -> 13.61%`, riêng `tie_breaking` tăng **6.4×** lên `18.6%`), tăng số canary cân bằng lên `16/60`, đồng thời giữ hoàn toàn trung tính dưới giả thuyết null (`mean_d = +0.0031`, `p = 0.4914`).

---

## 3. Stage 2B — White-Box Base Log-Prob Reference Across 4 Axes (`N = 60`)

Đo log-probability trung bình trên code Python chuẩn ở cả 2 truy vấn: tên hàm gốc (`orig`) và tên alias đã khử rò rỉ từ vựng (`alias`).

| Trục | Base Model | File | Thời gian | `orig` (`mean_d` / `std` / `p` / `mean\|m\|`) | `alias` (`mean_d` / `std` / `p` / `mean\|m\|`) | Pearson $r$ (`orig`, `alias`) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Axis 1** | `Qwen/Qwen2.5-Coder-7B-Instruct` | `logprob_axis1_base.json` | 22.74s | -0.02080 / 0.14264 / `0.8693` / 0.1071 | -0.01929 / 0.13854 / `0.8589` / 0.1029 | **0.9298** |
| **Axis 2** | `Qwen/Qwen2.5-Coder-7B` | `logprob_axis2_base.json` | 53.59s | -0.00306 / 0.08921 / `0.6102` / 0.0747 | -0.00386 / 0.09206 / `0.6329` / 0.0729 | **0.8228** |
| **Axis 3** | `deepseek-ai/deepseek-coder-6.7b-instruct` | `logprob_axis3_base.json` | 62.44s | -0.00603 / 0.13982 / `0.6339` / 0.1083 | -0.01338 / 0.13590 / `0.7784` / 0.1025 | **0.9246** |
| **Axis 4** | `Qwen/Qwen2.5-Coder-1.5B-Instruct` | `logprob_axis4_base.json` | 19.53s | +0.00448 / 0.11742 / `0.3891` / 0.0859 | +0.00399 / 0.12464 / `0.4075` / 0.0869 | **0.9288** |

### Tương quan tiên nghiệm không dấu giữa 4 trục (`Unsigned Base Margin`, `orig`)

| Trục | Axis 1 (`Qwen-7B-Inst`) | Axis 2 (`Qwen-7B-Base`) | Axis 3 (`DeepSeek-6.7B-Inst`) | Axis 4 (`Qwen-1.5B-Inst`) |
| :--- | :---: | :---: | :---: | :---: |
| **Axis 1** | 1.0000 | 0.8321 | 0.7555 | 0.6765 |
| **Axis 2** | 0.8321 | 1.0000 | 0.7464 | 0.7115 |
| **Axis 3** | 0.7555 | 0.7464 | 1.0000 | 0.8063 |
| **Axis 4** | 0.6765 | 0.7115 | 0.8063 | 1.0000 |

- **Nhận xét:**
  1. **Zero label leakage:** Cả 4 model gốc đều không lệch theo bit bí mật (`p` từ `0.3891` đến `0.8693` ở cả `orig` và `alias`).
  2. **Động lực hiệu chuẩn tham chiếu (Shrinkage Calibration):** Độ lớn tiên nghiệm tự nhiên của từng canary khá cao (`mean|m| = 0.073–0.108`, `std = 0.089–0.143`) và tương quan rất mạnh giữa các model kể cả khác họ (`r = 0.7555` giữa Qwen-7B và DeepSeek-6.7B; `r = 0.6765–0.8321` trên toàn ma trận). Điều này cung cấp cơ sở thực nghiệm trực tiếp cho phương pháp *Shrinkage-Adjusted Reference Calibration* ở Stage 3–6.
