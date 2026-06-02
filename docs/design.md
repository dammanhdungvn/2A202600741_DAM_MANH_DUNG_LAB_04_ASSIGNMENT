# Tài liệu Thiết kế Kỹ thuật (Design) - Research Agent with Qwen Integration

Tài liệu này thiết lập kiến trúc hệ thống và cách tích hợp mô hình Qwen (`qwen3.6-flash`) để đáp ứng các yêu cầu kiểm thử và vận hành thực tế.

## 1. Kiến trúc Tích hợp Qwen API

Do Qwen API hỗ trợ giao diện tương thích hoàn toàn với OpenAI Chat Completions (qua DashScope endpoint), chúng ta sẽ tận dụng thư viện `openai` và thiết kế một provider riêng tên là `QwenProvider`.

### 1.1 Sơ đồ Tích hợp và Định tuyến Provider

```mermaid
graph TD
    UserRequest[Yêu cầu từ Script Eval / Chat / UI] --> MakeProvider[make_provider]
    MakeProvider -->|Bất kể provider nào| QwenProv[QwenProvider]
    QwenProv -->|Đọc QWEN_API_KEY từ env| Client[OpenAI Client]
    Client -->|Base URL: DashScope| AliyunAPI[DashScope API: https://dashscope.aliyuncs.com/compatible-mode/v1]
    AliyunAPI -->|Model: qwen3.6-flash| RunModel[Qwen 3.6 Flash]
```

### 1.2 Chi tiết lớp `QwenProvider`
*   **Kế thừa:** Kế thừa từ `OpenAIProvider` trong `providers/openai_provider.py`.
*   **Khởi tạo:**
    ```python
    class QwenProvider(OpenAIProvider):
        def __init__(self) -> None:
            super().__init__(
                api_key_env="QWEN_API_KEY",
                base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
                default_model="qwen3.6-flash"
            )
    ```
*   **Ánh xạ trong `make_provider`:**
    Tất cả các lời gọi khởi tạo provider (`openai`, `openrouter`, `anthropic`, `gemini`) sẽ được ép buộc trả về thực thể của `QwenProvider`. Điều này đảm bảo tính tương thích và bảo vệ API key của người dùng.

---

## 2. Thiết lập Môi trường và Dependencies

Để hệ thống hoạt động ổn định trên môi trường Windows:
1.  **Tạo Virtual Environment:** Tạo thư mục `.venv` trong thư mục `starter_v0` bằng lệnh:
    `python -m venv .venv`
2.  **Cài đặt Dependencies:**
    *   Sử dụng pip trong `.venv` để cài đặt các thư viện từ `requirements.txt`.
    *   Cài thêm thư viện `streamlit` cho giao diện người dùng.
3.  **Tải file `.env`:**
    *   Hệ thống sẽ tải file `.env` chứa `QWEN_API_KEY` từ thư mục gốc hoặc thư mục `starter_v0/` thông qua `load_lab_env`.

---

## 3. Thiết kế Thiết lập Đánh giá (Evaluation System)

Mô hình Qwen sẽ được đánh giá qua ba bộ kiểm thử chính:
1.  **`eval_base.json`**: Bộ câu hỏi cố định gồm 14 câu đơn và 6 câu đa lượt tương tác.
2.  **`eval_group.json`**: Bộ câu hỏi do đội phát triển tự viết thêm (tối thiểu 10 câu: 5 single-turn và 5 multi-turn) để thử nghiệm tính năng biên.
3.  **`eval_research_extension.json`**: Bộ kiểm thử mở rộng cho nghiên cứu.

---

## 4. Thiết kế Ứng dụng Giao diện Streamlit (Streamlit UI)

Giao diện Web được phát triển trong `starter_v0/app.py` sử dụng thư viện Streamlit nhằm cung cấp trải nghiệm live-chat với Agent:
*   **State Management:** Duy trì danh sách tin nhắn (`st.session_state.messages`) cho multi-turn conversation.
*   **Agent Initialization:** Khởi tạo `ResearchAgent` sử dụng `make_provider("openai")` (được định tuyến tới Qwen) và cấu hình `system_prompt.md` cùng `tools.yaml`.
*   **UI Components:**
    *   Khung chat trực quan hỗ trợ markdown.
    *   Hiển thị quá trình gọi tool (Tool Calls) và kết quả của tool ngay trong khung chat bằng các khối Expander để người dùng theo dõi hoạt động nội bộ của Agent.
    *   Hỗ trợ tương tác với các yêu cầu xác nhận (ví dụ: nút Yes/No khi Agent gọi tool `clarify` để xác nhận gửi tin Telegram).
