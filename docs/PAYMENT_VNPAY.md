# VNPay: sandbox, đối soát và triển khai production

Ứng dụng tạo đơn và giữ tồn kho trong transaction SQLite, sau đó chuyển khách sang VNPay với số tiền cuối cùng đã tính ở máy chủ. Phản hồi được kiểm tra chữ ký HMAC-SHA512, mã merchant, mã tiền VND, mã tham chiếu và số tiền. Trang Return dùng để báo kết quả cho khách; IPN là thông báo server-to-server và phải được khai báo trong cổng quản trị merchant.

## 1. Kiểm thử sandbox

Tạo merchant sandbox VNPay và đặt biến môi trường trước khi chạy ứng dụng:

```bash
export FLASK_SECRET_KEY="chuoi-ngau-nhien-dai-va-bi-mat"
export VNPAY_TMN_CODE="ma-merchant-do-VNPay-cap"
export VNPAY_HASH_SECRET="chuoi-bi-mat-do-VNPay-cap"
export VNPAY_RETURN_URL="https://ten-mien-cong-khai/payment/vnpay/return"
export VNPAY_PAYMENT_URL="https://sandbox.vnpayment.vn/paymentv2/vpcpay.html"
```

Trong cổng merchant sandbox, đặt IPN URL thành `https://ten-mien-cong-khai/payment/vnpay/ipn`. Cả Return URL và IPN URL phải truy cập được từ Internet; `localhost` không nhận được callback từ VNPay. Có thể dùng một tunnel HTTPS trong giai đoạn phát triển.

Ứng dụng mặc định dùng URL thanh toán sandbox nếu không đặt `VNPAY_PAYMENT_URL`. Không dùng thông tin merchant sandbox để nhận tiền thật.

## 2. Chuyển sang production

Chỉ chuyển sau khi VNPay cấp merchant production, credentials production, thông tin kết nối chính thức và xác nhận website/callback. Đổi URL cổng thanh toán sang URL production được ghi trong tài liệu merchant mà VNPay cấp, cập nhật cả hai callback thành domain HTTPS thật, đặt `APP_ENV=production`, `FLASK_SECRET_KEY` bí mật và bật cookie bảo mật bằng HTTPS. Không commit credentials vào Git hoặc ZIP.

Khi chưa có merchant production và callback HTTPS hoạt động, tùy chọn thanh toán trực tuyến sẽ không hiển thị và website không ghi đơn là đã thanh toán. Tiền được quyết toán theo cấu hình merchant và hợp đồng của chủ cửa hàng với VNPay/ngân hàng; mã nguồn không thể tự chuyển tiền tới một tài khoản ngân hàng nếu chưa được cấp cấu hình đó.

## 3. Kiểm tra trước khi mở bán

- Thực hiện giao dịch sandbox thành công và thất bại; kiểm tra Return lẫn IPN, callback lặp lại, sai chữ ký và sai số tiền.
- Kiểm tra số tiền trên cổng thanh toán bằng `invoices.tong_tien`, là tổng tiền sau voucher được máy chủ xác thực.
- Đối soát giao dịch trong cổng merchant với `payment_attempts.gateway_ref`, `transaction_no` và mã đơn hàng.
- Sao lưu `database/store.db` trước khi chạy bản cập nhật lần đầu.

Callback thành công đến sau khi đơn đã hủy sẽ được ghi nhận để cửa hàng đối soát; cần xử lý thủ công nếu khoản tiền đã nhận nhưng hàng đã hoàn về kho.
