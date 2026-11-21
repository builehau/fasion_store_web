# H-Menswear

Website bán hàng và quản lý cửa hàng thời trang nam, dùng Flask, SQLite, HTML/CSS và JavaScript.

## Chạy cục bộ

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Mở `http://127.0.0.1:5000`. Khi khởi động, ứng dụng tự chạy migration SQLite để bổ sung schema cần thiết và chuẩn hóa tồn kho size. Hãy sao lưu `database/store.db` trước lần chạy bản cập nhật đầu tiên.

## Chức năng đã có

- Cửa hàng thích ứng với điện thoại và máy tính, danh mục, bộ lọc, tìm kiếm và phân trang.
- Đề xuất sản phẩm theo lịch sử xem, thời gian xem, tìm kiếm, thương hiệu, danh mục, yêu thích và đơn đã thanh toán; kết quả cá nhân hóa được xếp trước phần còn lại của danh mục.
- Trợ lý phối đồ theo dịp mặc, danh mục, ngân sách và size tham khảo; size được ghi rõ là ước lượng vì danh mục hiện chưa lưu số đo từng sản phẩm.
- Giỏ hàng và đặt hàng kiểm tra giá, size, tồn kho, voucher, địa chỉ người nhận và tổng tiền ở máy chủ; trừ/hoàn tồn kho trong transaction.
- COD thu cọc QR 35.000đ trước khi xác nhận đơn; QR toàn bộ nhận đúng tổng tiền sau voucher. SePay webhook xác thực chuyển khoản, chống ghi nhận giao dịch lặp và chỉ đánh dấu đã thanh toán khi tiền vào khớp.
- Giao hàng hiển thị khoảng ngày ước tính theo vùng tính từ kho Hà Nội. Khách hàng có điểm tích lũy theo số tiền đã thanh toán và số đơn mua lại.
- Barcode Code128 là mã định danh sản phẩm có thể quét để tra cứu trong trang quản lý kho; mã thanh toán ngân hàng là QR riêng theo đơn.
- Quản lý sản phẩm, giá vốn, tồn kho theo size, đơn hàng, voucher, nhân viên, khách hàng, doanh thu, báo cáo và tín hiệu nhu cầu nhập hàng.
- Giá vốn lịch sử chưa có trong dữ liệu cũ được giữ là chưa biết; báo cáo không tự lấy giá vốn hiện tại để giả định lợi nhuận quá khứ.

## Thanh toán trực tuyến

Xem [docs/PAYMENT_SEPAY.md](docs/PAYMENT_SEPAY.md) để liên kết Techcombank, khai báo biến môi trường và cấu hình webhook HTTPS công khai. Tài khoản thật và API key chưa thể tự kích hoạt từ mã nguồn; cho tới khi SePay liên kết đúng tài khoản và webhook hoạt động, checkout sẽ khóa tạo đơn để tránh nhận chuyển khoản mà không tự xác nhận được. Tích hợp VNPay cũ vẫn được giữ lại cho đơn lịch sử/luồng hỗ trợ.

## Ảnh sản phẩm

Tất cả 60 SKU hiện có ảnh tham khảo theo danh mục. Ảnh lấy từ URL CDN của Pexels theo lựa chọn tạm thời của chủ shop; chúng không xác nhận đúng màu/họa tiết của từng SKU. Xem [docs/PRODUCT_IMAGES.md](docs/PRODUCT_IMAGES.md) để biết nguồn và thay ảnh bằng hình sản phẩm thật.

## Phần thử đồ

Trang chi tiết có nút “Thử đồ online” và thông báo tính năng đang cập nhật/chưa khả dụng. Thử đồ 3D qua camera chưa được triển khai.

## Kiểm tra đã thực hiện

Mã Python đã qua kiểm tra cú pháp. Trên bản sao SQLite, Flask test client đã kiểm tra thông tin giao hàng bắt buộc, QR cọc COD 35.000đ, xác nhận webhook đúng tài khoản/mã/số tiền, từ chối số tiền sai, chống webhook lặp, thanh toán toàn bộ QR, hoàn tất COD, ghi điểm một lần và render các trang mua hàng/quản trị. Đây là kiểm thử webhook giả lập; chưa có giao dịch ngân hàng thật vì shop cần tự liên kết SePay và cấu hình webhook theo [hướng dẫn](docs/PAYMENT_SEPAY.md).
