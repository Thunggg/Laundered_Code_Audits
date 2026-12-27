# Checklist Rà Soát & Chỉnh Sửa Bài Báo EASE 2027

**Manuscript:** *Memorized, Not Auditable: Empirical Limits and Measurement Pitfalls of Auditing Cross-Language Laundered Code* (`01_paper_main.pdf`)

---

## Ưu tiên 1: Lỗi toán học, công thức & lệch số liệu bắt buộc sửa (`FAIL-MATH`)

* \[ \] **\[P1.1\] Sửa tỷ lệ làm sắc nét prior (`+43%` vs `+60.7%`) — Section 5.1 (tr. 6, dòng 622–623)**

  * Kiểm tra raw JSON của $\sigma(u^{(M_B)})$ trên cùng một query (`orig` hoặc `alias`) cho Axis 2 Base và Axis 1 Instruct.
  * Với cặp số đang ghi ($0.089$ và $0.143$), mức tăng thực tế là $(0.143 - 0.089)/0.089 = \mathbf{+60.7\%}$ (chỉ ra $+42.7\% \approx +43\%$ nếu so $0.127$ với $0.089$). Sửa lại phần trăm hoặc cập nhật đúng cặp $\sigma$.

* \[ \] **\[P1.2\] Tách bạch Độ lệch chuẩn ($\sigma$) vs Phương sai ($\sigma^2$) và đồng bộ khoảng giảm nhiễu — Section 5.2 (tr. 7), Fig. 4(b), Table 7 (P2)**

  * Kiểm tra lại nguồn gốc con số `4.9×` và `2.7–4.9×` trong code tổng hợp (từ Table 4 `Rust Mod d=4`, tỷ số **độ lệch chuẩn** $\sigma_{\text{Stand}}/\sigma_{\text{Shrink}}$ là `2.04×–4.04×` \[riêng `orig`: `2.04×–3.42×`\], còn tỷ số **phương sai** $\sigma^2$ là `4.17×–16.34×`).
  * Đổi cụm *"prior variance"* ở Section 5.2 và Table 7 thành *"prior std / residual noise $\sigma$"* (hoặc đổi hẳn số sang khoảng phương sai thực tế), đồng thời thống nhất một khoảng số duy nhất xuyên suốt Section 5.2, Figure 4(b) và Table 7.

* \[ \] **\[P1.3\] Tính lại toàn bộ cột `Proj. N_Or` & `Proj. N_Sh` — Table 3 (tr. 7), Abstract, Section 5.2, Table 7 (P2)**

  * Bỏ cơ chế tự động lấy $\min(N_{\text{orig}}, N_{\text{alias}})$ khác query trên cùng một hàng (ví dụ: `Ax1 Rust Bare` đang dùng `alias` cho `N_Or=52` nhưng dùng `orig` cho `N_Sh=208`; `Ax3 Rust Mod` dùng `orig` cho `N_Or=119` nhưng `alias` cho `N_Sh=230`). Chọn một quy tắc query cố định hoặc tách rõ `orig / alias`.
  * Bỏ dùng $\bar{d}_{\text{Sh}} = \bar{d}_{\text{Or}} + \bar{\delta}_{\text{bg}}$ làm mẫu số cho `Proj. N_Sh` (vì cộng nhầm background drift dương của Clean vào tín hiệu thật, khiến `Ax1 Rust Mod d=4` có `N_Sh = 863` nhỏ hơn `N_Or = 11,644`, còn `Ax3 Rust Mod alias` bị nén từ $3{,}315$ xuống $230$). Tính lại công thức không chệch: $N_{90\%,\text{Sh}} = \lceil ((z_{0.99}+z_{0.90})\,\sigma_{\text{Sh}} / \bar{d}_{\text{Or}})^2 \rceil$.
  * Đổi các giá trị `Proj. N_Sh` hữu hạn ở 4 hàng **Clean Control** (`792`, `578`, `419`, `7381`) thành `—` (vì dưới $H_0$, hiệu ứng thật bằng $0 \Rightarrow N = \infty$).
  * Đồng bộ lại tập con của con số headline *"from 52–136 to 208–863"* (Abstract, Section 5.2, Table 7): hiện tại `[52, 136]` là của 6 arm có ý nghĩa Oracle (có `N_Sh` cũ nằm trong `[208, 589]`), còn `863` lại lấy từ `Ax1 Rust Mod d=4` (`N_Or = 11,644`). Cập nhật lại cả 2 đầu mút trên cùng một tập arm sau khi tính lại $N_{90\%,\text{Sh}}$ không chệch.

