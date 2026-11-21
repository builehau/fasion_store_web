# Kích hoạt thanh toán QR qua ngân hàng

Website tạo QR theo đúng số tiền cuối cùng của đơn và một mã nội dung riêng cho từng lần thanh toán. Đơn chỉ chuyển sang đã cọc/đã thanh toán khi webhook SePay có xác thực báo giao dịch tiền vào đúng tài khoản, đúng mã và đúng số tiền. Trang QR chỉ hiển thị trạng thái đang chờ; thao tác quay lại trang hoặc nút bấm của khách không thể tự xác nhận thanh toán.

## Cần cấu hình trước khi mở thanh toán

1. Đăng ký và xác minh tài khoản SePay, liên kết tài khoản Techcombank của cửa hàng `41020050000` trong trang quản trị SePay.
2. Tạo API key webhook bí mật và cấu hình SePay gửi giao dịch tiền vào tới URL HTTPS công khai:

   `https://TEN-MIEN-CUA-HANG/payment/sepay/webhook`

3. Cấu hình webhook gửi header `Authorization: Apikey <API_KEY>` và payload có mã giao dịch, số tài khoản nhận, loại giao dịch, số tiền, cùng mã/nội dung chuyển khoản. Chỉ bật webhook giao dịch vào tài khoản.
4. Khai báo các biến môi trường trên máy chủ Flask, không đưa API key vào Git hay HTML:

   ```text
   SEPAY_WEBHOOK_API_KEY=<API key webhook>
   SEPAY_WEBHOOK_ENABLED=0
   SEPAY_BANK_ACCOUNT=41020050000
   SEPAY_BANK_CODE=TCB
   SEPAY_ACCOUNT_NAME=<tên chủ tài khoản, tùy chọn>
   ```

5. Gửi thử một khoản nhỏ và xác nhận log webhook, số tiền, mã thanh toán, thông báo khách hàng và trạng thái đơn trước khi nhận đơn thật. Khi webhook đã xác nhận đầu cuối, đặt `SEPAY_WEBHOOK_ENABLED=1` rồi khởi động lại ứng dụng. URL `localhost` không nhận được webhook; cần domain HTTPS đang hoạt động.

Tài khoản số `41020050000` được lấy từ thông tin chủ shop cung cấp. Ứng dụng không thể tự xác minh quyền sở hữu hoặc nhận sự kiện ngân hàng chỉ từ số tài khoản. SePay phải liên kết đúng tài khoản và gửi webhook đến máy chủ đang chạy thì xác nhận tự động mới hoạt động.

## Quy tắc đơn hàng

- COD: khách chuyển trước 35.000đ. Webhook khớp sẽ xác nhận đơn; 35.000đ được trừ khỏi tổng đơn và phần còn lại thu khi giao hàng.
- Thanh toán QR toàn bộ: QR chứa tổng tiền sau voucher. Webhook chỉ xác nhận khi số tiền vào khớp chính xác.
- Đơn chờ thanh toán quá 30 phút được hủy và tồn kho được hoàn. Giao dịch đến muộn được ghi nhận để cửa hàng đối soát.
- QR thanh toán là QR chuyển tiền ngân hàng. Mã Code128 trên sản phẩm chỉ là mã nhận diện hàng hóa để tra cứu/quản lý kho, không phải QR thanh toán.

## Tham khảo nhà cung cấp

- [Hướng dẫn tạo QR và thanh toán SePay](https://developer.sepay.vn/en/sepay-webhooks/tao-qr-va-form-thanh-toan)
- [Luồng xác nhận giao dịch và IPN SePay](https://developer.sepay.vn/en/cong-thanh-toan/gioi-thieu)
- [Công cụ quản lý thu tiền Techcombank](https://techcombank.com/en/household-and-small-enterprise/household/revenue-management)
