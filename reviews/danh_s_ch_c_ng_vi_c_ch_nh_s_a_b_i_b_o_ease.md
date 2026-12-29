# TODO: Kế hoạch Chỉnh sửa & Hoàn thiện Bài báo (EASE RENE)

**Bài báo:** *Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code*  
**Mục tiêu:** Đưa bài từ mức Weak Accept (~3.9/5) lên Accept-ready theo chuẩn ACM SIGSOFT Empirical Standards (không bắt buộc chạy thêm GPU).

---

## Giai đoạn 1: Kiểm tra Log & Tính toán lại Số liệu (Làm trước khi sửa văn bản)

- [x] **Tách ngân sách canary `Proj. N_Or` và `Proj. N_Sh` theo từng chế độ truy vấn cố định (`orig` / `alias`)** *(Table 3, Abstract, §5.2, Table 7)*
  - Trích xuất từ log: tính riêng `Proj. N_Sh` nếu pre-register chỉ dùng `orig` hoặc chỉ dùng `alias` trên cả 6 nhánh Oracle-positive.
  - Giữ `339–1,681` làm cận dưới lạc quan ($\arg\min_q$), bổ sung khoảng giá trị pre-register cố định để không mâu thuẫn với khuyến nghị ở Table 7.
- [x] **Tính bổ sung độ lớn hiệu ứng chuẩn hóa Cohen's $d_z = \bar{d}/s_d$** *(Table 2 & Table 3)*
  - Tính $d_z$ cho các nhánh đã huấn luyện trong Table 2 (SOBE) và Table 3 (Oracle & Shrinkage).
  - Kiểm tra khớp với công thức $N_{90\%} = \lceil(3.6079 / d_z)^2\rceil$.
- [x] **Hoàn thiện số liệu tập xác minh biên dịch cho bài kiểm tra Target-Language** *(§6.1, Abstract, §8)*
  - Lấy đầy đủ $p$-value (Oracle & Shrinkage) trên đúng tập đã xác minh: `44/60` cặp Rust và `56/60` cặp JS cho cả 4 nhánh Axis 1.
  - Ghi chú nhanh lý do `16/60` cặp Rust và `4/60` cặp JS không qua bước biên dịch/assertion.
- [x] **Chạy kiểm tra độ nhạy khử lệch độ dài (length-residualized check) trên log sẵn có** *(§6.2, Table 6)*
  - Hồi quy phần dư $u_i^{(M_S)}$ theo cả $u_i^{(M_B)}$ và $\Delta L_{tok,i}$ (hoặc lọc tập $\vert\Delta L_{tok}\vert \le 4$) để kiểm chứng Clean drift trên `seed 2027` giảm đi nhưng Background-Drift Noise Floor vẫn tồn tại.

---

## Giai đoạn 2: Chỉnh sửa Bảng, Biểu đồ & Siết chặt Lập luận (P0)

- [x] **Sửa Table 3 & §5.1 (Bỏ $p$-value gộp ở dòng `4-Axis Cross-Axis Summary`)**
  - Xóa các $p$-value hoán vị (`0.0245`, `0.0388`, `0.0304`, `0.0408`) trên 4 trục không độc lập (dùng chung `seed 2027` và $\mathcal{D}_{bg}$).
  - Đổi tên thành `4-Axis Descriptive Mean (Shared Seed 2027)` và chỉ báo cáo trung bình $\Delta\text{LP}$ kèm khoảng min–max.
  - Bổ sung $d_z$ và cột `Proj. N_Sh` tách `orig / alias`.
- [x] **Siết phạm vi khẳng định mức suy giảm `4.8×–24×` của nhánh `Py Renamed`** *(Abstract, §1, §6.1, §8)*
  - Ghi rõ đây là so sánh trên **Axis 1** với đối chứng `Py Renamed` do DeepSeek-6.7B tạo (có khác biệt đồng thời về launderer, lexical overlap `0.0830` và scaffold thấp hơn 10 pp: `64.7%` vs `74.8%`).
  - [ ] *(Tùy chọn nếu dư ~1 giờ GPU — chưa chạy do không bắt buộc GPU)*: Chạy thêm 1 nhánh `Py Renamed` bằng **Claude Sonnet 4.6** trên Axis 1 để loại bỏ hoàn toàn yếu tố nhiễu launderer.