* \[ \] **\[P1.4\] Xử lý độ lệch $p$-value giữa Table 3 (`alias`) và Table 6 (`mean`, `alias`) — tr. 7 vs tr. 10**

  * Kiểm tra code sinh Table 3 và Table 6 vì 4 cặp lệch vượt $4\sigma$–$6\sigma$ sai số Monte Carlo (`Ax3 Rust Mod Or`: `0.0400` vs `0.0329`; `Ax4 Rust Mod Sh`: `0.1335` vs `0.1460`; `Ax4 JS Ren Sh`: `0.0788` vs `0.0719`; `Ax3 Clean Sh`: `0.0885` vs `0.0959`) và `Ax1 Rust Bare Sh` đổi kết luận qua ngưỡng $0.05$ (`0.0510` vs `0.0499`).
  * Xác minh nguyên nhân (khác tokenization/prompt, khác hàm tính `mean`, hay khác số hoán vị $R$ / seed) và tái tạo cả hai bảng từ cùng một file log-prob và cùng bộ hoán vị $R = 50{,}000$.

* \[ \] **\[P2.1\] Chỉnh lại phát biểu về "breaks / invalidates Type-I error guarantee" của Pitfall #3 & #4 — Section 2.3, 6.2, 7.1, Table 7**

  * Vì phép kiểm định Eq. (1) bất biến với mọi $u_i$ độc lập với $\mathbf{b}$, **marginal** Type-I error $\Pr_{\mathbf{b}\sim\text{Unif}}[p\le\alpha]\le\alpha$ vẫn giữ nguyên ngay cả với `sum LLR` hay sai base $M'_B$.
  * Sửa câu chữ từ *"breaks/invalidates Type-I error control"* sang *"breaks conditional calibration for a fixed repository key $\mathbf{b}$, inducing correlated false alarms across multiple audited models whenever branch lengths or reference priors happen to align with $\mathbf{b}$"*.

* \[ \] **\[P2.2\] Sửa dấu đại số trong giải thích cơ chế Pitfall #4 — Section 6.2 (tr. 8, dòng 889–897)**

  * Kiểm tra giá trị $\text{NLL}_B$, $\text{NLL}_C$ và $\hat{\beta}$ của `sum LLR` trên các Python canaries cho 4 trục trong raw JSON.
  * Sửa giải thích: với $u^{(M)} \approx -(L_A - L_B)\,\text{NLL}_M$, nhánh target ngắn hơn ($-4.23$ token) kết hợp với $\text{NLL}_C < \text{NLL}_B$ dưới hiệu đơn giản ($\beta=1$) sẽ tạo ra điểm **âm** (thiên về nhánh dài), chứ không gây báo động giả dương. Báo động giả dương + tương quan $r = -0.493$ xảy ra do hệ số residual $\text{NLL}_C - \hat{\beta}\,\text{NLL}_B > 0$ (tức shrinkage $\hat{\beta} < 1$ nén thành phần độ dài mạnh hơn mức giảm NLL, hoặc NLL trên Python canary tăng sau continual FT).

