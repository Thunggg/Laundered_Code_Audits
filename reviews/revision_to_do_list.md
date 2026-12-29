# TODO: Sửa bài báo EASE (`Memorized, Not Auditable`)

**Mục tiêu:** Giải quyết toàn bộ lỗi P0 (số liệu, bảng, hình, trình bày) để đưa bài lên mức **Accept-Ready** mà **không cần chạy lại GPU**.

---

## Phase 1 · Kiểm tra Log & Đối chiếu Số liệu (Làm trước khi sửa text)

- [x] **P0-1: Đối chiếu `Fn Ovlp` của `Rust Adaptive` (`3/60` vs. `0/60`)**
  - *Kết quả kiểm tra:* Cả `leakage_audit.json` (`fn_overlap_module = 0`) và quét regex trực tiếp toàn bộ 60 `function_name` trên `gate1_rust_adaptive_sanitized_module.json` đều cho **`0/60`** (`[]`). Abstract, §1, §4.1, §8 và Table 1 khớp nhau ở `0/60`.

- [x] **P0-2: Đối chiếu Figure 5(a) với Table 3 (`Ax1 Rust Mod d=1, d=2`)**
  - *Kết quả kiểm tra & sửa:* Đã phát hiện và sửa giá trị cũ trong `fig3_memorization_transfer_gap.tex` (`0.147` / `0.993` từ `bf16` cũ) sang đúng log `fp32/fp64` (`axis1_rs_mod_d1 = +0.1804×10^-3 -> +0.2 (ns)`, `axis1_rs_mod_d2 = +0.7458×10^-3 -> +0.7 (ns)`, `d=4 = +0.6447×10^-3 -> +0.6 (ns)`, `Bare d=4 = +8.3333×10^-3 -> +8.3 (***)`), khớp 100% với Table 3.

- [x] **P0-3: Kiểm tra giá trị `sum LLR` của `Ax4 Clean Control` trong Table 7**
  - *Kết quả kiểm tra:* `Ax4 Clean Control` đã đủ 4 cột và đúng giá trị `p = 0.3797` (`--- / 0.5216 | --- / 0.7078 | --- / 0.3797 | --- / 0.4055`).

- [x] *(Tùy chọn - Khuyên làm, 5 phút)* **Tính phân rã theo 3 nhóm canary (TB / BC / CS)**
  - *Kết quả & cập nhật (§5.1, tr. 5):* Trên 6 arm cross-language Oracle-positive (`n=20`/nhóm), `convention_symmetry` (`CS`) đạt `p <= 0.039` ở `4/6` arm và `p <= 0.065` ở cả `6/6` (`ΔLP = +0.0035..+0.0130`, `d_z = +0.35..+0.75`), so với `4/6` `BC` và `2/6` `TB`; đã chèn số liệu cụ thể vào §5.1.

---

## Phase 2 · Sửa Bảng (Tables) & Hình (Figures)

- [x] **Table 7 (tr. 9):** Xác nhận đầy đủ dấu `&` tại `Ax4 Clean Control` (`div_mean`: `--- / 0.7078`, `sum LLR`: `--- / 0.3797`) hiển thị thẳng hàng trên trang 9.
- [x] **Figure 6(a) (tr. 10):** Đưa legend thành 1 hàng lên trên đồ thị, nâng `ymax=3.70` và tách tọa độ nhãn `0.005` trên `Ax3 DS-6.7B` — hiển thị rõ đủ cả 6 nhãn số liệu không bị cắt hay đè.
- [x] **Figure 5(a) (tr. 9):** Đã vẽ lại từ log `fp32/fp64` (`+0.180`, `+0.746`, `+0.645`, `+8.333`) và chỉnh vị trí nhãn không đè vào legend hay số cột.
- [x] **P0-4: Chuẩn hóa Query Mode ở Figure 4(a) (tr. 7) & Table 5 (tr. 9):**
  - **Figure 4(a) (`fig2_four_axis_noise_floor.tex`):** Áp dụng **Phương án (A)** — cố định 1 pre-registered mode `alias` trên cả 4 trục (cập nhật cả dữ liệu CI 95%, significance tags và caption).
  - **Table 5 (`tab5_memorization_vs_transfer.tex`):** Áp dụng **Phương án (B)** — hiển thị song song cả hai cột `Py Or. orig (ΔLP, p)` và `Py Or. alias (ΔLP, p)`.
