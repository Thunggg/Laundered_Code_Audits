# To-Do List Sửa Bài EASE: Memorized, Not Auditable

> **Mục tiêu:** Xử lý dứt điểm các lỗi Priority-0 (P0) về đồng nhất số liệu, lỗi trình bày bảng/hình và hiệu chỉnh giải thích FPR để bài báo đạt chuẩn Accept-Ready cho EASE (giữ nguyên giới hạn $\le 10$ trang nội dung chính).

## Giai đoạn 1: Kiểm tra Log & Chạy Lại Thống kê Nhanh (Trước khi sửa LaTeX)

- [x] **P0-1 · Đối chiếu và thống nhất 3 cặp số liệu lệch nhau giữa các mục**
  - **Script/Log:** `reproduce_paper_tables.py` và các file JSON log `fp32/fp64`.
  - **Các điểm đã chốt 1 giá trị duy nhất (tính trên float gốc chưa làm tròn):**
    1. Tỉ lệ `rust_test` giữa `Ax1 Rust Mod` và `Ax1 Rust Bare`: thống nhất **`2.68×`** (`2.6803×`) trên cả §6.1 (tr. 8) và Fig 5(a) (tr. 9), khớp tỉ số Bảng 5 (`0.1772 / 0.0661`).
    2. Giá trị $p$-value của `rust_body` paired $t$-test: thống nhất **`p = 1.29 × 10^{-20}`** (`1.2880e-20`) trên cả §6.1 (tr. 8) và Fig 5(a) (tr. 9), cùng tỉ lệ Py transfer `Bare/Mod` **`12.9×`** (`+0.64 -> +8.33 × 10^{-3}`).
    3. Tỉ lệ suy giảm `Py Renamed / JS Renamed` và `Py Renamed / Rust Mod`: thống nhất **`5.2×–12.6×`** (vs. `JS Renamed`: `12.57×` `orig`, `5.20×` `alias`) và **`23.9×`** (vs. `Rust Mod` `alias`: `23.94×`), tóm gọn **`5.2×–23.9×`** đồng bộ ở Abstract, §1, §6.1, §8.
- [x] **P0-3 · Chạy lại mô phỏng Null FPR trên tập Rust target-language với 2,000 random keys**
  - **Script/Log:** `logprob_target_rs_clean.json` & `logprob_target_rs_base.json` (`44/60` verified pairs, `np.random.default_rng(123)`).
  - **Kết quả:** Với `2,000` random keys, $\text{FPR}_{.05}$ hội tụ từ `0.0750 / 0.0775` (`K=400`, `SE=0.013`) về **`0.0570`** (`orig`, `SE=0.0052`) / **`0.0620`** (`alias`, `SE=0.0054`), và đạt **`0.0500 / 0.0526`** ở `10,000` keys (`JS 56/60`: `0.0500 / 0.0465` ở `2,000` keys) — xác nhận dao động hoàn toàn do phương sai hữu hạn của 400 phép thử.

## Giai đoạn 2: Sửa Lỗi Bảng Biểu, Hình Vẽ & Văn Bản (LaTeX)

- [x] **P0-2 · Sửa lỗi đè cột ở Bảng 3 (tr. 7) và Bảng 6 (tr. 9)**
  - **Bảng 3:** Đã rút gọn tên trục (`Ax1 7B-I`, `Ax2 7B-B`, `Ax3 DS-6.7B`, `Ax4 1.5B-FT`), tăng `\tabcolsep` + khoảng đệm `@{\hspace{8pt}}` và `\resizebox{\textwidth}{!}{...}` — `N_Or (o/a)` và `N_Sh (o/a)` tách bạch hoàn toàn (`3190 / 572   >10^4 / 2365`).
  - **Bảng 6:** Đã định dạng đầy đủ cột `d_z^Or (o/a)` (`+0.26 / +0.19`, `-0.06 / +0.02`, `+0.15 / +0.15`, `+0.00 / +0.03`) và cột `All-60 p` ở 3 chữ số thập phân với dấu phân cách thoáng (`\;|\;`).
- [x] **P0-2 · Sửa lỗi chú thích (legend) đè lên nhãn số liệu ở Hình 6(a) (tr. 10)**
  - **Đã sửa:** Đưa legend lên trên đỉnh đồ thị thành 1 hàng (`legend columns=4`, `at={(0.5,1.02)}, anchor=south`) và nâng `ymax=3.70` — cả 6 nhãn (`0.042`, `0.046`, `0.035`, `0.045`, `0.005`, `0.005`) hiển thị rõ nét, không bị đè hay cắt.
- [x] **Đồng bộ số liệu đã xác minh từ P0-1 & P0-3 vào văn bản**
  - Đã cập nhật đồng nhất trong `main.tex` (Abstract, tr. 1), `01_introduction.tex` (§1, tr. 2), `06_results_rq4.tex` (§6.1, tr. 8), `fig3_memorization_transfer_gap.tex` (Fig 5(a), tr. 9), và `07_discussion_threats.tex` (§7.2, §8 Conclusion, tr. 10).
  - Đã cập nhật giải thích `FPR_.05` theo kết quả `2,000`–`10,000` keys ở §6.1.3 (tr. 8) và §7.2 Internal (tr. 10).
- [x] **Bổ sung 2 câu hiệu chỉnh thống kê (không làm tăng số trang)**
  - **§5.2 (tr. 7):** Đã bổ sung lưu ý $N_{90\%}$ là ước lượng plug-in phi tuyến ($\text{SE}(\hat{d}_z) \approx 0.13$ tại $N=60$), nên khoảng `336–5,901` mang ý nghĩa định cỡ bậc độ lớn (*order-of-magnitude planning bounds*).
  - **§7.2 Threats to Validity – Conclusion Validity (tr. 10):** Đã bổ sung ghi chú mỗi nhánh dùng 1 seed huấn luyện (`2027`; Axis 4 tái lập độc lập bằng `2028`), nên $N_{90\%}$ bao hàm cả bất định lấy mẫu $N=60$ lẫn phương sai huấn luyện đơn seed.

## Giai đoạn 3: Kiểm Tra Cuối Cùng Trước Khi Nộp EASE

- [x] **Kiểm tra giới hạn trang:** `paper/main.pdf` gồm đúng **12 trang** (`10` trang nội dung chính kết thúc bằng `DATA AVAILABILITY` ở cột 2 trang 10 + `2` trang `REFERENCES`), `0 Overfull \hbox`.
- [ ] **Kiểm tra ẩn danh (Double-Blind):**
  - [x] Đã kiểm tra PDF (`review_package/01_paper_main.pdf`): `/Author` meta = `[]`, `/Creator` không chứa thông tin tác giả, `PDF PII hits = []`.
  - [ ] _(Chờ bạn tự xác nhận trên trình duyệt)_ Kiểm tra link `https://anonymous.4open.science/r/paper_artifacts-240D/` chắc chắn đã cập nhật gói `03_results_and_artifacts.zip` mới nhất và không lộ tên tác giả / lịch sử commit.
- [x] **Soát lại PDF bản cuối:** Đã kiểm tra trực quan trang 1, 7, 8, 9, 10, 11, 12 của `paper/main.pdf`, xác nhận Bảng 3, Bảng 6, Hình 6(a) và toàn bộ con số P0-1 / P0-3, cùng `reproduce_paper_tables.py` (`exit=0`) và `review_package/` (`SHA256SUMS.txt` 15 entries).