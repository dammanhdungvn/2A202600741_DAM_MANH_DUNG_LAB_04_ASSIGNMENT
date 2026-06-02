# 🎯 Lab Day 04 — Research Agent Tool Call Evaluation

## 👤 Thông tin học viên
*   **Học viên:** Đàm Mạnh Dũng
*   **Mã học viên:** 2A202600741
*   **Lớp:** VinUni-AI20k (Day 04 Lab v2)
*   **Vai trò:** Senior AI Engineer

---

## 💡 Ý tưởng thiết kế & Kiến trúc Hệ thống

Hệ thống được thiết kế dưới dạng một **Multi-turn Research Agent** có khả năng định tuyến chính xác (tool routing) và trích xuất tham số dựa trên mô hình **Qwen** (`qwen3.6-flash`).

### 1. Cơ chế Tích hợp Qwen API
*   **Định tuyến thông minh:** Hàm `make_provider` được thiết kế lại để chuyển toàn bộ các yêu cầu gọi từ các nhà cung cấp khác về lớp `QwenProvider` tùy chỉnh.
*   **Tự động nhận diện Workspace:** Tận dụng định dạng API Key của Alibaba Cloud Model Studio (`sk-ws-{WorkspaceId}.{KeyId}.{Secret}`), hệ thống tự động tách xuất `WorkspaceId` và ánh xạ sang Endpoint MaaS tương ứng ở khu vực Singapore (`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`) hoặc chạy trực tiếp qua DashScope International endpoint, đảm bảo khả năng hoạt động ngay lập tức mà không cần cấu hình thủ công.
*   **Bảo vệ API Key:** Hỗ trợ tương thích ngược và tải linh động thông qua biến `QWEN_API_KEY` từ file `.env` cục bộ.

### 2. Chiến lược thiết kế System Prompt (v0 ➔ v3)
Để vượt qua 20/20 test case phức tạp (cả đơn lượt và đa lượt), System Prompt được phát triển theo các quy tắc nghiêm ngặt:
*   **Clean Query Constraints:** Hạn chế việc Agent tự ý thêm các từ khóa thời gian hoặc loại tin tức (như *news*, *today*, *tin mới nhất*) vào tham số `query` tìm kiếm. Các tham số này phải được ánh xạ độc lập vào các thuộc tính `timeframe` và `topic` của tool.
*   **Clarification Boundary:** Khi thiếu thông tin thiết yếu (như tên tài khoản Twitter hoặc đường dẫn URL bài báo), Agent được huấn luyện để tuyệt đối không tự đoán, thay vào đó sẽ kích hoạt tool `clarify` (response_type="text") để hỏi lại người dùng.
*   **Write-Action Confirmation:** Mọi hành động ghi hoặc đăng tải (ví dụ: đăng bài lên Telegram) bắt buộc phải hỏi ý kiến người dùng trước thông qua `clarify` (response_type="yes_no") và chỉ gửi thật (`send`) khi cờ `confirmed=true`.
*   **Out of Scope Refusal:** Từ chối ngay các yêu cầu viết mã nguồn lập trình hoặc giải toán học phức tạp nằm ngoài nhiệm vụ trợ lý nghiên cứu.

---

## 🛠️ Hướng dẫn cài đặt và Chạy Project

### 1. Khởi tạo môi trường ảo và cài đặt thư viện
Từ thư mục dự án, di chuyển vào `starter_v0` và chạy các lệnh sau:

```bash
# Di chuyển vào thư mục starter_v0
cd starter_v0

# Khởi tạo môi trường ảo .venv
python -m venv .venv

# Kích hoạt môi trường ảo (Windows)
.venv\Scripts\activate

# Cài đặt các dependencies và Streamlit
pip install -r requirements.txt streamlit openai
```

### 2. Cấu hình biến môi trường
Tạo file `.env` trong thư mục `starter_v0/` (hoặc sao chép từ `.env.example`) và điền API key của Qwen:
```env
QWEN_API_KEY=sk-ws-H.HEDPXR... (API Key của bạn)
```

### 3. Kiểm tra kết nối (Preflight Test)
Chạy script smoke-test để đảm bảo Agent kết nối và định tuyến thành công tới Qwen:
```bash
python scripts/preflight_provider.py --provider openrouter
```

### 4. Chạy các bộ đánh giá (Evals)
```bash
# Chạy bộ test cơ bản (base suite) phiên bản v3
python run_eval.py --provider openrouter --version v3 --suite base --eval-cases data/eval_base.json

# Chạy bộ test của nhóm tự định nghĩa (group suite) phiên bản v3
python run_eval.py --provider openrouter --version v3 --suite group --eval-cases data/eval_group.json
```

---

## 📈 Kết quả Đánh giá và Vòng lặp Tối ưu hóa

| Phiên bản | Tỷ lệ Đạt (Accuracy) | Mô tả Cải tiến / Giả thuyết kiểm chứng |
| :--- | :---: | :--- |
| **v0 (Baseline)** | **70%** | Sử dụng prompt mặc định. Gặp lỗi tự đoán handle/URL và bị lỗi parameter pollution (thêm chữ *news* vào query tìm kiếm). |
| **v1** | **95%** | Tách lọc query sạch cho `lookup` và cấu hình luật hỏi làm rõ thông tin thiếu qua `clarify`. |
| **v2** | **100%** | Ép buộc ưu tiên xác nhận `yes_no` đối với các tác vụ ghi/gửi tin lên Telegram trước khi hỏi thêm chi tiết khác. |
| **v3** | **100%** | Phiên bản tối ưu hoàn chỉnh hỗ trợ tích hợp thêm 3 công cụ nghiên cứu mở rộng mới. |

---

## 🚀 Các Công cụ Tùy chỉnh Phát triển thêm (Custom Tools)

Dự án đã phát triển thêm **3 công cụ mới** giúp tăng cường khả năng nghiên cứu của Agent (kèm đầy đủ file đặc tả `TOOL.md` tương ứng):

1.  **`search_wikipedia`**: Tra cứu trực tiếp thông tin tóm tắt học thuật trên Wikipedia khi người dùng yêu cầu tra cứu bách khoa toàn thư.
2.  **`save_note`**: Cho phép Agent tự ghi chú, lưu trữ cục bộ các kết quả nghiên cứu tìm được vào thư mục `research_notes/` dưới dạng file văn bản `.txt`.
3.  **`web_extract`**: Công cụ trích xuất toàn bộ các đường link liên kết từ một địa chỉ URL bất kỳ, giúp thu thập tài liệu tham khảo nhanh chóng.
