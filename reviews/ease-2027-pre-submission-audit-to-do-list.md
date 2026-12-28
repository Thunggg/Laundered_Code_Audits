# To-Do List: Pre-Submission Fixes (EASE 2027)

Danh sách kiểm tra và chỉnh sửa cần hoàn thành trước khi nộp bản thảo *Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code*.

---

## 1. Chỉnh sửa văn bản & LaTeX (Bắt buộc / Ưu tiên cao)

* \[ \] **\[F1\] Đổi thuật ngữ "unbiased Proj. $N_{Sh}$" (Table 3 & Sec. 5.2)**

  * **Vị trí:** Trang 7 (Table 3 caption) và Trang 8 (Section 5.2).
  * **Hành động:** Đổi `"unbiased Proj. $N_{Sh}$"` thành `"Oracle-effect-anchored Proj. $N_{Sh}$"` (hoặc `"drift-free Proj. $N_{Sh}$"`) để tránh gây hiểu nhầm về tính không chệch thống kê (unbiasedness) khi chọn query hậu kiểm ($\arg\min_q N_{Or}$) và dùng ước lượng phi tuyến $1/\bar{d}_{Or}^2$.

* \[ \] **\[F3\] Đồng bộ phạm vi checkpoint của Diagnostic B (Sec. 3.3 vs. Table 6)**

  * **Vị trí:** Trang 5, Section 3.3 (dòng 489).
  * **Hành động:** Làm rõ rằng **Diagnostic A** chạy trên toàn bộ 22 checkpoints, còn **Diagnostic B (`fp32`)** chạy trên 9/18 fine-tuned checkpoints đại diện (tổng 13/22 bao gồm 4 base models) khớp với Table 6.

* \[ \] **\[F4\] Bổ sung điều kiện cho khẳng định `0/14` đồng thuận `orig`/`alias` (Sec. 5.2 & Sec. 7.2)**

  * **Vị trí:** Trang 8, Section 5.2 (dòng 837) và Trang 10, Section 7.2.
  * **Hành động:** Sửa khẳng định `"0/14"` thành: `"0/14 under primary bf16 evaluation (1/14 on Bare Rust under fp32 where alias shifts from p=0.0510 to 0.0492; 0/13 on realistic module arms)"`.

* \[ \] **\[F5\] Bổ sung từ "unadjusted" cho kết quả Pitfall #3 trong Abstract**

  * **Vị trí:** Trang 1, Abstract.
  * **Hành động:** Sửa `"3/12 clean pairs alarmed"` thành `"3/12 clean pairs alarmed (unadjusted; 0/12 after Holm)"` để nhất quán với Section 6.2 và Table 7.

---

## 2. Kiểm tra dữ liệu thô (Raw JSON / Code)

* \[ \] **\[F2\] Kiểm tra tác động của việc trừ trung bình (centering $u_i$ / OLS có intercept) trong Eq. (2)**

  * **Vị trí:** Code tính Shrinkage (Eq. 2) và dữ liệu JSON của Table 3 / Table 6 (seed `2027`, $\sum s_i = -2$).
  * **Hành động:** Chạy thử OLS có intercept (centering $u_i$) trên các Clean controls để xác nhận liệu $p$-value có thay đổi đáng kể không. Nếu không đổi, ghi chú ngắn 1 câu trong Section 2.5 hoặc Threats to Validity.

* \[ \] **\[F6\] Đối chiếu số làm tròn trên nhãn của Figure 5(a)**

  * **Vị trí:** Trang 9, Figure 5(a) (`Mod d=1`: `+0.1 (ns)`, `Mod d=4`: `+0.7 (ns)`) vs. Table 3 (`+0.00015`, `+0.00065`).
  * **Hành động:** Kiểm tra giá trị chưa làm tròn (unrounded) của `Ax1 Mod d=1 Oracle alias ΔLP` trong file JSON gốc. Nếu giá trị thực $\ge 0.000150$, cập nhật nhãn trên Figure 5(a) từ `+0.1 (ns)` thành `+0.2 (ns)`.

---

## 3. Kiểm tra nhanh trước khi xuất PDF cuối cùng

* \[ \] Kiểm tra lại lỗi hiển thị/OCR ở tiêu đề cột 8 của Table 1 (`4g(Py,Mod)` bị nhận diện nhầm thành `1g(Py,Mod)` — kiểm tra lại file PDF gốc xem font có bị lỗi không).
* \[ \] Xác nhận toàn bộ các bảng, hình và con số lặp lại trong Abstract, Intro, Results và Conclusion đã đồng bộ sau khi sửa `F1`–`F6`.