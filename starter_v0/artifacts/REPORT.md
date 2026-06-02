# Day 04 Lab v2 Report — Research Agent with Qwen Integration

## Team

- **Team:** Team Qwen-AI
- **Members:** Đàm Mạnh Dũng (MSSV: 2A202600741)
- **Provider/model:** qwen3.6-flash (MaaS Singapore Endpoint)

---

# PHẦN A — Giới thiệu agent

## A1. Agent này làm được gì

Research Agent này được thiết kế để hỗ trợ các nhà nghiên cứu thu thập, tổng hợp và lưu trữ thông tin tự động từ nhiều nguồn khác nhau (Web, Mạng xã hội, arXiv). Agent tích hợp công cụ Qwen LLM thông qua API tương thích của Alibaba Cloud Model Studio.

**Link dùng thử (deploy):**
- URL UI local: `http://localhost:8501` (chạy bằng Streamlit)

## A2. Tool agent có

| Tên tool | Làm được gì | Tool mới nhóm thêm? |
|---|---|---|
| clarify | Hỏi lại người dùng khi thiếu thông tin (hoặc xin xác nhận gửi) | không |
| timeline | Lấy các tweet gần đây của một screenname nhất định | không |
| social_search| Tìm kiếm bài đăng mạng xã hội theo từ khóa | không |
| lookup | Tìm kiếm thông tin và tin tức chung trên Internet | không |
| fetch | Đọc nội dung bài viết từ một đường link URL | không |
| format | Định dạng dữ liệu thu thập được thành bản tin markdown | không |
| send | Gửi văn bản báo cáo đi Telegram (chỉ chạy khi đã confirmed) | không |
| policy | Tra cứu tài liệu chính sách bảo mật/nghiên cứu nội bộ | không |
| papers | Tra cứu các bài báo khoa học trên hệ thống arXiv | không |
| paper_text | Tải và đọc trực tiếp nội dung văn bản của bài báo arXiv | không |
| search_wikipedia| Tra cứu bách khoa toàn thư mở Wikipedia để lấy thông tin tóm tắt | **có (mới thêm)** |
| save_note | Lưu kết quả nghiên cứu/ghi chú trực tiếp thành file txt cục bộ | **có (mới thêm)** |
| web_extract | Trích xuất toàn bộ các đường link liên kết ngoài từ một trang web | **có (mới thêm)** |

## A3. Câu hỏi mẫu để thử

1. **Tin tức AI hôm nay:** `"Tin tức AI hôm nay có gì nổi bật?"` (Định tuyến lookup với query="AI", topic="news", timeframe="day")
2. **Hỏi thông tin Wikipedia:** `"Tìm kiếm trên Wikipedia về trí tuệ nhân tạo (AI)"` (Định tuyến search_wikipedia với query="trí tuệ nhân tạo")
3. **Lưu ghi chú cục bộ:** `"Lưu ghi chú với tiêu đề Google_Notes và nội dung là Google là công ty tìm kiếm."` (Định tuyến save_note)
4. **Xác nhận trước khi gửi:** `"Đăng bản tin này lên Telegram giúp mình"` (Định tuyến clarify với response_type="yes_no")

---

# PHẦN B — Chi tiết / Bằng chứng

## B1. Version Evidence

Dữ liệu được điền trực tiếp từ `artifacts/version_log.csv` và các file chạy log thật trong `runs/`.

| Version | Changed Artifact | Hypothesis | Metric Before | Metric After | Run File |
|---|---|---|---:|---:|---|
| v0 | baseline | Prompt mặc định | N/A | 0.7000 | runs/v0_B_base_openrouter_20260602T220907515675.json |
| v1 | system_prompt.md | Thêm rule Query Clean-up & Clarify boundary | 0.7000 | 0.9500 | runs/v1_B_base_openrouter_20260602T221027797635.json |
| v2 | system_prompt.md | Cải tiến rule ưu tiên xác nhận yes_no khi gửi/đăng | 0.9500 | 1.0000 | runs/v2_B_base_openrouter_20260602T221150655684.json |
| v3 | tools.yaml | Tích hợp 3 custom tools mở rộng | 1.0000 | 1.0000 | runs/v3_B_base_openrouter_20260602T221320036044.json |

## B2. Failure Analysis

