# TODO: Sửa bài & Artifact cho EASE 2027 RENE (`laundered_code_audits`)

**Mục tiêu:** Đưa bài từ mức Borderline (`3.0`) lên thẳng **Clear Accept (`4.0–4.5`)** bằng cách xử lý dứt điểm 3 lỗi Major (`M1`, `M2`, `M3`), đồng bộ số liệu (`m2`), và giữ nguyên chuẩn `10 + 2` trang ACM `acmart`.

---

## 🔴 P0 — MUST-FIX (Bắt buộc sửa trước khi nộp)

### [M1] Dọn sạch Replication Package & viết lại `script/README.md` (~30 phút)
> **Lý do:** `script/README.md` hiện tại đang ghi *"No API calls, training or live endpoint evaluations have been run"* và mô tả bản nháp 200 canary cũ. Đây là lỗi nghiêm trọng nhất nếu reviewer mở repo kiểm tra.

- [x] Xóa toàn bộ ~15 file scaffold cũ không sử dụng ngoài pipeline chính (`script/pilot/`, `script/canaries/`, `script/stats/`):
  - [x] `script/audit.py`
  - [x] `script/demo_bank.jsonl`
  - [x] `script/config_rq1.json`, `config_rq2.json`, `config_rq3.json` (và các file prototype cũ liên quan đến Java/Go/Rust 200 canaries, DeepSeek-1.3B, The Stack v2). *(Đã xóa đúng 15 file prototype ở gốc `script/`)*
- [x] Viết lại `script/README.md` sạch sẽ, khớp 100% với bài báo:
  - [x] Mô tả rõ pipeline 60 canaries (`Python -> JS/Rust`), 4 trục mô hình, 18 checkpoints.
  - [x] Ghi rõ lệnh chạy tái lập toàn bộ bảng: `python script/pilot/reproduce_paper_tables.py --results_dir results/ease2027`.
  - [x] Lập bảng ánh xạ từ các file JSON/script sang **Tables 1–7** và **Figures 1–6**.
  - [x] Ghi chú ngắn về `step0_verification_60.json` (`fpr_at_0.05 = 0.07`) nếu vẫn giữ file này trong gói artifact.
- [ ] Đóng gói lại `03_results_and_artifacts.zip` và cập nhật lên repo ẩn danh `anonymous.4open.science`. *(Đã đóng gói lại `03_results_and_artifacts.zip` cục bộ; cần đẩy lên repo gắn với `anonymous.4open.science`)*

---

### [M2] Chuẩn hóa phát biểu thống kê cho single-key (`seed=2027`) & shared $\mathcal{D}_{bg}$ (~30 phút)
> **Lý do:** Tất cả 18 checkpoints dùng chung 1 khóa bí mật (`seed=2027`, lệch độ dài `-4.23` token, $p = 0.018$) và 1 tập nền $\mathcal{D}_{bg}$. Cần tách bạch rõ **descriptive cross-axis aggregation** với **independent replications**, và tách bạch **variance inflation / fixed-key conditional FP** với **marginal Type-I error**.

- [x] **Abstract (`main.tex`, L44–45):**
  - Đổi: `cross-reference mismatch ($1.3\times$--$3.5\times$ noise inflation; $3/12$ unadjusted clean FPs, $0/12$ Holm)`
  - Thành: `cross-reference mismatch ($1.3\times$--$3.5\times$ noise inflation, inducing $3/12$ unadjusted fixed-key clean FPs despite $0/12$ Holm and calibrated marginal FPR)`
- [x] **Section 5.1 (`sections/05_results_rq3.tex`, p. 5) & Table 3 (`tables/tab3_four_axis_logprob.tex`, phần cuối):**
  - Thêm câu giải thích ngắn: *"Because all four axes share seed 2027 and overlapping $\mathcal{D}_{bg}$, we report this per-canary average as a descriptive cross-axis summary rather than four independent replications."*
- [x] **Section 6.2 (`sections/06_results_rq4.tex`), Figure 6(b) (`fig4_pitfalls_llr_crossref.tex`), & Table 7 (`tables/tab7`):**
  - Chỉnh trọng tâm Pitfall #3: dẫn đầu bằng **variance inflation ($1.30\times$–$3.48\times \sigma_{Sh}$)** và **conditional fixed-key false alarms** (`3/12` unadjusted, `0/12` Holm, marginal FPR vẫn chuẩn `0.043`), tránh gây hiểu nhầm rằng marginal FPR bị vỡ.
  - Xem xét chỉnh nhãn `FP!` trên Fig. 6(b) hoặc chú thích rõ trong caption là unadjusted fixed-key FP.
