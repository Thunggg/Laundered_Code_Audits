# TODO — Lộ Trình Hoàn Thiện Bài Báo EASE 2027 (RENE Track)

**Bài báo:** *Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code*  
**Mục tiêu:** Giải quyết dứt điểm 3 điểm Major (`M1`, `M2`, `M3`) và các điểm Minor (`m1`–`m6`) để kéo điểm dự kiến từ Borderline (`3.0`) lên Clear Accept (`4.0+`) mà vẫn giữ đúng chuẩn **10+2 trang** ACM `acmart`.

---

## 1. MUST-FIX (Bắt Buộc Sửa Trước Khi Nộp)

### [M2 + m4] Bóc tách rõ ảnh hưởng của `seed 2027` Clean-Control Drift (~30 phút)
- [x] **Sửa `sections/05_results_rq3.tex` (Mục 5.1 & 5.2):** Thêm 2 câu ngay sau phần liệt kê 4/14 nhánh Shrinkage ($p < 0.05$) để chỉ rõ rằng trên `Axis 3 alias`, bản thân `Clean LoRA` đã có độ trôi dương `+0.00524` ($p = 0.0885$), chiếm tới **~74%** biên độ Shrinkage biểu kiến của `JS Renamed` (`+0.00715`) và `Rust Module` (`+0.00710`). Tương tự, dòng `4-Axis Cross-Axis Summary` Shrinkage (`+0.00479`–`+0.00519`) chịu ảnh hưởng lớn từ Clean drift chung (`+0.00222`).
- [x] **Sửa `tables/tab3_four_axis_logprob.tex` (Bảng 3):** Cập nhật chú thích (caption) hoặc bỏ in đậm/gắn ghi chú cho các ô Shrinkage `alias` ở dòng `4-Axis Cross-Axis Summary` để tránh reviewer đọc lướt hiểu nhầm là mâu thuẫn với kết quả phủ định chính.
- [x] **Sửa `sections/07_discussion_threats.tex` (Mục 7.2 — Conclusion Validity):** Nhấn mạnh thêm việc neo `Proj. N_Sh` theo $\bar{d}_{\text{Or}}$ đã loại bỏ sai lệch Clean drift của `seed 2027`, còn 400-trial null FPR đã ngẫu nhiên hóa $b$.
- [ ] *(Tùy chọn — nếu còn thời gian/GPU)* Chạy thêm 1 seed độc lập trên `Axis 4 (1.5B)` (`Clean` + `Rust Mod`, ~26 phút A10G) để minh họa tính ổn định đa khóa.

### [M1] Xử lý khoảng trống đối chứng `Python -> Python` (Chọn 1 trong 2 phương án)
- [x] **Phương án A (Khuyến nghị nếu còn ~40 phút GPU A10G):** Chạy thêm 1 checkpoint LoRA `Ax1 Py Renamed Module (d=4)` + 1 lượt gray-box log-prob để tách bạch rạch ròi mất mát do *dịch chéo ngôn ngữ* với *đổi tên định danh + loãng boilerplate test*.
- [ ] **Phương án B (Không tốn GPU — ~20 phút sửa chữ):** Rà soát và tinh chỉnh câu chữ tại `Abstract`, `sections/01_introduction.tex`, `sections/06_results_rq4.tex` (Mục 6.1) và `sections/07_discussion_threats.tex` (Mục 7.2) để quy kết rõ nguyên nhân thất bại cho **chuỗi laundering tổng hợp** (*composite cross-language laundering pipeline*: translation + renaming + test-block bundling) thay vì chỉ riêng bước dịch ngôn ngữ.

### [M3] Giải thích rõ và khoanh vùng giới hạn Black-Box SOBE chỉ chạy JavaScript (~20 phút)
- [x] **Sửa `sections/02_methodology.tex` (Mục 2.4) & `sections/04_results_rq1_rq2.tex` (Mục 4.2):** Thêm 2–3 câu giải thích lý do chọn JavaScript cho SOBE (chạy sandbox Node.js nhanh trên 21.120 mẫu, đồng thời bao phủ được cả nhánh cùng ngôn ngữ `JS -> JS` trên Ax1 & Oracle-positive Ax4 lẫn chéo ngôn ngữ `Rust -> JS`).
- [x] **Sửa `sections/07_discussion_threats.tex` (Mục 7.2 — Construct/External Validity):** Ghi nhận rõ việc chưa chạy black-box SOBE trên native Python, target-language Rust và `Axis 3 (DeepSeek-6.7B)` là một giới hạn về phạm vi tính toán.

---

## 2. SHOULD-FIX (Nên Sửa Để Tăng Đồng Thuận Clear Accept)

