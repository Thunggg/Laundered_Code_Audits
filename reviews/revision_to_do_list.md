# TODO: Sửa bài báo EASE (`Memorized, Not Auditable`)

**Mục tiêu:** Giải quyết toàn bộ lỗi P0 (số liệu, bảng, hình, trình bày) để đưa bài lên mức **Accept-Ready** mà **không cần chạy lại GPU**.

---

## Phase 1 · Kiểm tra Log & Đối chiếu Số liệu (Làm trước khi sửa text)

- [ ] **P0-1: Đối chiếu `Fn Ovlp` của `Rust Adaptive` (`3/60` vs. `0/60`)**
  - *Vị trí:* Table 1 (tr. 6) vs. Abstract (tr. 1), §1 (tr. 2), §4.1 (tr. 5), §8 (tr. 10).
  - *Việc cần làm:* Kiểm tra log sanitizer của Gate 1 cho nhánh `Rust Adaptive`.
    - Nếu `3/60` là thật: sửa text thành `"0/60 on test-anchored arms (3/60 on Rust Adaptive)"` và thêm ghi chú giải thích trong Table 1.
    - Nếu `0/60` là thật: sửa ô `Rust Adaptive` trong Table 1 từ `3/60` thành `0/60`.

- [ ] **P0-2: Đối chiếu Figure 5(a) với Table 3 (`Ax1 Rust Mod d=1, d=2`)**
  - *Vị trí:* Table 3 (tr. 7) vs. Figure 5(a) (tr. 9).
  - *Việc cần làm:* Kiểm tra script vẽ Figure 5(a) so với file JSON `fp32/fp64` của `reproduce_paper_tables.py`.
    - Đảm bảo `Mod d=1` khớp `+0.00018` (`+0.2` thay vì `+0.1`) và `Mod d=2` khớp `+0.00075` (`+0.8` thay vì `+1.0`).

- [ ] **P0-3: Kiểm tra giá trị `sum LLR` của `Ax4 Clean Control` trong Table 7**
  - *Vị trí:* Table 7 (tr. 9).
  - *Việc cần làm:* Xác nhận `Ax4 Clean Control` (alias `sum LLR` Shrinkage) có đúng là `p = 0.3797` không.

- [ ] *(Tùy chọn - Khuyên làm, 5 phút)* **Tính phân rã theo 3 nhóm canary (TB / BC / CS)**
  - *Vị trí:* §5.1 (tr. 5).
  - *Việc cần làm:* Chạy script nhẹ trên log JSON có sẵn để lấy Oracle $\Delta\text{LP}$ và $d_z$ cho từng nhóm ($n=20$ mỗi nhóm) nhằm chứng minh bằng số liệu cho nhận định `"convention_symmetry transfers strongest"`.

---

## Phase 2 · Sửa Bảng (Tables) & Hình (Figures)

- [ ] **Table 7 (tr. 9):** Sửa lỗi thiếu dấu `&` ở hàng `Ax4 Clean Control` để `-/0.7078` nằm ở cột `div_mean (Or/Sh)` và `-/0.3797` nằm đúng cột `sum LLR (Or/Sh)`.
- [ ] **Figure 6(a) (tr. 10):** Tăng giới hạn trục y (`ylim` lên ~`3.7`) để nhãn `0.005` trên cột cam `Ax3 DS-6.7B` không bị cắt mất đỉnh.
- [ ] **Figure 5(a) (tr. 9):** Vẽ lại trực tiếp từ log `fp32/fp64` thống nhất để khớp 100% với Table 3.
- [ ] **P0-4: Chuẩn hóa Query Mode ở Figure 4(a) (tr. 7) & Table 5 (tr. 9):**
  - Không chọn post-hoc `[a]` cho Ax1/Ax4 và `[o]` cho Ax2/Ax3 (tránh tự mâu thuẫn với hướng dẫn pre-registration ở Table 8).
  - *Chọn 1 trong 2:* (A) Chỉ hiển thị 1 mode cố định `alias` cho cả 4 trục, **hoặc** (B) Hiển thị cặp `orig / alias` song song.
- [ ] **Table 3 (tr. 7):** Thêm chú thích rõ `d_max` là $\max(d_z^{\text{orig}}, d_z^{\text{alias}})$ (hoặc tách thành `o/a`) để tránh hiểu nhầm là effect size pre-registered.

---

## Phase 3 · Chỉnh sửa Văn bản (LaTeX Prose Patches)

- [ ] **P0-5: Sửa cách gọi `9/18 cross-language fine-tuned models`**
  - *Vị trí:* §3.3 (tr. 4, dòng 438) và chú thích Table 7 (tr. 9, dòng 977).
  - *Sửa thành:* `"9/18 non-Python fine-tuned checkpoints (5 representative cross-language suspect arms + all 4 Clean controls)"`.
- [ ] **Cập nhật Scope trong Abstract (tr. 1) & Conclusion §8 (tr. 10):**
  - Giới hạn rõ phát hiện trong phạm vi `"1.5B–7B continual fine-tuning regimes"` (khớp với §7.2).
  - Cập nhật lại con số `0/60` (vs. `3/60` Adaptive) cho đồng nhất ở Abstract, §1, §4.1, §8.
- [ ] **Bổ sung 2 câu về nguồn gốc Canary & Contamination Check trong §2.2 (tr. 3):**
  - Nêu rõ 60 canary được tự viết mới (xác nhận human-authored hay LLM-assisted) và nhắc lại kết quả null alignment của 4 base models ($p \in [0.389, 0.869]$).
- [ ] **Bổ sung 2 câu mitigation ngắn trong §7.2 Threats to Validity (tr. 10):**
  - *Construct:* Nhắc lại MWU test ($p \in [0.122, 0.861]$) cho 16/60 cặp Rust bị loại và kết quả sensitivity trên toàn bộ 60 cặp ($p \ge 0.843$).
  - *Conclusion:* Nhắc lại bản tái lập seed 2028 trên Axis 4 (lật 35/60 bit) giữ nguyên cả Oracle transfer và noise floor $2.25\times$–$2.45\times$.
- [ ] **Cập nhật mục Data Availability (tr. 10):** Ghi rõ trạng thái lưu trữ của fine-tuned weights (bỏ qua do giới hạn dung lượng nhưng tái lập được bằng script + seed 2027/2028).

---

## Phase 4 · Kiểm tra Cuối cùng Trước khi Nộp (Pre-Submission Gate)

- [ ] **Kiểm tra giới hạn trang:** Đảm bảo phần nội dung chính (không tính References) vẫn giữ đúng $\le 10$ trang (ACM `sigconf`).
- [ ] **Kiểm tra ẩn danh (Double-Blind):** Chạy `pdfinfo main.pdf` để chắc chắn không lộ tên tác giả/tổ chức trong PDF metadata.
- [ ] **Kiểm tra tái lập số liệu:** Chạy lại `reproduce_paper_tables.py` và xác nhận mọi con số trong Tables 1–7 và Figures 3–6 khớp 100% với bản PDF cuối cùng.