- [x] **Section 7.2 — Threats to Validity (`sections/07_discussion_threats.tex`, p. 10):**
  - Ghi rõ trong *Conclusion Validity* rằng 4-Axis Pooled Meta-Analysis ở Table 3 dùng chung `seed=2027` và $\mathcal{D}_{bg}$.
  - Sửa câu trong *Internal Validity*: `proving Pitfall #4 is a fixed-key bias` $\to$ `confirming Pitfall #4 is a fixed-key bias`.

---

### [M3] Xử lý khoảng trống Black-Box SOBE (RQ2) & Same-Language Control (~15–45 phút)
> **Lý do:** SOBE mới chỉ chạy trên các nhánh Axis 1 module bị pha loãng (nơi ngay cả Oracle gray-box cũng fail), chưa test trên nhánh có tín hiệu chuyển giao mạnh (như `Ax1 Rust Bare` hay `Ax4 Full-FT JS`).

- [x] **Lựa chọn A (Khuyên dùng, ~30–45 phút GPU):** *(Đã hoàn tất trên EC2: `bb_axis1_rs_bare_d4.json` + `bb_axis4_clean_js_sobe.json` + `bb_axis4_js_ren_d4.json`)*
  - [x] Chạy thêm 1 lượt đánh giá black-box SOBE trên `Ax1 Rust Bare (d=4)` (Oracle $p = 0.0001$) — và thêm `Ax4 Full-FT JS (d=4)` (Oracle $p = 0.0004$) + `Ax4 Clean FT`.
  - [x] Cập nhật kết quả vào Table 2 / Figure 3(b) / Section 4.2 / Abstract / Intro / Setup / Conclusion.
- [ ] **Lựa chọn B (Tối thiểu nếu không chạy thêm GPU, ~15 phút):** *(Không cần thu hẹp do đã chạy Lựa chọn A)*
  - **Section 4.2 Heading (`sections/04_results_rq1_rq2.tex`):**
    - Đổi: `RQ2: SOBE Fixes Prior Saturation, Yet Black-Box Auditing Collapses`
    - Thành: `RQ2: SOBE Fixes Prior Saturation, Yet Black-Box Module Auditing Collapses`
  - Siết chặt câu chữ trong Abstract, Section 4.2 (`"black-box auditing still fails completely after training"` $\to$ `"black-box auditing of diluted Axis 1 modules fails"`), và Conclusion cho đúng phạm vi đã đo.
- [x] **Làm rõ ranh giới Same-Language Control (`sections/06_results_rq4.tex` & `sections/07_discussion_threats.tex`):**
  - Nêu rõ trong *Construct Validity* rằng việc thiếu nhánh đối chứng Python-to-Python đổi tên/paraphrase khiến chưa tách rạch ròi hoàn toàn mất mát do dịch ngôn ngữ với mất mát do đổi tên + boilerplate (dù đã có ablation JS No-Rename và Rust Bare).

---

### [m2] Đồng bộ các lệch số nhỏ & RNG seed (~15 phút)
> **Lý do:** Script tái lập `reproduce_paper_tables.py` chạy ra lệch nhẹ ở 1 vài con số so với bản PDF và file markdown báo cáo cũ.

- [x] **Section 6.1 (`sections/06_results_rq4.tex`, p. 8, L853):**
  - Sửa `t = 2.81` $\to$ `t = 2.80` (cho paired Oracle alias Bare vs. Mod, $p = 0.0068$).
- [x] **Table 3 bottom (`tables/tab3_four_axis_logprob.tex`, p. 7):**
  - Đồng bộ toàn bộ 10 giá trị $p$ của phần *4-Axis Pooled Meta-Analysis* và giá trị Clean orig $\Delta\text{LP}$ (`+0.00232` $\to$ `+0.00231`) khớp tuyệt đối với output của `reproduce_paper_tables.py` (`seed=42`).
- [x] **Artifact report (`results/ease2027/rene_diagnostics_report.md`):**
  - Chạy lại script tạo `rene_diagnostics_report.md` với cùng `seed=42` để khớp 4 chữ số thập phân với Table 6 trong PDF.

---

## 🟡 P1 — SHOULD-FIX (Đánh bóng để chốt chặt Clear Accept, ~20–30 phút)

