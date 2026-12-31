# Chương 11 · Dịch vụ REST quản lý đơn hàng

**INT1405 · Giữa kỳ** · [Mã nguồn](code/) · [Hướng dẫn](code/README.md) · [Đặc tả OpenAPI](code/openapi.yaml)

| Thông tin | Nội dung |
| --- | --- |
| Trường | Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh |
| Khoa | Công nghệ Thông tin 2 |
| Học phần | INT1405 Hệ thống Phân tán |
| Sinh viên | Lê Tiến Hưng |
| Mã sinh viên | N23DCCN023 |
| Email trường | [n23dccn023@student.ptithcm.edu.vn](mailto:n23dccn023@student.ptithcm.edu.vn) |

## Yêu cầu bài tập

Thiết kế API quản lý đơn hàng bằng Flask, tài liệu OpenAPI và xác thực JWT. Hỗ trợ GET, POST, PUT, DELETE. Cung cấp liên kết HATEOAS theo trạng thái cho các thao tác thanh toán, hủy và giao hàng. Trả mã HTTP phù hợp với thao tác không hợp lệ.

## Dữ liệu và kịch bản mẫu

Demo khởi động máy chủ HTTP cục bộ, tạo đơn mẫu, cập nhật, thanh toán, giao hàng, hủy và xóa theo từng tình huống.

## Cài đặt và chạy

Python 3.10 trở lên. Tạo môi trường riêng và cài thư viện trong requirements.txt. Tải hoặc clone kho mã nguồn. Mở PowerShell tại thư mục gốc của repo và chạy các lệnh sau.

```powershell
cd code
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe demo.py
```

## Kết quả thực thi

Thiếu thông tin xác thực trả 401. Tạo đơn trả 201. Xóa đơn đã thanh toán trả 409. Xóa thành công trả 204 và truy vấn lại trả 404.

![Kết quả chạy chương 11](minh_chung/ket-qua.png)

[Xem toàn bộ đầu ra của chương trình](minh_chung/ket-qua.txt)

## Đối chiếu tiêu chí và minh chứng

Đối chiếu [OpenAPI 3.0.3](code/openapi.yaml) với các dòng HTTP trong nhật ký. Tài nguyên /api/v1/orders và từng đơn hỗ trợ các thao tác tương ứng GET, POST, PUT và DELETE. JWT bảo vệ truy cập. Các liên kết _links phụ thuộc trạng thái đơn. Bộ kiểm thử xác minh đặc tả YAML, truy cập thiếu xác thực, các chuyển trạng thái hợp lệ và yêu cầu bị từ chối.

## Kiểm thử tự động

Sau khi cài đặt, chạy trong thư mục `code` của chương. Bộ [kiểm thử](code/test_orders_api.py) gồm 4 trường hợp. Kết quả mong đợi là `OK`.

```powershell
.venv/Scripts/python.exe -m unittest -v
```