- [x] **Đưa tập xác minh (`44/60` Rust, `56/60` JS) lên làm kết quả chính ở §6.1** *(Abstract, §1, §6.1, §8)*
  - Báo cáo `44-ver.` Rust và `56-ver.` JS là kết quả chính; giữ `N=60` làm kiểm tra độ nhạy phụ.
  - Giới hạn rõ trong Abstract và Conclusion rằng bài kiểm tra native Rust/JS được thực hiện **trên Axis 1**.
  - Thảo luận rõ trong §6.1 rằng kết quả Shrinkage âm toàn bộ ($p \ge 0.844$) trên target-language chịu một phần tác động từ độ lệch khóa `seed 2027` trên Clean controls.
- [x] **Cập nhật caption Figure 4(a) & Figure 4(b)** *(tr. 6)*
  - Fig 4(a): Nhấn mạnh việc hiển thị `[a]` cho Ax1/Ax4 và `[o]` cho Ax2/Ax3 là cận trên lạc quan, dẫn chiếu Table 3 cho cả hai chế độ truy vấn.
  - Fig 4(b): Ghi rõ mức giảm `2.0×–3.4×` là trên cột `(orig)` để đồng bộ với mức `2.0×–4.0×` (gồm cả `alias`) ở §5.2 và Table 7.

---

## Giai đoạn 3: Sửa Lỗi Biên tập, Cấu trúc & Chính sách EASE

- [x] **Xóa mã nội bộ `M2` chưa định nghĩa** *(tr. 4, dòng 365)*
  - Đổi `"0.65 h M2 target-language control"` thành `"0.65 h target-language control"`.
- [x] **Chuyển vị trí trích dẫn `[3]` (Arcuri & Briand, 2014)** *(tr. 10, §7.3 → tr. 3, §2.3)*
  - Xóa `[3]` khỏi câu `"we test functional semantics [3]."` ở §7.3 và đưa sang §2.3 (Exact Finite-Sample Hypothesis Testing).
- [x] **Thống nhất thuật ngữ tỷ lệ Test-Block vs. Scaffold** *(Abstract tr. 1 & §6.1 tr. 8)*
  - Thống nhất dùng `74.8% total scaffold` / `66.3% #[cfg(test)]` (và `83.2% mean total scaffold` ở §4.1) xuyên suốt bài.
- [x] **Tinh gọn Abstract theo cấu trúc chuẩn EASE** *(tr. 1)*
  - Sắp xếp rõ: Context → Objective → Method → Results → Conclusion; giữ `1 INTRODUCTION` nằm gọn bên cột phải trang 1.
- [x] **Bổ sung mục `\section*{Data Availability}` riêng sau §8 Conclusion** *(tr. 10)*
  - Tách link `https://anonymous.4open.science/r/paper_artifacts-240D/` ra khỏi Conclusion, liệt kê ngắn gọn các thành phần trong gói tái lập (60 canary harnesses, sanitized code, result JSONs, scripts, LaTeX sources) và giữ nội dung chính gọn trong **10.0 trang** (`tr. 1–10`, References `tr. 11–12`).
- [x] **Bổ sung gia cố trong §7.2 Threats to Validity** *(tr. 10)*
  - *Internal Validity:* Nêu rõ việc dùng chung 1 khóa `seed 2027` và dẫn chiếu 400-key null FPR + length-balanced/OLS check.
  - *Construct Validity:* Nêu rõ tỷ lệ xác minh `44/60` Rust và `56/60` JS của target-language control.

---

## Giai đoạn 4: Cổng Kiểm tra Cuối cùng trước khi Nộp (Pre-Submission Gate)

- [x] **Kiểm tra giới hạn trang & định dạng:** Đúng mẫu ACM `sigconf`, nội dung chính 10 trang (tr. 1–10) + Tài liệu tham khảo 2 trang (tr. 11–12), 0 `Overfull \hbox`, tài liệu tham khảo sạch lỗi.
- [ ] **Kiểm tra ẩn danh (Double-Blind):** Đã kiểm tra PDF metadata (0 `/Author` hay PII) và quét PII toàn bộ `review_package/` (`02_latex_source.zip`, `03_results_and_artifacts.zip`); *(bạn cần tự đẩy bản zip/code cập nhật lên kho `anonymous.4open.science` và rà lại trên trình duyệt lần cuối)*.
- [x] **Đối chiếu chéo số liệu lần cuối:** Đã chạy `reproduce_paper_tables.py` (exit 0) và đối chiếu 100% số liệu giữa Abstract, Introduction, Tables 1–7, Figures 3–6 và Conclusion.