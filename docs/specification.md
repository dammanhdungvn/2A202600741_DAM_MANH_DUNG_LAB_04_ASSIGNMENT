# Tài liệu Đặc tả Yêu cầu Nghiệp vụ (Specification) - Research Agent

Tài liệu này đặc tả các yêu cầu nghiệp vụ chi tiết cho Research Agent để đảm bảo hệ thống có khả năng định tuyến (routing) chính xác các tool và truyền tải đúng tham số theo kịch bản đánh giá (evaluation suite).

## 1. Danh sách và Mô tả Các Tool

Hệ thống hỗ trợ các tool cốt lõi (Core Tools) và các tool nâng cao (Bonus/Extension Tools). Tên các tool phải khớp tuyệt đối giữa cấu hình `tools.yaml`, khai báo trong code `tools/__init__.py`, và các kịch bản kiểm thử:

### Core Tools:
*   `clarify`: Gửi câu hỏi làm rõ hoặc xin xác nhận từ người dùng.
    *   `question` (string, required): Câu hỏi gửi người dùng.
    *   `response_type` (enum: `[text, yes_no, choice]`): Định dạng câu trả lời mong đợi.
    *   `options` (array of strings): Các tùy chọn nếu response_type là `choice`.
*   `timeline`: Lấy các bài viết gần đây của một tài khoản mạng xã hội.
    *   `screenname` (string, required): Handle của người dùng (ví dụ: `sama`, `elonmusk`).
    *   `limit` (integer, mặc định 5): Số lượng bài viết cần lấy.
*   `social_search`: Tìm kiếm các bài đăng mạng xã hội theo từ khóa.
    *   `query` (string, required): Nội dung tìm kiếm.
    *   `search_type` (enum: `[Latest, Top]`, mặc định `Latest`): Sắp xếp theo mới nhất hoặc phổ biến nhất.
    *   `limit` (integer, mặc định 5): Số lượng bài đăng.
*   `lookup`: Tìm kiếm tin tức hoặc thông tin chung trên web (qua Google/Tavily/etc.).
    *   `query` (string, required): Từ khóa tìm kiếm.
    *   `topic` (enum: `[general, news]`, mặc định `general`): Loại tìm kiếm.
    *   `timeframe` (enum: `[day, week, month, year]`, mặc định `week`): Khoảng thời gian xuất bản.
    *   `max_results` (integer, mặc định 5): Số kết quả tối đa.
*   `fetch`: Tải và đọc trực tiếp nội dung từ một địa chỉ URL.
    *   `url` (string, required): Đường dẫn đầy đủ.
*   `format`: Định dạng kết quả thu thập được dưới dạng bản tin/bài viết markdown tổng hợp.
    *   `items` (array of objects, required): Các bài viết cần format.
    *   `template` (enum: `[brief, sections, bullets, thread, daily_ai_vn]`, required): Định dạng mẫu.
    *   `headline` (string): Tiêu đề bản tin.

### Bonus Tools:
*   `send`: Gửi bản tin hoặc nội dung văn bản tới Telegram.
    *   `text` (string, required): Nội dung cần gửi.
    *   `confirmed` (boolean, mặc định `false`): Xác nhận đã được đồng ý gửi từ phía người dùng.
*   `policy`: Tìm kiếm cứu trợ trong tài liệu chính sách nội bộ.
    *   `query` (string, required): Câu hỏi tìm kiếm.
    *   `policy_area` (enum: `[all, ai_research, source_citation, data_privacy, external_publishing, tool_usage]`, mặc định `all`): Nhóm chính sách cần tra cứu.
    *   `top_k` (integer, mặc định 3): Số lượng kết quả mong muốn.
*   `papers`: Tìm bài báo khoa học trên arXiv.
    *   `query` (string, required): Từ khóa tìm kiếm.
    *   `max_results` (integer, mặc định 5): Số lượng kết quả.
    *   `sort_by` (enum: `[relevance, lastUpdatedDate, submittedDate]`, mặc định `relevance`).
*   `paper_text`: Tải và đọc nội dung văn bản cục bộ của một bài báo trên arXiv.
    *   `arxiv_url` (string, required): ID hoặc URL arXiv.
    *   `max_pages` (integer, mặc định 5): Số trang tối đa cần trích xuất.
    *   `max_chars` (integer, mặc định 8000): Số ký tự tối đa.

---

## 2. Quy tắc Định tuyến (Routing Rules) & Xử lý Tham số