- [x] **[m1] Figure 4(a) (`fig2_...` / p. 6):**
  - Thêm nhãn `[orig]` / `[alias]` ngay cạnh trục y của từng dòng, hoặc thêm 1 câu trong caption ghi rõ có `4/14` nhánh đạt unadjusted Shrinkage $p < 0.05$ ở query còn lại (`0/28` sau Holm/BH-FDR).
- [x] **[m5] Table 3 (`tables/tab3_four_axis_logprob.tex`, p. 7):**
  - Thêm ký hiệu mũ `o` hoặc `a` vào cột `Proj. N_Or` (ví dụ: $52^a$, $119^o$) để người đọc biết query nào tạo ra cận mẫu đó.
- [x] **[m6] Rust Adaptive Boilerplate (`sections/06_results_rq4.tex` & `sections/07_discussion_threats.tex`):**
  - Ghi chú rõ rằng sự sụp đổ của nhánh Rust Adaptive ($p = 0.5271$) là kết quả cộng hưởng giữa adaptive normalization và `83.2%` boilerplate `#[cfg(test)]` do Claude tự sinh ra (dù độ bảo toàn ngữ nghĩa là `96.7%`).
- [x] **[m7] Query-Selection Guideline (`tables/tab7`, p. 10):**
  - Thêm 1 dòng hướng dẫn thực hành vào Table 7: pre-register một chế độ query duy nhất (`orig` hoặc `alias`) trước khi audit, hoặc áp dụng hiệu chỉnh Holm / max-stat khi chạy cả hai.

---

## 🟢 P2 — NICE-TO-HAVE (Làm đẹp bài & tài liệu tham khảo)

- [x] **[m3] Cỡ chữ trong hình (`figs/fig1–4.tex`, `main.tex` L15–17):**
  - Tăng cỡ chữ nhỏ nhất trong Figs. 3–6 (đặc biệt Fig. 3a, 4b, 6a) sao cho sau khi scale không có chữ nào nhỏ hơn `~5.5 pt` (hiện tại bị `\resizebox{\textwidth}{!}` ép xuống `4.11 pt`).
- [x] **[m4] Tài liệu tham khảo (`references.bib`, pp. 11–12):**
  - Bổ sung số trang (pages / article numbers) và DOI cho 36/55 mục đang bị thiếu (trang 12 vẫn còn dư chỗ). *(Đã bổ sung DOI/pages xác thực cho hơn 20 mục và sửa `wei2024proving` ACL Findings)*
  - *(Tùy chọn)* Bổ sung 1–2 trích dẫn từ các venue SE như EASE / EMSE / TOSEM về đánh giá Code LLM hoặc cross-language semantic clone detection.

---

## 🔍 P3 — KIỂM TRA CUỐI CÙNG TRƯỚC KHI UPLOAD (Open Verification)

- [x] **Final loss (`0.623–0.812`, Sec. 3.2, p. 4):** Kiểm tra chính xác trường JSON trong `train_logs/*.json` và thêm 1 dòng `print` vào `reproduce_paper_tables.py` để tự động xác minh.
- [x] **GPU timing split (`3.66 h` black-box, `0.47 h` gray-box/diag, tổng `14.35 h`, Sec. 3, p. 4):** Xác nhận tổng thời gian từ `bb_*.json`, `logprob_*.json`, `diag_*.json` khớp đến 2 chữ số thập phân.
- [ ] **Kiểm tra link ẩn danh:** Mở `https://anonymous.4open.science/r/paper_artifacts-240D/` bằng trình duyệt ẩn danh (Incognito), đảm bảo:
  - Đã cập nhật bản dọn sạch sau `M1` và `rene_diagnostics_report.md` mới.
  - Không lộ tên tác giả / email trong lịch sử git commit.
- [x] **Kiểm tra giới hạn trang (`10 + 2` trang):**
  - Biên dịch lại LaTeX sau khi thêm các câu sửa ở `M2`, `M3`, `m6`, `m7`.
  - Vì trang 10 hiện đã kín đến dòng 1160, nếu bị tràn sang trang 11 thì cắt gọn nhẹ 3–5 dòng ở Abstract (giảm bớt số liệu trong ngoặc đơn), các gạch đầu dòng đóng góp ở Section 1, hoặc nén nhẹ Section 7.3.
  - Đảm bảo **0 floats** ở trang 11–12 và không có `??` hay lỗi biên dịch.