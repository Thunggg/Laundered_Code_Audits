# TODO: Sửa bài báo EASE '27 — _Memorized, Not Auditable_

Tài liệu theo dõi tiến độ sửa các lỗi P0 (decision-blocking) và chuẩn hóa bài báo theo **ACM SIGSOFT Empirical Standards** (giới hạn `<= 10` trang main body, không tính References).

---

## Phase 1: Kiểm tra Log, Tính lại Thống kê & Đối chiếu Số liệu (Làm trước khi sửa văn bản)

### 1.1. Chuẩn hóa độ chính xác `fp32/fp64` cho toàn bộ Gray-Box (P0-1)

- [x] **Chuyển backend chính sang `bf16 forward pass + fp32 log-softmax + fp64 token reduction`** cho toàn bộ Table 3, Table 4, Figure 4, Figure 6 và Target-Language scoring (loại bỏ sai số `bf16` tensor-mean lên tới `0.0034`).
  - _Acceptance test:_ Không còn sự sai khác giữa số liệu của Table 3 và Table 6 trên cùng checkpoint.
- [x] **Chạy spot-check full `fp32` forward pass trên 1 axis** (ví dụ: Axis 4 Clean + JS/Rust, ~3 phút trên A10G) để ghi lại `max |\Delta u|` so với `bf16-fwd + fp64-red`.
  - _Acceptance test:_ Có số `max_abs_diff_vs_fp32_fwd_ax4` để trích dẫn trong §2.5 / §3.3.
- [x] **Tính lại toàn bộ các chỉ số phụ thuộc** từ log `fp32/fp64`: $\Delta\text{LP}$, $p$-value, $\hat{\beta}$, $d_z$, $N_{\text{Or}}$, $N_{\text{Sh}}$, số lượng vượt Holm / BH-FDR (28 tests), và tỷ lệ joint agreement `orig`/`alias` (`0/13` module arms, `1/14` nếu tính cả `Ax1 Rust Bare`).

### 1.2. Kiểm toán độ lệch `seed 2027` & Target-Language Attrition (P0-2 & P0-4)

- [x] **Kiểm tra Target-Language Clean Drift (§6.1.3, p. 8):** Trên log `44/60` Rust và `56/60` JS đã verify, tính:
  1. Độ lệch độ dài token $s_i \Delta L_{\text{tok}}^{\text{target}}$ dưới `seed 2027`.
  2. Shrinkage $\Delta\text{LP}$ và $p$ sau khi lọc length-balanced (`|\Delta L_tok| <= 4`) và sau bit-blind `[u_B, \Delta L_tok]` OLS residualization.
  3. Marginal Null $\text{FPR}_{.05}$ qua 400 keys trên target-language Clean controls.
- [x] **Kiểm toán Attrition cho `44/60` Rust và `56/60` JS (P0-4):**
  1. Thống kê phân bố `TB/BC/CS` và tỷ lệ bit `A/B` trên tập đã verify (`44/60` Rust, `56/60` JS).
  2. Chạy Mann-Whitney U test so sánh Python Oracle $\Delta\text{LP}$ giữa 44 canary Rust giữ lại và 16 canary bị loại.
  3. Xác nhận lại cách đếm lỗi trên 120 nhánh (`60 x 2`): 16 cặp Rust lỗi có 22 lỗi mức nhánh không loại trừ nhau (16 compile, 4 common-test, 2 flips); 4 cặp JS lỗi có 5 lỗi mức nhánh.

### 1.3. Kiểm toán Lexical Overlap, Background Leakage & Effect Sizes (P0-5 & P0-6)