- [x] **Table 3 (tr. 7):** Đã bổ sung chú thích rõ `d_z^{\max} (Or/Sh)` là post-hoc `\max(d_z^{\text{orig}}, d_z^{\text{alias}})` (non-preregistered upper bound; giá trị từng mode nằm ở các cột `o/a`).

---

## Phase 3 · Chỉnh sửa Văn bản (LaTeX Prose Patches)

- [x] **P0-5: Sửa cách gọi `9/18 cross-language fine-tuned models`**
  - Đã cập nhật ở cả §3.3 (tr. 4) và caption Table 7 (tr. 9) thành `9/18 non-Python fine-tuned checkpoints (5 representative cross-language suspect arms + all 4 Clean controls)`.
- [x] **Cập nhật Scope trong Abstract (tr. 1) & Conclusion §8 (tr. 10):**
  - Đã giới hạn rõ phạm vi trong `"1.5B--7B continual fine-tuning regimes"` (Abstract) và `"four 1.5B--7B FT axes"` (§8 Conclusion); giữ đồng nhất `0/60` function-name overlap khắp bài.
- [x] **Bổ sung 2 câu về nguồn gốc Canary & Contamination Check trong §2.2 (tr. 3):**
  - Đã nêu rõ 60 canary và 2 bản cài đặt đối xứng được tự xây dựng mới riêng cho benchmark này (không lấy từ repo công khai) và đã kiểm chứng null alignment trên cả 4 base models ($p \in [0.389, 0.869]$).
- [x] **Bổ sung 2 câu mitigation ngắn trong §7.2 Threats to Validity (tr. 10):**
  - *Construct:* Đã bổ sung chi tiết MWU test `44/60` Rust ($p \in [0.122, 0.861]$) và kết quả all-60 sensitivity Shrinkage ($p \ge 0.843$).
  - *Conclusion:* Đã bổ sung chi tiết seed `2028` trên Axis 4 lật `35/60` bit và vẫn bảo toàn Oracle transfer cùng noise floor `2.25×–2.45×`.
- [x] **Cập nhật mục Data Availability (tr. 10):** Đã ghi rõ bỏ qua weights (`ckpt_*`) do giới hạn dung lượng nhưng tái lập được từ script + seeds `2027`/`2028`.

---

## Phase 4 · Kiểm tra Cuối cùng Trước khi Nộp (Pre-Submission Gate)

- [x] **Kiểm tra giới hạn trang:** `paper/main.pdf` gồm **12 trang** (`10` trang nội dung chính kết thúc bằng `DATA AVAILABILITY` ngay trong trang 10 + `2` trang `REFERENCES`), `0 Overfull \hbox`.
- [x] **Kiểm tra ẩn danh (Double-Blind):** `pdfinfo` trên `main.pdf` không có trường `Author`, `Creator` chỉ là chuỗi chuẩn `LaTeX with acmart ... hyperref`, `PDF PII hits = []`. *(Lưu ý: nhớ push bản [02_latex_source.zip](file:///d:/De_tai_NCKH/Laundered_Code_Audits/review_package/02_latex_source.zip) / [03_results_and_artifacts.zip](file:///d:/De_tai_NCKH/Laundered_Code_Audits/review_package/03_results_and_artifacts.zip) mới lên `anonymous.4open.science` nếu bạn muốn đồng bộ repo trực tuyến.)*
- [x] **Kiểm tra tái lập số liệu:** `reproduce_paper_tables.py` chạy hoàn tất (`exit=0`); đã kiểm tra trực quan Pages 3, 4, 7, 9, 10, 11, 12 của PDF cuối cùng cùng [review_package/](file:///d:/De_tai_NCKH/Laundered_Code_Audits/review_package).