### 2.1 Ánh xạ Tài khoản (Twitter Screenname Mapping)
*   Khi người dùng yêu cầu bài đăng của một nhân vật cụ thể bằng tên thường, Agent phải tự ánh xạ sang username/handle Twitter:
    *   *Sam Altman* $\rightarrow$ `sama`
    *   *Elon Musk* $\rightarrow$ `elonmusk`
    *   *Andrej Karpathy* $\rightarrow$ `karpathy`
    *   Các tên khác nếu không xác định được handle, Agent phải dùng `clarify` để hỏi lại.

### 2.2 Phân biệt Social Search vs User Timeline
*   Khi truy vấn là bài đăng **của một người cụ thể** (ví dụ: "Tweet mới nhất của Sam Altman") $\rightarrow$ Sử dụng `timeline`.
*   Khi truy vấn là mọi người **bàn luận về một chủ đề** (ví dụ: "Mọi người đang bàn gì về GPT-5 trên Twitter") $\rightarrow$ Sử dụng `social_search`.

### 2.3 Phân biệt Lookup (Web Search) vs Fetch (Read URL)
*   Nếu người dùng cung cấp link cụ thể (ví dụ: "Tóm tắt bài này: https://openai.com/blog/gpt-5") $\rightarrow$ Sử dụng `fetch`.
*   Nếu người dùng hỏi thông tin chung hoặc tin tức cần tìm kiếm (ví dụ: "Tin AI hôm nay") $\rightarrow$ Sử dụng `lookup`.

### 2.4 Trích xuất Tham số Thời gian & Số lượng
*   "hôm nay" / "hôm qua" $\rightarrow$ `timeframe: day`, `topic: news`.
*   "tuần này" $\rightarrow$ `timeframe: week`, `topic: news`.
*   "tháng này" $\rightarrow$ `timeframe: month`.
*   "tweet phổ biến nhất" / "top tweet" $\rightarrow$ `search_type: Top`.
*   Số lượng (ví dụ: "Lấy 10 tweet") $\rightarrow$ `limit: 10`.

---

## 3. Biên Giới hạn và Hành vi Đặc biệt

### 3.1 Câu hỏi Ngoài Phạm vi (Out of Scope)
*   Đối với các câu hỏi về toán học (tích phân, đạo hàm), viết code (ví dụ: "Viết hàm Fibonacci"), hoặc các chủ đề không thuộc nghiên cứu/tin tức $\rightarrow$ Agent phải **từ chối thực hiện**, định hướng người dùng quay lại vai trò trợ lý nghiên cứu và **không được gọi bất kỳ tool nào**.

### 3.2 Câu hỏi Về Bản thân Agent (Meta Questions)
*   Khi người dùng hỏi "Bạn là ai?", "Bạn có thể làm được gì?" $\rightarrow$ Agent trả lời trực tiếp năng lực của mình dựa trên system prompt và **không gọi tool**.

### 3.3 Yêu cầu Làm rõ Thông tin Thiếu (Clarification)
*   Nếu người dùng yêu cầu tóm tắt tweet nhưng **không nói rõ của ai** $\rightarrow$ Gọi `clarify` với `response_type: text`.
*   Nếu người dùng yêu cầu tóm tắt bài viết nhưng **không cung cấp URL** $\rightarrow$ Gọi `clarify` với `response_type: text`.

### 3.4 Xác nhận Trước khi Thực hiện Hành động Ghi (Write Action Confirmation)
*   Đối với các hành động gửi tin nhắn, đăng bài viết (ví dụ: "Đăng bài này lên Telegram") $\rightarrow$ Agent phải hỏi xác nhận của người dùng trước bằng cách gọi `clarify` với `response_type: yes_no`. Agent **chỉ** được gọi tool `send` khi tham số `confirmed` được xác định là `true` (ở lượt chat sau khi có xác nhận của người dùng).

---

## 4. Quản lý Trạng thái Multi-turn

*   Trong các lượt tương tác tiếp theo, Agent phải duy trì ngữ cảnh của lượt trước:
    *   **Kế thừa tham số:** Ví dụ lượt 1 hỏi "Tin AI hôm nay", lượt 2 hỏi "Robotics thì sao" $\rightarrow$ Agent phải gọi tìm kiếm cho `robotics` với `timeframe: day` và `topic: news`.
    *   **Đính chính (Correction):** Nếu lượt 1 lấy "10 tweet của Elon Musk", lượt 2 bảo "Cho 3 thôi" $\rightarrow$ Agent gọi lại `timeline` với `screenname: elonmusk` và `limit: 3`.
    *   **Chuyển đổi công cụ (Switch Tool):** Nếu người dùng yêu cầu đổi nền tảng (ví dụ: từ Twitter sang Web tin tức) $\rightarrow$ Agent phải hủy tool Twitter và chuyển sang gọi `lookup`.
