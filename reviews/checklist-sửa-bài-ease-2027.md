# TODO: Khắc Phục Lỗi Toán Học & Thống Kê Trước Khi Nộp EASE 2027

Danh sách công việc được tổng hợp từ kết quả kiểm định bản thảo *Memorized, Not Auditable* (`01_paper_main.pdf`), sắp xếp theo mức độ ưu tiên.

---

## 🔴 Ưu tiên 1: Lỗi Toán Học & Thống Kê Cần Sửa Ngay (`FAIL-MATH`)

* \[x\] **\[F1\] Đối soát sự không khớp giữa `Proj. N_Or / N_Sh` (Table 3) và `σ / Floor` (Table 4)**

  * **Vị trí:** Trang 7 (Table 3) & Trang 8 (Table 4), cấu hình `Rust Module (d=4)` trên các trục Ax2, Ax3, Ax4.
  * **Vấn đề:** Tỷ số $\sqrt{N_{Sh}/N_{Or}}$ trên Ax2/Ax3/Ax4 ($1.53\times, 2.41\times, 2.57\times$) lớn hơn `Floor` ($\sigma_{Sh}/\sigma_{Or}$) ở Table 4 ($1.48\times, 2.29\times, 2.43\times$). Ngoài ra, trên Ax4 (`alias`), $N_{Or} = 84$ đòi hỏi $\sigma_{Or} \le 0.00925$, không thể làm tròn thành `0.010` như Table 4.
  * **Hành động:** Kiểm tra lại script sinh Table 3 và Table 4 xem có đang dùng lẫn lộn độ lệch chuẩn mẫu ($N-1$) vs. tổng thể ($N$), hoặc `signed` vs. `unsigned` residual không. Đồng bộ lại số liệu hoặc chú thích rõ định nghĩa trong caption của cả 2 bảng.

* \[x\] **\[F2\] Sửa lỗi làm tròn/cắt cụt `p-value` trong Abstract cho Full-FT 1.5B**

  * **Vị trí:** Trang 1, Abstract, dòng 36.
  * **Vấn đề:** Abstract ghi `$p=0.0004\text{--}0.001$` trên full-FT 1.5B, nhưng Table 3 (Ax4 Rust Module, `alias`) là `0.0016` (làm tròn 3 chữ số phải là `0.002`, còn `orig` là `0.0940`).
  * **Hành động:** Sửa thành `$p=0.0004\text{--}0.0016$` và ghi chú rõ là trên `alias` (hoặc diễn đạt lại cho chính xác với Table 3).

* \[x\] **\[F3\] Gỡ bỏ kiểm định nhị thức i.i.d. (`binomial p=0.030`) cho các cặp Cross-Reference**

  * **Vị trí:** Trang 10, Section 6.2, dòng 1071.
  * **Vấn đề:** Báo cáo `4/24 combined, binomial p=0.030` vi phạm giả định độc lập (i.i.d.) vì cả 24 phép thử dùng chung 1 khóa cố định (seed 2027), cùng tập 60 canaries (`orig`/`alias`), và lặp lại cùng các mô hình Clean/Base.
  * **Hành động:** Xóa `binomial p=0.030` (chỉ giữ lại tỷ lệ thực nghiệm `3/12` alias và `4/24` combined, hoặc thay bằng kiểm định hoán vị/Monte Carlo trên nhiều khóa ngẫu nhiên $\mathbf{b}$ có bảo toàn tương quan).

---

## 🟡 Ưu tiên 2: Làm Rõ Định Nghĩa & Đồng Bộ Số Liệu (`AMBIGUOUS-DEF`)

* \[x\] **\[F4\] Bổ sung điều kiện toán học cho Section 2.3 và Phương trình (2)**

  * **Vị trí:** Trang 3 (Section 2.3, dòng 336) & Trang 4 (Eq. 2, dòng 394).
  * **Hành động:**
    * Thêm cụm từ **"marginal over random key $\mathbf{b}$"** vào khẳng định bảo đảm Type-I error ($\Pr_{H_0}[p \le \alpha] \le \alpha$) để tránh mâu thuẫn với lỗi báo động giả trên khóa cố định (Pitfall #3, #4).
    * Định nghĩa rõ trường hợp biên cho Eq. (2): gán $\hat{\beta} = 0$ nếu mẫu số $\sum_{i=1}^N (u_i^{(M_B)})^2 = 0$.

* \[x\] **\[F5\] Đồng bộ 3 chi tiết nhỏ giữa Abstract, Caption và Hình vẽ**

  * \[x\] **Abstract (dòng 45):** Thêm cụm **"on instruct axes"** sau `2.3x–3.5x Oracle noise` để khớp với Table 4 (vì Axis 2 Base chỉ là $1.17\times\text{--}1.48\times$).
  * \[x\] **Figure 4(b) caption (Trang 7, dòng 717):** Đổi `2.1x–3.4x` thành `2.0x–3.4x` (vì trên Ax2 `orig`, $0.096 / 0.047 = 2.043\times \approx 2.0\times$, khớp với Section 5.2 dòng 823).
  * \[x\] **Figure 5(a) (Trang 9):** Kiểm tra lại giá trị chưa làm tròn của Ax1 Mod $d=1$ (`alias`) để xác nhận nhãn `+0.1 (ns)` có nên là `+0.2 (ns)` hay không (vì Table 3 ghi `+0.00015`). *(Đã kiểm: `0.146517e-3` $\rightarrow$ `+0.1` là đúng.)*

---

## 🟢 Ưu tiên 3: Lưu Ý Diễn Giải Thống Kê (`WARN-SPARSE`)

* \[x\] **\[F6\] Rà soát cách diễn giải 4-Axis Pooled Meta-Analysis**
  * **Vị trí:** Trang 7 (Table 3, 3 dòng cuối) & Section 5.1 (dòng 795).
  * **Lưu ý:** Kết quả `orig` và `alias` đảo ngược ý nghĩa thống kê ($\alpha = 0.05$) giữa Oracle (`orig` có ý nghĩa, `alias` không) và Shrinkage (`orig` không, `alias` có). Đảm bảo văn bản không diễn giải quá mức tính ổn định của kết quả gộp này ở $N=60$.