* \[ \] **\[P3.1\] Đồng bộ 5 nhóm con số bị lệch giữa các mục trong toàn bài**

  * **Noise floor multiplier**: Table 4 cho 3 trục instruct là `2.29×–3.53×` (làm tròn thành `2.3×–3.5×`). Sửa lại các chỗ đang ghi `2.2×–3.5×` (Abstract, Intro, Table 7, Conclusion) và chỗ ghi `2.5×–3.4×` (Section 5.2, dòng 835) về cùng một khoảng `2.3×–3.5×` (hoặc `2.29×–3.53×`).
  * **Khoảng $\hat{\beta}$**: Sửa cụm `β < 1 (0.65–0.88)` (Section 2.5) và `[0.65, 0.90]` (Section 5.2, dòng 758) vì Table 3 có `0.92, 0.93, 0.97, 0.98` và `1.02` (`Ax2 Rust Mod orig`). Ghi rõ `[0.65, 0.90]` chỉ áp dụng cho các trục instruct (hoặc ghi đúng toàn miền `[0.65, 1.02]`).
  * **Tổng giờ GPU (Section 3, tr. 4)**: `10.23 + 3.66 + 0.47 = 14.36 h` nhưng bài ghi `14.35 h`. Kiểm tra số lẻ chưa làm tròn và thêm ghi chú *"components sum to 14.36 h due to rounding"* hoặc sửa lại đúng tổng.
  * **Làm tròn `Ax3 Clean alias`**: Thống nhất `0.0885` (Table 3) thành `0.089` ở cả Section 5.2 lẫn Figure 6(b) (hiện Fig. 6(b) đang in `0.088`).
  * **Khoảng hệ số tương quan $r$ ở Figure 6(b)**: Sửa câu *"despite $r = 0.71\text{–}0.84$"* (Section 6.2, Fig. 6 caption, Table 7) để làm rõ `0.71–0.84` là của riêng **3 cặp báo động giả**, còn toàn bộ 12 cặp ngoài đường chéo nằm trong `0.68–0.89`.

---

## Ưu tiên 2: Làm rõ định nghĩa toán học & minh bạch phạm vi (`AMBIGUOUS-DEF`)

* \[ \] **\[P2.3\] Bổ sung quy ước edge case cho SOBE và OLS — Section 2.4 & 2.5**

  * Nêu rõ cách xử lý khi $c_i^{(b_i)} + c_i^{(\bar{b}_i)} = 0$ trong công thức $d_i^{\text{cond}}$ (gán $0$ hay loại khỏi $N$?) và cách tính ghép cặp $\Delta D_i = d_i(M_S) - d_i(M_C)$ nếu một trong hai mô hình có $0$ mẫu hợp lệ ở canary $i$.
  * Thêm 1 câu giải thích lý do dùng OLS không có hệ số chặn (intercept) trong Eq. (2) (kiểm tra xem $\bar{u}^{(M)}$ có xấp xỉ $0$ hay liệu có thiên kiến nhánh A làm ảnh hưởng đến $\hat{\beta}$ không).

* \[ \] **\[P2.4\] Xác minh ngưỡng sàn permutation $p_{\min} = 0.0001$ vs $R = 50{,}000$ — Section 2.3, Table 3, 5, 6**

  * Kiểm tra trong script chạy permutation test của Table 3, Diagnostic A (Table 5) và Diagnostic B (Table 6) xem thực tế dùng $R = 50{,}000$ ($p_{\min} = 1/50001 \approx 0.00002$) hay $R = 10{,}000$ ($p_{\min} \approx 0.0001$).
  * Nếu dùng $R = 50{,}000$, sửa các chỗ in `0.0001` ở mức sàn (đặc biệt Diagnostic A có $z > 16$) thành `<0.0001` (hoặc `2\times 10^{-5}`); nếu Diagnostic A/B chạy $R = 10{,}000$, khai báo rõ $R$ trong caption bảng tương ứng.

