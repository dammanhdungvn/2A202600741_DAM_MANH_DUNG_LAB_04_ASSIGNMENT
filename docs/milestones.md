# Lịch trình Phát triển và Tối ưu hóa (Milestones) - Research Agent

Lịch trình này định hình các bước triển khai chi tiết nhằm đo đạc và cải tiến liên tục chất lượng của Agent qua từng vòng lặp.

## Cột mốc 1: Thiết lập Môi trường & Smoke-test (Qwen Integration)
*   Tạo môi trường ảo `.venv` và cài đặt các thư viện cần thiết.
*   Viết mã nguồn `QwenProvider` và định tuyến lại hàm khởi tạo provider.
*   Chạy thử nghiệm preflight bằng script `scripts/preflight_provider.py` để xác nhận kết nối API Qwen thành công và nhận diện được cấu trúc trả về.

## Cột mốc 2: Chạy Baseline (Version v0)
*   Thực hiện chạy bộ test đánh giá cơ bản `eval_base.json` với cấu hình system prompt và tool descriptions ban đầu.
*   Ghi nhận kết quả độ chính xác (accuracy) làm mốc so sánh baseline.
*   Phân tích các trường hợp thất bại (failures) từ log chạy để tìm ra nguyên nhân (chọn sai tool, truyền sai tham số, không hỏi lại...).

## Cột mốc 3: Thiết lập Vòng lặp Cải tiến (Version v1 -> v3)
*   **Version v1:** Tập trung giải quyết các lỗi định tuyến cơ bản (ví dụ: map tên Sam Altman thành handle `sama`, phân biệt `social_search` và `timeline`).
*   **Version v2:** Tập trung vào các tham số giới hạn (`limit`, `timeframe`, `search_type`) và biên giới hạn (out of scope, từ chối giải toán/code).
*   **Version v3:** Tập trung hoàn thiện các kịch bản multi-turn phức tạp (nhớ ngữ cảnh từ các lượt chat trước, đính chính số lượng hoặc tài khoản, đổi tool giữa các lượt) và yêu cầu xác nhận trước khi gửi (`confirmed=true`).
*   Cập nhật đầy đủ file lịch sử cải tiến `artifacts/version_log.csv` sau mỗi lượt chạy.

## Cột mốc 4: Phát triển Công cụ Mới (Custom Tool Integration)
*   Viết thêm ít nhất 1 công cụ mới (ví dụ: `paper_search_custom` hoặc `web_extract`) giúp mở rộng khả năng nghiên cứu của Agent.
*   Đăng ký tool trong `tools/__init__.py`, khai báo mô tả trong `artifacts/tools.yaml`.
*   Viết tài liệu hướng dẫn sử dụng công cụ đó dưới dạng `TOOL.md`.

## Cột mốc 5: Bổ sung Case Đánh giá Nhóm & Chạy Đánh giá
*   Tạo thêm 10 ca kiểm thử trong `data/eval_group.json` (bao gồm 5 single-turn và 5 multi-turn) tập trung kiểm tra các hành vi nâng cao.
*   Chạy đánh giá version v3 trên cả hai suite: `base` và `group`.

## Cột mốc 6: Xây dựng Giao diện Streamlit & Dà Soát
*   Hoàn thiện mã nguồn ứng dụng `app.py`.
*   Chạy thử nghiệm giao diện local, tương tác trực tiếp với Qwen qua khung chat để kiểm tra tính sinh động và độ chính xác của phản hồi.
*   Dà soát và hoàn thiện báo cáo `artifacts/REPORT.md`.