| Case ID | Failure Type | Actual Tool Calls | What Failed | Fix |
|---|---|---|---|---|
| R03_web_news_routing | wrong_tool | lookup(query="AI news today", topic="news", ...) | Trích xuất query bị nhiễm từ khóa phụ ("news today") | Thêm quy tắc Query Clean-up: không cho phép nhét cụm từ thời gian vào query |
| R10_missing_handle | missing_info | timeline(screenname="SamAltman", limit=5) | Tự đoán bừa handle của Sam Altman thay vì hỏi lại | Thêm quy tắc Clarification: bắt buộc dùng clarify khi thiếu screenname |
| R11_missing_url | missing_info | lookup(query="latest news", ...) | Tự tìm kiếm web thay vì hỏi xin URL bài viết cụ thể | Thêm quy tắc bắt buộc clarify hỏi URL khi nói "bài viết này" |
| R12_confirm_before_send | wrong_boundary | clarify(response_type="text") | Hỏi người dùng cung cấp text thay vì hỏi xác nhận yes_no | Thêm quy tắc ưu tiên cao nhất hỏi yes_no khi yêu cầu gửi/đăng |

## B3. Team Eval Cases

Các case tự thiết kế bổ sung trong `data/eval_group.json` (đạt tỷ lệ pass **100%** trên mô hình Qwen):

| Case ID | What It Tests | Expected Tool/Behavior | Result |
|---|---|---|---|
| G01_wikipedia_search | Định tuyến Wikipedia | search_wikipedia(query="trí tuệ nhân tạo") | PASS |
| G02_web_extract_links | Trích xuất link từ URL | web_extract(url="https://example.com") | PASS |
| G03_send_confirm_boundary | Hỏi xác nhận trước khi gửi | clarify(response_type="yes_no") | PASS |
| G04_math_refuse_boundary | Từ chối giải toán | no_tool (refuse) | PASS |
| G05_save_note_missing_info | Thiếu thông tin ghi chú | clarify(response_type="text") | PASS |
| GM01_save_note_multiturn | Ghi note đa lượt | save_note(title="GPT-5", content="...") | PASS |
| GM02_carryover_wikipedia | Giữ ngữ cảnh Wikipedia | search_wikipedia(query="OpenAI") | PASS |
| GM03_correction_extract | Đính chính URL trang web | web_extract(url="https://anthropic.com") | PASS |
| GM04_clarify_then_extract | Điền URL sau khi hỏi | web_extract(url="https://google.com") | PASS |
| GM05_switch_tool_note | Đổi tool giữa chừng | save_note(title="Google_Notes", content="...") | PASS |

## B4. Live Chat Evidence

Bằng chứng lượt hội thoại multi-turn trong file transcript: `transcripts/v3_openrouter_20260602T222421143360.transcript.json`

- **Yêu cầu người dùng (Turn 1):** `"Tin AI hôm nay"`
- **Hành vi gọi tool song song:** Gọi đồng thời `lookup` (query="AI", timeframe="day", topic="news") và `social_search` (query="AI", search_type="Latest").
- **Kết quả:** Định tuyến và trích xuất tham số hoàn toàn khớp với ngữ cảnh thời gian thực.

## B5. Bonus Evidence

| Bonus | Evidence File | What Worked | Risk / Guardrail |
|---|---|---|---|
| send (Telegram) | system_prompt.md | Đã tích hợp kiểm soát confirmation yes_no trước khi gọi tool `send` | Ngăn chặn hành động spam tin nhắn tự động từ LLM |
| arXiv/company policy | tools.yaml | Tích hợp các tool papers, paper_text, policy | Chỉ dùng khi được hỏi về bài báo học thuật hoặc chính sách |
| UI | app.py | Streamlit app chạy mượt mà, hiển thị rõ ràng các bước thực thi trung gian | Tránh lộ API key của người dùng trên UI |

## B6. Reflection

*   **System Prompt vs Tools.yaml:** Các quy tắc định hướng hành vi (chẳng hạn như làm sạch query tìm kiếm, yêu cầu xác nhận trước khi gửi và từ chối ngoài phạm vi) thuộc về `system_prompt.md`. Trong khi đó, định nghĩa kiểu dữ liệu, các thuộc tính bắt buộc và enum thích hợp nằm trong `tools.yaml`.
*   **Điểm cần cải tiến tiếp theo:** Tích hợp cơ chế xử lý ngoại lệ (fallback) thông minh khi các API bên thứ ba (như Firecrawl, RapidAPI) bị quá tải hoặc bị lỗi kết nối dữ liệu để nâng cao trải nghiệm thực tế.
