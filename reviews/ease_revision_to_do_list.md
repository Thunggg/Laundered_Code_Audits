# To-Do List Sửa Bài EASE: Memorized, Not Auditable

> **Mục tiêu:** Xử lý dứt điểm các lỗi Priority-0 (P0) về đồng nhất số liệu, lỗi trình bày bảng/hình và hiệu chỉnh giải thích FPR để bài báo đạt chuẩn Accept-Ready cho EASE (giữ nguyên giới hạn $\le 10$ trang nội dung chính).

## Giai đoạn 1: Kiểm tra Log & Chạy Lại Thống kê Nhanh (Trước khi sửa LaTeX)

- [ ] **P0-1 · Đối chiếu và thống nhất 3 cặp số liệu lệch nhau giữa các mục**
  - **Script/Log:** `reproduce_paper_tables.py` và các file JSON log `fp32/fp64`.
  - **Các điểm cần chốt 1 giá trị duy nhất:**
    1. Tỉ lệ `rust_test` giữa `Ax1 Rust Mod` và `Ax1 Rust Bare`: hiện đang ghi `2.70×` (§6.1, tr. 8), `2.69×` (Fig 5a, tr. 9), trong khi chia từ Bảng 5 (`0.1772 / 0.0661`) ra `2.68×`.
    2. Giá trị $p$-value của `rust_body` paired $t$-test: hiện đang ghi `1.29×10^-...` (bị cắt số mũ ở §6.1, tr. 8) vs. `1.4×10^-20` (Fig 5a, tr. 9).
    3. Tỉ lệ suy giảm `Py Renamed / JS Renamed`: hiện đang ghi `4.8×–12.6×` (Abstract, §1, §6.1, §8), trong khi chia từ Bảng 3 (`0.01544 / 0.00297`) ra `5.20×`.
- [ ] **P0-3 · Chạy lại mô phỏng Null FPR trên tập Rust target-language với 2,000 random keys**
  - **Script/Log:** JSON log của `44/60` cặp Rust đã xác minh (`outputs/target_lang_rust_fpr.json` hoặc tương đương, chạy `< 1 giây` trên CPU).
  - **Hành động:** Tăng số lần thử từ `400` lên `2,000` random keys để xác nhận `FPR_.05 = 0.075–0.078` chỉ là nhiễu lấy mẫu hữu hạn (finite-trial variance) chứ không phải lỗi hiệu chuẩn.

## Giai đoạn 2: Sửa Lỗi Bảng Biểu, Hình Vẽ & Văn Bản (LaTeX)

- [ ] **P0-2 · Sửa lỗi đè cột ở Bảng 3 (tr. 7) và Bảng 6 (tr. 9)**
  - **Bảng 3:** Rút gọn tên trục (`Ax1 7B-I`, `Ax2 7B-B`, `Ax3 DS-6.7B`, `Ax4 1.5B-FT`) và chỉnh `\setlength{\tabcolsep}{3pt}` (hoặc `\resizebox{\textwidth}{!}{...}`) để cột `N_Or (o/a)` và `N_Sh (o/a)` không bị dính vào nhau (`3190/572104/2365`) và không bị mất dấu `>10^4`.
  - **Bảng 6:** Mở rộng cột `d_z^Or (o/a)` để không bị cắt chữ số trên dòng `Rust Cross` (`+.15/+.`), và tách/định dạng lại cột `All-60 p` (3 chữ số thập phân) để không bị dính chữ (`15.0842/.0617.899/.897`).
- [ ] **P0-2 · Sửa lỗi chú thích (legend) đè lên nhãn số liệu ở Hình 6(a) (tr. 10)**
  - **Hành động:** Di chuyển legend lên phía trên biểu đồ (`bbox_to_anchor=(0.5, 1.18), ncol=4`) hoặc tăng `ylim` lên `3.2` để các nhãn `0.042`, `0.046` hiển thị rõ ràng.
- [ ] **Đồng bộ số liệu đã xác minh từ P0-1 & P0-3 vào văn bản**
  - Cập nhật đồng nhất các tỉ lệ ở Abstract (tr. 1), §1 (tr. 2), §6.1 (tr. 8), chú thích Hình 5(a) (tr. 9) và §8 Conclusion (tr. 10).
  - Cập nhật câu giải thích `FPR_.05` ở §6.1 (tr. 8) theo kết quả 2,000 keys từ Giai đoạn 1.
- [ ] **Bổ sung 2 câu hiệu chỉnh thống kê (không làm tăng số trang)**
  - **§5.2 (tr. 7):** Ghi chú ngắn rằng $N_{90\%}$ là ước lượng plug-in phi tuyến ($\text{SE}(d_z) \approx 0.13$ tại $N=60$), nên khoảng `336–5,901` mang ý nghĩa định cỡ bậc độ lớn (order-of-magnitude planning bounds).
  - **§7.2 Threats to Validity – Conclusion Validity (tr. 10):** Thêm 1 câu ghi nhận mỗi nhánh huấn luyện dùng 1 seed (`2027`, có tái lập độc lập trên `2028` ở Axis 4), nên ngân sách $N_{90\%}$ bao gồm cả độ bất định lấy mẫu $N=60$ lẫn phương sai huấn luyện đơn seed.

## Giai đoạn 3: Kiểm Tra Cuối Cùng Trước Khi Nộp EASE

- [ ] **Kiểm tra giới hạn trang:** Xác nhận phần nội dung chính (bao gồm Data Availability, không tính References) đúng $\le 10$ trang theo chuẩn ACM `sigconf`.
- [ ] **Kiểm tra ẩn danh (Double-Blind):**
  - Chạy `pdfinfo main_2.pdf` để đảm bảo không còn sót metadata tác giả (`Author`/`Creator`).
  - Kiểm tra lại link `https://anonymous.4open.science/r/paper_artifacts-240D/` chắc chắn không lộ tên tác giả hoặc lịch sử commit.
- [ ] **Soát lại PDF bản cuối:** Kiểm tra trực quan Bảng 3, Bảng 6, Hình 6(a) và toàn bộ các con số đã cập nhật ở P0-1.