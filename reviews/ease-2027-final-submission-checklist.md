# Checklist Hoàn Thiện Bài Báo Trước Khi Nộp (EASE 2027 — RENE Track)

**Bài báo:** _Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code_\
**Mục tiêu:** Giải quyết triệt để nguy cơ Desk-Reject (`C1`) và đưa bài báo vào vùng **Clear Accept (\~70–75%)**.

---

## 1. Bắt Buộc Làm Ngay (Must-Fix — Chặn Desk-Reject & Weak Reject)

- \[ \] **\[C1\] Ép gọn nội dung chính vào đúng $\le 10$ trang (Trang 11–12 chỉ dành cho References)**
  - **Hiện trạng:** Table 7, Section 7.3 (Related Work) và Section 8 (Conclusion) đang tràn \~0.75 trang sang Trang 11.
  - **Cách làm:**
    - \[ \] Giảm chiều cao các hình `Figures 3, 4, 5, 6` khoảng 12–15% trong file `.tex` (tiết kiệm \~0.30 trang).
    - \[ \] Nén gọn nội dung các cột trong `Table 7` (giảm \~1 dòng mỗi hàng, tiết kiệm \~0.15 trang).
    - \[ \] Cắt \~12–15 dòng diễn đạt lặp ý giữa Abstract, Section 1 (Contributions) và Section 3.1/3.2 (tiết kiệm \~0.30 trang).
    - \[ \] Compile lại và xác nhận **Section 8 (Conclusion)** kết thúc gọn trong **Trang 10**, **References** bắt đầu từ đầu Trang 11 và kết thúc trong Trang 12.

- \[ \] **\[M2\] Bổ sung mục Conclusion Validity & Link Replication Package ẩn danh**
  - **Conclusion Validity (Sec. 7.2, p. 10):**
    - \[ \] Thêm 1 gạch đầu dòng **Conclusion Validity** (đủ 4 chiều theo Wohlin et al. \[48\]), nêu ngắn gọn: (i) giới hạn statistical power ở $N=60$, (ii) hiệu chỉnh multiplicity (Holm/BH-FDR), (iii) độ nhạy `bf16` vs. `fp32`, và (iv) dùng chung 1 secret key (`seed 2027`) giữa các trục mô hình (gộp luôn **\[M1\]**).
  - **Artifact ẩn danh (Sec. 8, p. 11):**
    - \[ \] Rà soát `03_results_and_artifacts.zip` đảm bảo **không** còn đường dẫn máy cá nhân (`/home/...`, `C:\...`), tên tác giả, hay AWS/Bedrock account ID.
    - \[ \] Upload gói artifact đã làm sạch lên **Zenodo / OSF / Anonymous GitHub**.
    - \[ \] Thay câu _"Our anonymized replication package will be released upon acceptance"_ ở Section 8 bằng link ẩn danh thực tế.

---

## 2. Nên Làm Ngay Trong Văn Bản (Should-Fix — Tăng Điểm PC)

- \[ \] **\[M3\] Làm rõ phạm vi thí nghiệm Black-Box SOBE (Sec. 4.2 & Sec. 7.2)**
  - **Vấn đề:** Black-box SOBE chỉ chạy trên các nhánh module của Axis 1 (vốn đã null ở Oracle gray-box), chưa chạy trên `Ax1 Rust Bare` hay `Ax4 JS Renamed`.
  - **Cách làm:** Thêm 1–2 câu ở Section 4.2 và Threats to Validity ghi rõ thí nghiệm SOBE tập trung vào kịch bản module thực tế trên Axis 1; việc đánh giá SOBE trên `Ax1 Rust Bare` hoặc `Ax4` là hướng mở rộng tương lai.

- \[ \] **\[M1\] Ghi nhận rõ ràng hạn chế Single-Key Coupling (`seed 2027`)**
  - **Cách làm:** (Đã gộp vào mục **Conclusion Validity** ở **\[M2\]**) Xác nhận rõ trong văn bản rằng 400-trial Null FPR có randomize key, còn 18 trained checkpoints, 4-Axis Pooled Meta và Pitfall #3 dùng chung key `2027` (0/12 sau Holm).

---

## 3. Chỉnh Sửa Nhỏ & Kiểm Tra Kỹ Thuật (Nice-to-Have & Final QA)

- \[ \] **\[m1\] Kiểm tra nhãn `+0.1 (ns)` trên Figure 5(a)**
  - Mở file JSON gốc kiểm tra giá trị chưa làm tròn của `Ax1 Mod d=1 Oracle alias ΔLP` (Table 3 ghi `+0.00015`). Nếu giá trị thực $\ge 0.000150$, sửa nhãn trên Figure 5(a) thành `+0.2 (ns)`.

- \[ \] **\[m2\] Kiểm tra hiển thị `p=0.042` ở Trang 10 (dòng 1068)**
  - Phóng to PDF kiểm tra đoạn `Ax2 Clean vs. Ax1 Base p=0.042` (tránh lỗi ký tự/font bị thành `p=0.04"`).

- \[ \] **Kiểm tra ẩn danh Metadata của file PDF cuối cùng**
  - Kiểm tra Properties/Metadata của file PDF (`Author`, `Creator`, `Keywords`, `Title`) đảm bảo trống hoặc không lộ danh tính tác giả / cơ quan.

- \[ \] **Kiểm tra định dạng ACM `acmart` lần cuối**
  - Xác nhận `\documentclass[sigconf,anonymous,review]{acmart}` đang bật, có đánh số dòng (line numbers), không có lỗi `??` (broken ref/cite), không có bảng/hình bị tràn lề.
