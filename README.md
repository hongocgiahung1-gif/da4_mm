# MovieMatch · DA4

Ứng dụng gợi ý phim dựa trên [MovieLens Latest Small](https://grouplens.org/datasets/movielens/latest/) của GroupLens. Dữ liệu được tải riêng theo điều kiện trong README của bộ dữ liệu.

## Chạy từ thư mục dự án bằng PowerShell với Python 3.12

    curl.exe -fL https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.120.1/dist/umd/supabase.js -o frontend/supabase.js
    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m backend.train
    .venv\Scripts\python run.py

Mở http://127.0.0.1:8405 và chọn phim. API tại http://127.0.0.1:8404/docs. Ctrl+C để dừng. Có thể chạy riêng hai tiến trình thay cho run.py trong hai terminal sau khi kích hoạt môi trường.

    python -m uvicorn backend.main:app --port 8404
    python -m http.server 8405 --bind 127.0.0.1 --directory frontend

## Mô hình và lưu trữ

Huấn luyện ngoại tuyến trừ trung bình từng người trên toàn bộ đánh giá, lọc phim có ít nhất 10 lượt, chuẩn hóa L2 từng vector phim và tính cosine theo khối trên ma trận thưa. Trong 60 ứng viên, giữ điểm dương có ít nhất 3 người chung, nhân min(n/10,1), lưu tối đa 20 kết quả. Tags hỗ trợ tìm kiếm. Điểm tương đồng không phải xác suất.

Mặc định dùng da4.db. Để dùng PostgreSQL, đặt DA4_DATABASE_URL cho cả huấn luyện và API vào database riêng. Chạy lại huấn luyện thay toàn bộ nội dung hai bảng da4_movies và da4_edges. Không commit thông tin kết nối.

## Render và Supabase

[Website](https://da4-mm-hgh.onrender.com/) · [Trạng thái API](https://da4-mm-hgh-api.onrender.com/health)

Render đồng bộ render.yaml từ main. Static Site tự cài thư viện Supabase, Web Service dựng SQLite từ MovieLens trong bước build. Không sửa dữ liệu trên ổ tạm của Render.

Chọn Đăng ký, xác nhận email nếu được yêu cầu và đăng nhập. Supabase quản lý tài khoản. Phim yêu thích của tài khoản được lưu tại public.da4_favorites trên Supabase. Khi đăng nhập, trình duyệt nhập danh sách cũ theo ID người dùng và xóa bản cũ sau khi đồng bộ thành công. Khách chỉ lưu trong sessionStorage của tab và dùng API /guest/movies. Khi đổi dự án Supabase, chạy backend/favorites.sql một lần trong SQL Editor trước khi sử dụng. API yêu cầu Bearer token cho /movies và /movies/{id}/similar. /config chỉ trả URL Supabase và khóa publishable công khai. Không đưa khóa bí mật hay service_role vào frontend hoặc Git.

Muốn đổi dự án Auth, đặt SUPABASE_URL và SUPABASE_PUBLISHABLE_KEY ở backend và đặt Site URL của Supabase thành URL frontend. Nếu đổi tên dịch vụ backend, cập nhật api trong frontend/index.html.