* \[ \] **\[P3.2\] Công khai đầy đủ quy tắc chọn query & tập con bị ẩn — Section 3.2, Table 2, Fig. 3(b), Fig. 4(b), Table 5, Table 6**

  * **Table 5**: Thêm chú thích vào caption rằng cột `Py Oracle ΔLP` đang dùng `alias` cho Ax1/Ax4 và `orig` cho Ax2/Ax3 (giống Fig. 4(a)), hoặc chuẩn hóa hiển thị cả hai / cùng một query.
  * **Figure 4(b)**: Ghi rõ trong caption/nhãn trục rằng biểu đồ đang vẽ giá trị `orig` của Table 4 (để không gây hiểu nhầm khi `Ax3 alias` có tỷ số `3.53×`).
  * **Table 2 & Figure 3(b)**: Nêu rõ lý do Figure 3(b) chỉ vẽ 2/4 arm cho `Bal. 16` (`JS Ren`, `Rust Mod`) và cân nhắc thêm 2 giá trị còn lại vào bảng hoặc phụ lục.
  * **Table 6**: Ghi rõ tiêu chí chọn 9/18 checkpoint hiển thị và bổ sung chú thích ngắn tóm tắt kết quả `orig` (`2/4` Clean false alarms) cho khớp với văn bản Section 6.2.
  * **Section 3.2**: Bổ sung con số tổng token của background corpus $D_{\text{bg}}$ cho Axis 1 & Axis 4 (hiện chỉ ghi cho Axis 2: `386,507` và Axis 3: `810,566`).

---

## Ưu tiên 3: Rào chắn thống kê chống reviewer bắt bẻ (`WARN-SPARSE`)

* \[ \] **\[P4.1\] Bổ sung kiểm soát đa kiểm định (Holm–Bonferroni / BH-FDR) — Section 5.1, 5.2, 6.2**

  * **Public-Base Shrinkage (28 phép thử = 14 arm × 2 query)**: Nhấn mạnh thêm rằng **0/28** sống sót sau Holm ($\ge 0.820$) hay BH-FDR ($q = 0.277$) — chi tiết này làm mạnh thêm luận điểm kết quả âm tính.
  * **Oracle (28 phép thử)**: Ghi chú mức hiệu chỉnh BH-FDR (**8/28** vẫn có ý nghĩa, gồm cả DeepSeek & Cross-Launderer) và Holm (**5/28** gồm Ax1 Bare và Ax4 Full-FT), tránh để reviewer chỉ trích việc chỉ báo cáo raw $p$.
  * **4-Axis Pooled Meta-Analysis (Table 3)** và **Cross-Reference 3/12 (Fig. 6(b))**: Làm mềm ngôn ngữ khẳng định ở các giá trị $p$ biên (`0.024–0.042`), vì cả hai nhóm đều không vượt qua Holm/BH-FDR và cần lưu ý rõ tổng số phép thử (ví dụ gộp cả `orig` thì Cross-Reference là `4/24`, binomial $p = 0.030$).

* \[ \] **\[P4.2\] Ghi nhận độ nhạy theo `seed 2027` và bất đồng `orig` vs `alias` — Section 5 & Section 7.2 (Threats to Validity)**

  * Nêu thẳng trong Section 5 rằng `orig` và `alias` bất đồng qua ngưỡng $\alpha = 0.05$ ở 3/7 arm phát hiện dưới Oracle và 4/4 arm dưới Shrinkage (0/14 arm có ý nghĩa đồng thời trên cả hai query dưới Shrinkage).
  * Trong Threats to Validity, thừa nhận việc dùng một khóa cố định duy nhất (`seed 2027`, lệch $-4.23$ token) và (nếu kịp trước deadline) chạy thêm kiểm tra nhanh đa seed (400 random bit draws) trực tiếp trên log-prob có sẵn của các Clean controls cho Pitfall #3 & #4 để báo cáo tỷ lệ false alarm trung bình và trường hợp xấu nhất.

---

## Bước chốt cuối trước khi nộp PDF

* \[ \] Re-run script sinh bảng/hình từ cùng một bộ JSON gốc sau khi sửa `[P1.3]`, `[P1.4]`, `[P2.4]`, `[P3.1]`.
* \[ \] Chạy kiểm tra đối chiếu lần cuối (`grep`) trong file `.tex` cho các chuỗi: `43%`, `4.9`, `2.2`, `2.5`, `863`, `0.90`, `14.35`, `0.088`, `0.71`, `0.0001` để chắc chắn không còn số cũ sót lại giữa Abstract, Main Body, Tables và Figures.