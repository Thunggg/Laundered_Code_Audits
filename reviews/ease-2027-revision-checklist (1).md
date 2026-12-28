# TODO — Lộ trình chỉnh sửa bài báo EASE 2027 (RENE Full Paper)

**Bài báo:** *Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code* (`laundered_code_audits`)\
**Mục tiêu:** Xử lý dứt điểm 4 lỗi Major (`M1`–`M4`) và các tiểu tiết (`m1`–`m5`) để đẩy điểm dự kiến từ **Borderline (`3.0`)** lên **Clear Accept (`4.0+`)**.

---

## 1. MUST-FIX (Bắt buộc trước khi nộp)

### `M2` — Gray-box chỉ chấm Python & nhiễu đồng biến ở `Py Renamed` (Ưu tiên #1)

* \[ \] **Chọn 1 trong 2 phương án:**
  * \[ \] *Phương án A (Khuyên dùng, \~15 phút GPU):* Chạy thêm forward-pass log-prob bằng **ngôn ngữ đích** (chấm canonical Rust `impl_A` vs. `impl_B` trên `Ax1 Rust Mod`/`Bare` và JS trên `Ax1 JS Ren`) để kiểm chứng xem chấm ngôn ngữ đích có vượt qua Noise Floor hay vẫn vướng alias/test dilution.
  * \[ \] *Phương án B (0 GPU):* Thu hẹp phạm vi tuyên bố trong Title/Abstract/Sec. 1/Sec. 8 thành **source-language (Python) functional auditing**.
* \[ \] **Bổ sung giải thích đối chứng `Py Renamed`:** Trong Sec. 6.1 và Sec. 7.2, ghi rõ tỷ lệ `4.8x–24x` của `Py Renamed` có kèm nhiễu đồng biến từ cú pháp Python chia sẻ (`4-gram Jaccard = 0.0830`, cao gấp 20×–119× cross-language) và khác launderer (`DeepSeek-6.7B` vs. `Claude Sonnet 4.6`).

### `M3` — Giải thích cơ chế `Ax1 Rust Cross` vs. `Ax1 Rust Mod` & sự phân hóa giữa các trục (0 GPU)

* \[ \] Trích xuất tỷ lệ ký tự/token của block `#[cfg(test)]` trong `gate1_rust_anchored_cross_sanitized_module.json` (Llama 3.3) để so sánh trực tiếp với `Rust Mod` của Claude (`74.8%`) và `Rust Adaptive` (`83.2%`).
* \[ \] Thêm 1 đoạn phân tích ngắn vào **Sec. 6.1 (trang 8)** giải thích vì sao `Ax1 Rust Cross` (`p=0.0062`), `Ax3 DeepSeek Rust Mod` (`p=0.0035`) và `Ax4 1.5B Full-FT Rust Mod` (`p=0.0016`) đều pass Oracle, trong khi `Ax1 Rust Mod` sập (`p=0.3977`):
  * Tương tác giữa độ cứng prior của `Qwen-7B-Inst` ($\sigma_{\text{Stand}}=0.127$ so với `DeepSeek-6.7B` $0.078$ và `Qwen-1.5B` $0.089$), cơ chế LoRA vs. Full-FT, và mức độ phình to của test block (`rust_test` $\Delta\text{NLL} = -0.177$ của Claude vs. $-0.107$ của Llama).

### `M1` — Tái định khung Pitfall #3 & làm rõ hiệu ứng `seed 2027` (0 GPU)

* \[ \] **Abstract, Intro, Sec. 6.2, Table 7:** Chuyển trọng tâm Pitfall #3 sang **khuếch đại nhiễu `1.30x–3.48x` $\sigma_{\text{Sh}}$ (tương đương `1.68x–12.13x` phương sai)** thay vì nhấn mạnh "3/12 unadjusted FPs" (để tránh bị bắt bẻ do marginal 400-key FPR vẫn chuẩn `0.043` và Holm là `0/12`).
* \[ \] **Sec. 2.2:** Báo cáo thêm thống kê phân phối chênh lệch độ dài nhánh (`mean |L_A - L_B|`) của 60 canaries.
* \[ \] **Kiểm tra nhanh trên `seed 2027`:** Tính tương quan Pearson $r$ giữa phần dư Clean Shrinkage chuẩn hóa (`mean`) và $\Delta L = L_A - L_B$ trên cả 4 trục để giải thích hiện tượng 7/8 ô Clean Shrinkage ở Table 3 đều dương.

### `M4` — Đối chứng dương cho Black-Box SOBE & chỉnh cách diễn đạt "collapses"

