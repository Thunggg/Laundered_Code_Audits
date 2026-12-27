# TODO: Chỉnh sửa bản thảo EASE 2027 (Sau kiểm toán toán học & tính nhất quán)

## 1. Ưu tiên cao (`FAIL-MATH` — Bắt buộc sửa)

* \[x\] **F1 — Cập nhật cận sai số `fp32` vs. `bf16` trong caption Table 6 (Trang 10, dòng 1047)**

  * **Vấn đề:** Caption hiện ghi `Differences <= 0.0034`, nhưng có 5/9 dòng trong Table 6 vượt ngưỡng này so với Table 3 (lớn nhất là `Ax4 Rust Mod Shrinkage`: $|0.1448 - 0.1335| = 0.0113$, gấp $3.3\times$ ngưỡng đã nêu).
  * **Hành động:** Kiểm tra lại script so sánh raw `fp32` vs. `bf16`, sau đó sửa `<= 0.0034` thành `<= 0.0113` (hoặc cập nhật số liệu nếu `0.0034` là số cũ).

* \[x\] **F2 — Đồng bộ mẫu số `3/7` thành `3/6` cho các arm được Oracle phát hiện**

  * **Vị trí:** Section 5.1 (Trang 7, dòng 798) và Section 7.2 (Trang 10, dòng 1132).
  * **Vấn đề:** Văn bản ghi `orig` và `alias` bất đồng trên **3/7** Oracle-detected arms, nhưng Table 3 và Section 5.2 (Trang 8, dòng 851) chỉ có đúng **6** arm đạt $p < 0.05$ trên ít nhất một truy vấn.
  * **Hành động:** Đổi `3/7 Oracle-detected arms` thành `3/6 Oracle-detected arms` ở cả hai vị trí trên.

---

## 2. Ưu tiên trung bình (`AMBIGUOUS-DEF` — Cần làm rõ định nghĩa)

* \[x\] **F3 — Chỉnh lại lập luận cho hồi quy OLS không có hệ số chặn ($\hat{\beta}$) ở Eq. (2)**

  * **Vị trí:** Section 2.5 (Trang 4, dòng 378–383).
  * **Vấn đề:** Văn bản giải thích rằng *"symmetric bit construction keeps unsigned prior means near zero"*, nhưng tính đối xứng của bit bí mật ($b_i \sim \text{Bernoulli}(0.5)$) không đảm bảo trung bình của $u_i$ (chưa gắn dấu) bằng 0.
  * **Hành động:** Sửa lại phần giải thích trong ngoặc để quy việc trung bình $u_i$ gần 0 là do cách gán nhãn cân bằng giữa hai quy ước $(A, B)$ (không phải do phân phối của $b_i$), hoặc ghi chú thêm rằng có thể dùng centering $u_i$ như một phương án hiệu chuẩn độc lập với bit.

* \[x\] **F4 — Bổ sung ghi chú cho mẫu số của `Ax1 Rust Cross` trong Table 5**

  * **Vị trí:** Table 5 (Trang 9, dòng 3).
  * **Vấn đề:** Cột `ΔNLL rust_body` là `-0.4052` (tương ứng `-35.4%` nếu chia cho `1.145`), trong khi cột `Trained Drop (%)` ghi `-44.0%` vì được tính trên `rust_cross` (không hiển thị trong bảng).
  * **Hành động:** Thêm footnote ở dòng `Rust Cross` ghi rõ `-44.0%` được tính trên `rust_cross` (kèm giá trị `ΔNLL rust_cross` / Clean `rust_cross` NLL nếu còn chỗ) để reviewer không hiểu nhầm là sai phép chia.

---

## 3. Ưu tiên thấp (`WARN-SPARSE` — Làm chặt chẽ diễn đạt)

* \[x\] **F5 — Bổ sung lưu ý về tính đơn khóa (single-key) và chưa hiệu chỉnh đa kiểm định cho Pitfall #3 (`3/12`)**
  * **Vị trí:** Section 6.2 (Trang 10) và Table 7 (Trang 11).
  * **Vấn đề:** Tỷ lệ `3/12` cặp clean bị báo động giả dựa trên 3 giá trị $p$ sát ngưỡng ($0.038$–$0.042$), đánh giá trên cùng một khóa cố định (seed `2027`) và 0/12 cặp vượt qua hiệu chỉnh Holm–Bonferroni ($p_{\text{Holm}} \ge 0.456$).
  * **Hành động:** Thêm chú thích ngắn gọn trong Table 7 (và giữ nhất quán với Section 6.2) rằng `3/12` là kết quả chưa hiệu chỉnh trên một khóa cố định (*unadjusted, single-key*), tránh gây hiểu nhầm rằng FPR biên (marginal FPR) bị phình to.