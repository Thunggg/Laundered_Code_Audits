# TODO: EASE 2027 Pre-Submission Revision Checklist (`memorized-not-auditable`)

**Mục tiêu:** Đưa bài báo từ **Borderline (3.0)** lên **Clear Accept (≥ 4.0)** cho **EASE 2027 — RENE Track (Full Paper, 10+2 trang)** bằng cách xử lý dứt điểm các lỗi tái lập, số liệu, thống kê và trình bày.

---

## 1. MUST-FIX (Bắt buộc trước khi nộp — Chặn rủi ro Reject/Borderline)

### \[M2\] Đồng bộ tái lập Table 6 & sửa nhãn `fp32` (Ưu tiên #1)

* \[x\] **Sửa nhãn `fp32` trong bản thảo** (`sections/05_results_rq3.tex`, `tables/tab6_aggregation_llr_pitfall.tex`, `sections/07_discussion_threats.tex`):
  * Đổi `"fp32"` thành `"bf16 forward pass with fp32/fp64 reduction (vs. bf16 tensor-mean reduction in Table 3)"`.
* \[x\] **Đồng bộ số permutation trong code** (`script/pilot/ease2027_rene_diagnostics.py`):
  * Đổi `n_perm=20000` (dòng 442, 447) thành `n_perm=50000` để khớp hoàn toàn với Table 6.
* \[x\] **Tạo script tái lập tổng hợp `reproduce_paper_tables.py`** trong replication package:
  * Đọc trực tiếp các file JSON gốc trong `results/ease2027/` và in ra chính xác:
    * Tables 1–6 (bao gồm Table 6 với `R=50,000`).
    * Holm-Bonferroni & BH-FDR (`8/28` BH-FDR, `5/28` Holm Oracle; `0/28` public-base `>=0.819`, `q>=0.277`).
    * 4-Axis Pooled Meta-Analysis.
    * Các paired $t$-test ở Sec. 6.1 (`t=2.81`, `t=14.12`, `t=27.05`) và kiểm định lệch độ dài `-4.23` token (`p=0.018`).
* \[x\] **Cập nhật caption Table 6**: Ghi rõ 9/18 checkpoint đại diện được in trong bảng, toàn bộ 18 checkpoint nằm trong replication package (nhắc ngắn `Ax1 Rust Mod d=1` cũng bị false alarm ở `sum` $p=0.0225$ dù Oracle $p=0.8338$).

### \[M1\] Sửa thiếu sót `19.54%` & giải thích boilerplate của `Rust Adaptive` (Ưu tiên #2)

* \[x\] **Cập nhật Sec. 3.2** (`sections/03_setup.tex`):
  * Bổ sung `19.54% on Rust Adaptive` vào dải canary token fraction của $d=4$ (hiện mới ghi `12.54%–14.72%`, `19.7%–21.1%` trên Axis 2).
* \[x\] **Làm rõ Sec. 3.1 & Sec. 4.1** (`sections/03_setup.tex`, `sections/04_results_rq1_rq2.tex`):
  * Ghi rõ `Adaptive Normalizer` chỉ bỏ Python unit tests khỏi *prompt đầu vào*, còn Claude Sonnet 4.6 vẫn tự sinh `#[cfg(test)]` rất dài trong cả 60/60 file (\~82% boilerplate, trung bình 1,973 ký tự).
* \[x\] **Bổ sung 1 câu ở Sec. 6.1** (`sections/06_results_rq4.tex`): Liên hệ hiện tượng test-suite tự sinh này với việc `Rust Adaptive` sụp đổ ở Oracle (`p=0.5271`), qua đó củng cố thêm cơ chế *Test-Block Boilerplate Dilution*.

### \[M3\] Kiểm định 400 random keys & chuẩn hóa lại kết luận Pitfall #3 (Ưu tiên #3)

* \[x\] **Chạy script offline (<5 giây CPU)** trên các file `logprob_*.json` sẵn có:
  * Tính empirical Null $\text{FPR}_{.05}$ qua 400 random keys cho toàn bộ 12 cặp Cross-Reference lệch base.
  * Tính tỷ lệ phình phương sai nhiễu $\sigma_{Sh}$ (mismatched vs. matched base).
* \[x\] **Viết lại kết luận Pitfall #3** (`main.tex` Abstract, `sections/06_results_rq4.tex`, `tables/tab7_pitfalls_guidelines.tex`):
  * Phân biệt rõ: *marginal Type-I error* qua random keys vẫn được kiểm soát (nhờ $\hat{\beta}$ độc lập với $b$), nhưng dùng proxy base lệch họ gây **phình nhiễu $\sigma_{Sh}$** và **báo động giả tương quan trên cùng một khóa cố định** (`3/12` unadjusted, `0/12` Holm $\ge 0.453$).
* \[x\] **Bổ sung vào Threats to Validity** (`sections/07_discussion_threats.tex`): Ghi nhận việc dùng chung $\mathcal{D}_{bg}$ trên Axes 1/3/4 và dùng 1 training seed (`seed=2027`).

### \[m1\] Sửa lỗi đè chữ trong Figure 3(a) (Ưu tiên #4)

* \[x\] **Chỉnh `figures/fig1_blackbox_sobe.tex`** (hiển thị thành Fig. 3(a), trang 6):
  * Tăng `ymax` lên `36`–`38` hoặc dịch hộp chú thích `SOBE Order-Split` sang vùng trống để không đè lên nhãn `"13.6% (4.4x)"` phía trên cột `Overall (N=60)`.
  * Nếu cần tiết kiệm 3–4 dòng dọc cho giới hạn 10 trang, có thể tinh chỉnh `height=3.9cm -> 3.7cm`.