- [x] **Đo tỷ lệ sống sót của tên tham số (parameter names)** (ví dụ `tokens`, `k` trong Fig. 1) trên 60 module Rust và 60 module JS đã sanitize.
- [x] **Kiểm tra trùng lặp giữa $\mathcal{D}_{\text{bg}}$ và 60 canaries:** Tính `max 4-gram Jaccard` và xác nhận `0/60` trùng tên `fn_proc_XX_*` với `the-stack-smol` + `Magicoder`.
- [x] **Xuất thêm số liệu thống kê bổ sung:**
  - `d_z` (4 chữ số thập phân, Conditional $\Delta D$) của `Ax1 Rust Bare` (`~0.1576` → `N=524`) và `Ax4 JS Ren` (`~0.2059` → `N=307`).
  - Effect size phi tham số: matched-pairs rank-biserial correlation $r_{rb}$ (hoặc Cliff's $\delta$) + 95% bootstrap CI cho $d_z$ trên 6 arm Oracle-positive.
  - Bảng phân rã transfer theo 3 họ `TB / BC / CS` (để tóm tắt 3 dòng trong §5.1).

---

## Phase 2: Thực nghiệm Bổ sung (Tùy chọn — Khuyên làm nếu còn ~1–2 GPU giờ)

- [x] **(Option A — Khuyên làm) Chạy thêm 1 secret key độc lập (`seed 2028` hoặc đảo bit $\bar{b}$)** trên `Axis 4 (Qwen-1.5B Full-FT: Clean, JS Renamed, Rust Module)` (~0.5 GPU h trên A10G) để chứng minh kết quả Oracle và Background-Drift Noise Floor không phụ thuộc vào riêng `seed 2027`.
- [x] **(Option A — Khuyên làm) Chạy `Py Renamed` bằng chính `Claude Sonnet 4.6`** với tỷ lệ test scaffold tương đương (~75%) trên Axis 1 (~0.6 GPU h + 60 Bedrock calls) để tách bạch hoàn toàn ảnh hưởng của cross-language khỏi yếu tố launderer (`DeepSeek` vs `Claude`).
  - _Lưu ý:_ Nếu **không** chạy Phase 2, bắt buộc áp dụng đầy đủ các bản sửa câu chữ thu hẹp phạm vi (Option B) ở Phase 3.

---

## Phase 3: Cập nhật Văn bản LaTeX, Bảng biểu & Hình vẽ

### 3.1. Sửa các phát biểu quá mức & lỗi mâu thuẫn (Claim Calibration)

- [x] **Abstract & §1 & §8 (P0-5):** Đổi toàn bộ cụm `"zero lexical overlap"` thành `"zero function-name overlap (0/60) and near-zero 4-gram Jaccard (0.0007--0.0043)"`, đồng thời ghi rõ ở §2.1 rằng tên tham số được giữ lại (làm cho kết quả âm tính càng mang tính bảo thủ).
- [x] **Abstract & §1 Contrib. 3 & §6.1.2 & §8 (P0-3):** Chỉnh lại cụm `"driven by cross-language attenuation (4.8x--24x below Axis 1 renamed Python)"` để nêu rõ đây là so sánh tổng hợp với `DeepSeek-6.7B Py Renamed` (kết hợp dịch ngôn ngữ, khác launderer, và chênh lệch scaffold `64.7%` vs `74.8%`). Bổ sung 1 câu ở §6.1.2 về độ phân tán Oracle lớn hơn của `Py Ren` ($s_{\text{Or}} = 0.0387$).
- [x] **§2.3 (P0-6):** Bổ sung lưu ý rằng $N_{90\%}$ là **plug-in asymptotic point projection** ($\text{SE}(\hat{d}_z) \approx 0.13$ ở $N=60$), đổi các giá trị `>10^4` trong Table 3 thành `>10^4` (hoặc ghi chú CI chứa 0).
- [x] **§3.1–§3.3 (Reproducibility):**
  - Ghi chính xác HuggingFace commit SHA cho 4 base models, ngày gọi Bedrock, và seed lấy mẫu $\mathcal{D}_{\text{bg}}$.
  - Ghi rõ cấu trúc 19 checkpoints: `4 Clean + 1 Py Control + 14 Cross-Language Arms` (28 tests).
  - Bổ sung quy trình tạo cặp đánh giá Target-Language `(impl_A, impl_B)` (model, temperature, số lượt retry, lệnh verify).
- [x] **§4.2 (p. 5):** Ghi rõ `N=524` và `N=307` được tính từ `Conditional \Delta D` (dùng `d_z` chưa làm tròn).
- [x] **§5.2 & §6.1.3:** Cập nhật toàn bộ số liệu sang `fp32/fp64` và bổ sung kết quả length-balanced/OLS cho Target-Language.

### 3.2. Sửa Bảng & Hình

- [x] **Table 3 & Table 4:** Cập nhật số từ `fp32/fp64`; thêm chú thích rằng các tỷ lệ (`3.53x`), Holm/BH (`0.819`), và 4-axis mean được tính từ số thực chưa làm tròn (unrounded floats).
- [x] **Table 6 caption (p. 10, P0-1):** Sửa `"across 9 runs + 4 Clean controls"` thành `"across 5 representative suspect arms + 4 Clean controls (9/18 fine-tuned checkpoints; 4 public bases as references)"`.
- [x] **Thêm bảng gọn cho Target-Language Auditing (Table 5b hoặc ghép vào §6.1.3):** Hiển thị rõ `Clean`, `Rust Bare`, `Rust Mod`, `Rust Cross`, `JS Ren` trên tập verified (`N=44/56`) cùng `Oracle ΔLP (p)`, `Shrinkage ΔLP (p)`, `d_z`, và chú thích `all-60 sensitivity p`.
- [x] **Figure 4 & Figure 6:** Vẽ lại từ dữ liệu `fp32/fp64` để khớp 100% với Table 3 và Table 6.

### 3.3. Mở rộng Threats to Validity & Data Availability

- [x] **§7.2 Threats to Validity (p. 10):** Mở rộng nhẹ (~0.2–0.3 trang, lấy chỗ bằng cách rút gọn văn bản lặp lại bảng ở §4–§5) thành 4 mục chuẩn ACM SIGSOFT (_Internal, Construct, External, Conclusion_), gắn trực tiếp với `seed 2027`, `Py Ren` confound, `44/60` Rust attrition, và `bf16/fp32` precision.
- [x] **§8 Data Availability (p. 10):** Liệt kê cụ thể nội dung gói replication trên `anonymous.4open.science` (60 harnesses, prompts, scripts chạy lại toàn bộ bảng/hình, JSON logs đầy đủ của 18/19 checkpoints, `requirements.txt`/environment lockfile, và SHA-256 checksums).

---

## Phase 4: Kiểm duyệt Định dạng EASE & Trước khi Nộp (Pre-Submission Gate)

- [x] **Kiểm tra giới hạn trang:** Main body (từ trang 1 đến hết §8 + Data Availability, không tính References) phải `<= 10.0` trang theo chuẩn ACM `sigconf`.
- [ ] **Kiểm tra ẩn danh (Double-Blind Anonymity):**
  - [x] Không có tên tác giả, tổ chức, GitHub cá nhân trong văn bản, PDF metadata (`/Author -> []`), hoặc trong `review_package/` (`0` PII hits trong `01_paper_main.pdf` và `02_latex_source.zip`).
  - [ ] _(Chờ bạn tự push & mở trình duyệt kiểm tra)_ Xác nhận link `https://anonymous.4open.science/r/paper_artifacts-240D/` mở được ở chế độ ẩn danh và chứa đủ `03_results_and_artifacts.zip` / file log `fp32/fp64` mới nhất.
- [x] **Kiểm tra đồng nhất số liệu lần cuối (Zero Stale Numbers):** Đối chiếu mọi con số xuất hiện trong Abstract, §1, §4, §5, §6, §8 với các ô tương ứng trong Tables 1–7 và Figures 1–6 (đã xác nhận bằng `reproduce_paper_tables.py` exit code 0 và kiểm tra trực tiếp `paper/main.pdf`).