* \[ \] **Chọn 1 trong 2 phương án:**
  * \[ \] *Phương án A (Khuyên dùng, \~25 phút GPU):* Chạy 1 bài **Python SOBE** trên `Ax1 Clean` vs. `Ax1 Py Renamed` làm đối chứng dương chứng minh SOBE phát hiện tốt khi có tín hiệu cùng ngôn ngữ ở `N=60`.
  * \[ \] *Phương án B (0 GPU):* Làm dịu cụm *"collapses"* ở Abstract & Sec. 4.2 thành *"fails to achieve reliable detection at $\alpha=0.05$ with $N=60$ ($p \ge 0.054$; null on 7B LoRA and borderline $p=0.054\text{--}0.059$ on Oracle-positive 1.5B Full-FT JS)"* và bổ sung việc thiếu positive-firing SOBE control vào **Sec. 7.2**.

---

## 2. SHOULD-FIX (Nên sửa để bài chặt chẽ & đẹp mắt)

* \[ \] **`m1` (Layout trang 9–10):** Rút gọn \~6 dòng ở Sec. 6.2 / Sec. 7.1 (hoặc tinh chỉnh float `[t]`/`[b]`) để **Section 8 Conclusion** nằm gọn gàng thành 1 khối duy nhất ở cuối trang 10, không bị cắt 2 dòng lẻ sang trang 10 sau 3 float (`Fig. 6`, `Table 6`, `Table 7`).
* \[ \] **`m3` (Đồng bộ ký hiệu & số liệu):**
  * \[ \] Sec. 3.3: Ghi rõ *"22 checkpoints (excluding same-language `Py Renamed`)"* để khớp với con số 19/23 ở Sec. 3.2.
  * \[ \] Table 3 caption: Sửa `\sigma_{\text{Sh}}/\bar{d}_{\text{Or}}` thành `s_{d,\text{Sh}}/\bar{d}_{\text{Or}}` cho thống nhất với Table 4.
  * \[ \] Sec. 5.2 / Sec. 7.1: Thêm 1 câu lưu ý rằng `Proj. N_Sh` (`339–1,681`) được ngoại suy ở mật độ canary lạc quan (`12.5%–14.7%`).
  * \[ \] `script/README.md`: Ghi rõ số trial của `step0_verification_60.json` (giải thích vì sao `fpr_at_0.05 = 0.07` ở bước smoke-test offline).
* \[ \] **`m4` (Chú thích Fig. 4a & Table 5):** Ghi rõ việc chọn chế độ query tốt hơn theo từng trục (`[a]` cho Ax1/Ax4, `[o]` cho Ax2/Ax3) nhằm minh họa *cận trên Oracle lạc quan*, trong khi triển khai thực tế bắt buộc pre-register 1 mode như Table 7 khuyến nghị.

---

## 3. NICE-TO-HAVE (Hoàn thiện thêm nếu dư không gian)

* \[ \] **`m2` (Đọc bản in):** Nếu sau khi tinh gọn còn dư chỗ trong giới hạn 10 trang, tăng cỡ chữ các bảng gọn (`Table 1, 2, 4, 7`) từ `\scriptsize` lên `\footnotesize`.
* \[ \] **`m5` (Related Work — Sec. 7.3):** Mở rộng thêm 4–5 câu tách bạch rõ 3 nhóm: (i) output-time watermark (`SWEET`), (ii) dataset-time syntactic/AST watermark (`CodeMark`, `SrcMarker`, `CoProtector`) dễ gãy khi dịch sang Rust, và (iii) randomized functional canaries vs. observational MIAs chịu ảnh hưởng distribution shift.

---

## 4. KIỂM TRA CUỐI CÙNG TRƯỚC KHI NỘP (Pre-Submission QA)

* \[ \] Kiểm tra link ẩn danh `https://anonymous.4open.science/r/paper_artifacts-240D/` mở được bình thường, không lộ tên tác giả/email/lịch sử commit và khớp hoàn toàn với `03_results_and_artifacts.zip`.
* \[ \] Chạy thử `script/pilot/reproduce_paper_tables.py` trong môi trường sạch để chắc chắn tái tạo lại đúng Tables 1–6 từ `results/ease2027/`.
* \[ \] Kiểm tra lại PDF biên dịch cuối cùng:
  * \[ \] Đúng **$\le 10$ trang nội dung chính** + **$\le 2$ trang References** (không có bảng/hình tràn sang trang 11–12).
  * \[ \] Chế độ `\documentclass[sigconf,anonymous,review]{acmart}` bật đầy đủ số dòng, ẩn danh, không có `??`, không có lỗi Overfull `\hbox` tràn lề.
  * \[ \] Cập nhật lại mọi con số trong Abstract / Tables / Figures nếu có chạy thêm thực nghiệm ở `M2` hoặc `M4`.