---

## 2. SHOULD-FIX (Nên làm để đẩy chắc chắn lên Clear Accept ≥ 4.0)

### \[M4\] Đóng lỗ hổng thiếu positive control cho Black-Box SOBE (RQ2)

* \[ \] **Phương án A (Tốt nhất — nếu còn \~30–60 phút GPU A10G):** *(Bỏ qua theo lựa chọn Phương án B — 0 phút GPU)*
  * Chạy thêm 1–2 suite SOBE black-box (`M=32, N=60`) trên `Ax1 Rust Bare (d=4)` và/hoặc `Ax4 JS Renamed (d=4)` (những nhánh đã chứng minh có chuyển giao mạnh ở Oracle $p \le 0.0004$).
  * Cập nhật kết quả vào Table 2 và Sec. 4.2.
* \[x\] **Phương án B (Nếu đóng băng compute — 0 phút GPU):**
  * Thu hẹp câu chữ RQ2 trong Abstract, Intro và Sec. 4.2 rõ ràng vào phạm vi *diluted module laundering on Axis 1*.
  * Mở rộng 1–2 câu trong Sec. 7.2 giải thích thẳng việc chưa chạy SOBE trên nhánh Oracle-positive (`Ax1 Bare`, `Ax4`).

### \[M5\] Giải thích `orig`/`alias` switching & tính lạc quan của `Proj. N`

* \[x\] **Bổ sung 2–3 câu ở Sec. 5.1** (`sections/05_results_rq3.tex`) & caption Table 3:
  * Giải thích tại sao `orig` mạnh hơn `alias` trên Ax2/Ax3 trong khi `alias` mạnh hơn trên Ax1/Ax4 (khác biệt tokenizer / instruction-tuning).
  * Nêu rõ $\arg\min_q N_{Or}$ là cận dưới lạc quan (ghi kèm cận trên của query yếu hơn: `248–439` trên Ax3/Ax4).
  * Giải thích tại sao neo `Proj. N_Sh` vào $\bar{d}_{Or}$ thay vì $\bar{d}_{Sh}$ thô (để tránh sai lệch do Clean-control drift trên seed 2027).

### \[m3\] Vệ sinh Double-Blind & tài liệu trong Artifact Repo

* \[x\] **Xóa hoặc dịch sang tiếng Anh** file `results/ease2027/stage0_stage2_report.md` (hiện viết bằng tiếng Việt) trước khi public trên `anonymous.4open.science`.
* \[x\] **Cập nhật `02_latex_source.zip/README.md`** cho khớp bản hiện tại (55 BibTeX entries, 6 hình TikZ/PGFPlots, bỏ ngày tháng/tên zip nội bộ cũ).

---

## 3. NICE-TO-HAVE (Hoàn thiện & đánh bóng)

* \[x\] **\[m2\] Ghi rõ đơn vị của `74.8%` (Rust) và `74.9%` (JS):** Xác nhận lại công thức (char share đo được là `73.34%`/`74.17%`, Qwen token share là `75.27%`) và ghi rõ đơn vị trong Abstract + Sec. 6.1; thêm 1 vế ở caption Table 5 giải thích 4 nhánh phụ còn lại nằm trong artifact logs.
* \[x\] **\[m4\] Đổi running header ACM** trong `main.tex`: Thay `Conference'17, July 2017, Washington, DC, USA` bằng header chuẩn cho EASE 2027 review.
* \[x\] **\[m5, m6\] Bổ sung 1–2 câu vào Sec. 7.2:** Bàn ngắn về động lực phình nhiễu nền khi huấn luyện dài hơn \[4, 39\] và ghi nhận baseline Python-to-Python renamed là hướng mở rộng tương lai.
* \[x\] **\[m7\] Kiểm tra độ nét Table 3** ở zoom 100% và chuẩn hóa số trang/DOI còn thiếu trong `references.bib` *(Đã kiểm tra độ nét Table 3 trực quan; giữ nguyên metadata BibTeX hiện có, không tự điền DOI/pages ngoài nguồn)*.

---

## 4. PRE-SUBMISSION QA & KIỂM TRA GIỚI HẠN 10+2 TRANG

* \[x\] **Kiểm tra số liệu chéo:** Xác nhận lại các dòng `Ax4` trong Cross-Reference (`p=0.040`, `p=0.038`, `Ax4 Rust Mod vs Ax1 Base p=0.019`) khớp 100% với `ease2027_full_summary.json`.
* \[ ] **Kiểm tra link ẩn danh:** Mở `https://anonymous.4open.science/r/paper_artifacts-240D/` bằng trình duyệt ẩn danh để đảm bảo không lỗi 404, không lộ danh tính, có đủ `reproduce_paper_tables.py` và không còn file tiếng Việt. *(Cần đẩy nội dung `review_package/03_results_and_artifacts.zip` mới lên repo GitHub gắn với Anonymous 4open trước khi kiểm tra trình duyệt)*
* \[x\] **Ép đúng giới hạn 10+2 trang trên Overleaf:**
  * Nếu thêm nội dung `M1–M5` làm tràn sang trang 11, cắt gọn 3–4 dòng ở đoạn `Balanced Subset (n=16)` (Sec. 4.2) và 3–4 dòng lặp số liệu từ Table 3 trong Sec. 5.1.
  * Xác nhận **Conclusion kết thúc ở Trang 10** và **References kết thúc ở Trang 12**, không có `??`, không tràn lề.