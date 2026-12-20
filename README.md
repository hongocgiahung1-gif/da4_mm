# MovieMatch · DA4

Ứng dụng gợi ý phim dựa trên [MovieLens Latest Small](https://grouplens.org/datasets/movielens/latest/) của GroupLens. Dữ liệu được tải riêng theo điều kiện trong README của bộ dữ liệu.

## Chạy từ thư mục dự án bằng PowerShell với Python 3.12

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m backend.train
    .venv\Scripts\python run.py

Mở http://127.0.0.1:8405 và chọn phim. API tại http://127.0.0.1:8404/docs. Ctrl+C để dừng. Có thể chạy riêng hai tiến trình thay cho run.py trong hai terminal sau khi kích hoạt môi trường.

    python -m uvicorn backend.main:app --port 8404
    python -m http.server 8405 --bind 127.0.0.1 --directory frontend

## Mô hình và lưu trữ

Huấn luyện ngoại tuyến trừ trung bình từng người trên toàn bộ đánh giá, lọc phim có ít nhất 10 lượt, chuẩn hóa L2 từng vector phim và tính cosine theo khối trên ma trận thưa. Trong 60 ứng viên, giữ điểm dương có ít nhất 3 người chung, nhân min(n/10,1), lưu tối đa 20 kết quả. Tags hỗ trợ tìm kiếm. Điểm tương đồng không phải xác suất.

Mặc định dùng da4.db. Để dùng PostgreSQL, đặt DA4_DATABASE_URL cho cả huấn luyện và API vào database riêng. Chạy lại huấn luyện thay toàn bộ nội dung hai bảng da4_movies và da4_edges. Không commit thông tin kết nối. Nếu triển khai Render, chạy huấn luyện cục bộ với URL ngoài của PostgreSQL, cấu hình URL nội bộ cho API, chạy uvicorn backend.main:app --host 0.0.0.0 --port $PORT và xuất bản frontend dạng static site sau khi đổi hằng api trong index.html sang HTTPS của backend. Poster tải từ MetaHub theo IMDb ID, có bìa chữ dự phòng.
