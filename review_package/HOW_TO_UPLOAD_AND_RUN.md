# Hướng dẫn gửi thư mục `review_package` lên Neon / Web AI

Mở **2 tab chat riêng** để 2 prompt chạy độc lập, không bị lẫn context:

---

## Tab 1 — Prompt 1: Adversarial Math & Consistency Audit (PDF-Only)
1. **Đính kèm DUY NHẤT file:** `01_paper_main.pdf`
   *(Prompt 1 yêu cầu **PDF-Only** để kiểm tra chéo hoàn toàn độc lập với file gốc/JSON.)*
2. **Dán nội dung prompt từ:** `prompts/prompt_1_EASE2027_math_audit.md` (hoặc đính kèm file `.md` đó rồi nhắn chạy kiểm toán toàn bộ 12 trang PDF).

---

## Tab 2 — Prompt 2: Full EASE 2027 RENE Pre-Submission Review
1. **Đính kèm các file:**
   - **Bắt buộc:** `01_paper_main.pdf`
   - **Khuyên đính kèm thêm:** `02_latex_source.zip` và `03_results_and_artifacts.zip`
   - *(Mẹo: Nếu giao diện web không hỗ trợ giải nén `.zip`, hãy đính kèm các file lẻ trong thư mục `04_summary_jsons/` thay cho `.zip`.)*
2. **Dán nội dung prompt từ:** `prompts/prompt_2_EASE2027_full_review.md`
3. **Dán thêm đoạn context đã điền sẵn** ở cuối tin nhắn từ: `prompts/PASTE_CONTEXT_FOR_PROMPT_2.txt` (đã khóa đúng Mode A, RENE Full Paper `10+2`, ngôn ngữ `English + Vietnamese Executive Verdict & Must-Fix Roadmap`, chạy thẳng không cần hỏi lại).
