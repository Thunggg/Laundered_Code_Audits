# Checklist Hoàn Thiện Bài Báo Trước Khi Nộp (EASE 2027 — RENE Track)

**Bài báo:** _Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code_\
**Mục tiêu:** Giải quyết triệt để nguy cơ Desk-Reject (`C1`) và đưa bài báo vào vùng **Clear Accept (\~70–75%)**.

---

## 1. Bắt Buộc Làm Ngay (Must-Fix — Chặn Desk-Reject & Weak Reject)

- \[x\] **\[C1\] Ép gọn nội dung chính vào đúng $\le 10$ trang (Trang 11–12 chỉ dành cho References)**
  - **Hiện trạng:** Section 8 (Conclusion) và Table 7 đã nằm gọn trong **Trang 10**; **References** bắt đầu cuối cột phải Trang 10 và kết thúc trong Trang 12 (`12` trang tổng).
  - **Cách làm:**
    - \[x\] Giảm chiều cao các hình `Figures 3, 4, 5, 6` khoảng 12–15% trong file `.tex` (đã chỉnh & kiểm trực quan không đè chữ).
    - \[x\] Nén gọn nội dung các cột trong `Table 7` (từ 4–5 dòng xuống 3–4 dòng/hàng).
    - \[x\] Cắt diễn đạt lặp ý giữa Abstract, Section 1 (Contributions) và Section 3.1/3.2.
    - \[x\] Compile lại và xác nhận **Section 8 (Conclusion)** kết thúc gọn trong **Trang 10**, **References** kết thúc trong Trang 12.

- \[x\] **\[M2\] Bổ sung mục Conclusion Validity & Link Replication Package ẩn danh**
  - **Conclusion Validity (Sec. 7.2, p. 10):**
    - \[x\] Thêm 1 gạch đầu dòng **Conclusion Validity** (đủ 4 chiều theo Wohlin et al. \[48\]), nêu ngắn gọn: (i) giới hạn statistical power ở $N=60$, (ii) hiệu chỉnh multiplicity (Holm/BH-FDR), (iii) độ nhạy `bf16` vs. `fp32`, và (iv) dùng chung 1 secret key (`seed 2027`) giữa các trục mô hình (gộp luôn **\[M1\]**).
  - **Artifact ẩn danh (Sec. 8, p. 10):**
    - \[x\] Rà soát `03_results_and_artifacts.zip` đảm bảo **không** còn đường dẫn máy cá nhân (`/home/...`, `C:\...`), tên tác giả, hay AWS/Bedrock account ID *(đã xóa IP EC2 ở `stage0_stage2_report.md`, kiểm tra 0 leak)*.
    - \[x\] Upload gói artifact đã làm sạch lên **Anonymous GitHub** (`https://anonymous.4open.science/r/paper_artifacts-240D/`).
    - \[x\] Thay câu _"prepared for anonymized repository release upon submission"_ ở Section 8 bằng link ẩn danh thực tế `\url{https://anonymous.4open.science/r/paper_artifacts-240D/}`.

---

## 2. Nên Làm Ngay Trong Văn Bản (Should-Fix — Tăng Điểm PC)

- \[x\] **\[M3\] Làm rõ phạm vi thí nghiệm Black-Box SOBE (Sec. 4.2 & Sec. 7.2)**
  - **Vấn đề:** Black-box SOBE chỉ chạy trên các nhánh module của Axis 1 (vốn đã null ở Oracle gray-box), chưa chạy trên `Ax1 Rust Bare` hay `Ax4 JS Renamed`.
  - **Cách làm:** Thêm 1–2 câu ở Section 4.2 và Threats to Validity ghi rõ thí nghiệm SOBE tập trung vào kịch bản module thực tế trên Axis 1; việc đánh giá SOBE trên `Ax1 Rust Bare` hoặc `Ax4` là hướng mở rộng tương lai.

- \[x\] **\[M1\] Ghi nhận rõ ràng hạn chế Single-Key Coupling (`seed 2027`)**
  - **Cách làm:** (Đã gộp vào mục **Conclusion Validity** ở **\[M2\]**) Xác nhận rõ trong văn bản rằng 400-trial Null FPR có randomize key, còn 18 trained checkpoints, 4-Axis Pooled Meta và Pitfall #3 dùng chung key `2027` (0/12 sau Holm).

---

## 3. Chỉnh Sửa Nhỏ & Kiểm Tra Kỹ Thuật (Nice-to-Have & Final QA)

- \[x\] **\[m1\] Kiểm tra nhãn `+0.1 (ns)` trên Figure 5(a)** *(Đã kiểm JSON gốc: `0.000147 < 0.000150` $\rightarrow$ `+0.1` là đúng.)*

- \[x\] **\[m2\] Kiểm tra hiển thị `p=0.042` ở Trang 9 (trước đây Trang 10)** *(Đã zoom ảnh PDF kiểm tra: hiển thị chuẩn `p = 0.042`, không lỗi font.)*

- \[x\] **Kiểm tra ẩn danh Metadata của file PDF cuối cùng** *(`/Author: None`, `/Keywords: None`, `/Creator: LaTeX with acmart`.)*

- \[x\] **Kiểm tra định dạng ACM `acmart` lần cuối** *(`\documentclass[sigconf,anonymous,review]{acmart}` bật, có số dòng, 0 `??`, không tràn lề bảng/hình.)*