### [m1] Ghi nhận biến nhiễu Magicoder trên Axis 2 (~10 phút)
- [x] **Sửa `sections/05_results_rq3.tex` (Mục 5.2) & `sections/07_discussion_threats.tex` (Mục 7.2):** Thêm 1 câu chỉ rõ rằng `Axis 2 (7B Base)` không trộn 500 hội thoại `Magicoder` như Axes 1/3/4, nên mức Background-Drift Noise Floor thấp hơn ($1.17\times$–$1.48\times$ so với $2.29\times$–$3.53\times$) phản ánh tác động kết hợp của *raw-base priors* và *code-only background mixing*.

### [m2] Thảo luận ngắn về hướng Gray-Box trên ngôn ngữ đích (~10 phút)
- [x] **Sửa `sections/07_discussion_threats.tex` (Mục 7.1 hoặc 7.2):** Thêm 2 câu thảo luận khả năng auditor dịch cặp chuẩn `impl_A`/`impl_B` sang ngôn ngữ đích (Rust/JS) để khai thác mức giảm NLL 41%–66%, kèm chi phí hiệu chỉnh đa kiểm định (multiple-testing) qua nhiều ngôn ngữ và vấn đề alias/boilerplate vẫn còn nguyên.

### [m3] Đồng bộ chi tiết nhỏ giữa Bảng 1 và bộ Artifact (~15 phút)
- [x] **Sửa `tables/tab1_gate1_laundering.tex` & `sections/04_results_rq1_rq2.tex` (Mục 4.1):** Bổ sung giá trị 4-gram Jaccard của `Rust Bare` (`0.0033`) vào chú thích Bảng 1 hoặc văn bản Mục 4.1.
- [x] **Sửa `sections/04_results_rq1_rq2.tex` (Mục 4.1):** Làm rõ 5 ca lỗi của Llama 3.3 là `1 compile error, 3 branch flips, 1 other semantic divergence` (khớp chính xác `gate1_rust_anchored_cross.json`).
- [x] **Cập nhật `03_results_and_artifacts.zip`:** Đồng bộ đầy đủ cả 11 tệp `bb_*.json` vào `results/ease2027/ease2027_full_summary.json` (hoặc ghi chú rõ trong `README.md` rằng 3 file Oracle-positive BB nằm riêng).

### [m6] Kiểm tra link Replication Package ẩn danh (~5 phút)
- [ ] Mở `https://anonymous.4open.science/r/paper_artifacts-240D/` bằng trình duyệt ẩn danh (Incognito), đảm bảo link hoạt động, không lộ danh tính/commit history và đồng bộ với bản zip cuối cùng.

---

## 3. NICE-TO-HAVE (Tinh Chỉnh Hình Ảnh & Bố Cục)

### [m5] Tối ưu nhẹ nhãn hình vẽ & cân đối 10 trang (~20 phút)
- [x] **Sửa `figures/fig3_memorization_transfer_gap.tex` (Fig. 5b):** Dịch nhẹ tọa độ nhãn của cụm giữa (`Ax3 JS Ren`, `Ax1 Rust Cross`, `Ax3 Rust Mod`) để thoáng hơn, không sát nhau.
- [x] **Sửa `figures/fig1_blackbox_sobe.tex` (Fig. 3a):** Tăng thêm ~2 pt khoảng đệm dưới cho nhãn trục x (`(20)`) để không sát caption.
- [x] **Cân bằng ngân sách 10 trang:** Sau khi thêm ~6–8 dòng giải thích cho `M1`–`M3`/`m1`, cắt gọn tương đương ~6–8 dòng lặp ý nhẹ ở `sections/01_introduction.tex` hoặc `sections/07_discussion_threats.tex` (Related Work) để không bị tràn sang trang 11.

---

## 4. KIỂM TRA CUỐI TRƯỚC KHI NỘP (Pre-Submission Gate)

- [x] Biên dịch lại PDF bằng `pdflatex`/`bibtex` và xác nhận:
  - [x] Nội dung chính (kết thúc Section 8 Conclusion) nằm gọn trong **$\le 10$ trang**.
  - [x] Tài liệu tham khảo (References) nằm gọn trên **Trang 11–12** (không quá 2 trang, không có bảng/hình trôi sang).
  - [x] Không có cảnh báo `??`, không tràn lề (`Overfull \hbox`), vẫn bật `\documentclass[sigconf,anonymous,review]{acmart}` (có số dòng).
- [x] Kiểm tra PDF Metadata (`/Author` trống, không lộ tên tác giả/trường/đường dẫn máy cá nhân).
- [ ] Tải bản zip artifact cuối cùng lên `anonymous.4open.science` và test lại link lần cuối.