# Netflix Login Automation

Ứng dụng dòng lệnh này sử dụng Selenium WebDriver để mở Google Chrome và đăng nhập vào Netflix bằng tài khoản có sẵn.

## Yêu cầu

- Python 3.9+
- [Google Chrome](https://www.google.com/chrome/) đã được cài đặt
- [ChromeDriver](https://chromedriver.chromium.org/downloads) tương thích với phiên bản Chrome hiện tại
- Thư viện Python: `selenium`

Cài đặt Selenium:

```bash
pip install selenium
```

## Cách sử dụng

1. Đặt thông tin đăng nhập Netflix trong biến môi trường:

   ```bash
   export NETFLIX_EMAIL="example@email.com"
   export NETFLIX_PASSWORD="your_password"
   ```

   hoặc truyền trực tiếp qua tham số dòng lệnh `--email` và `--password`.

2. Chạy script:

   ```bash
   python netflix_login.py --profile "Tên hồ sơ" 
   ```

   Các tuỳ chọn khác:

   - `--headless`: chạy Chrome ở chế độ headless (ẩn cửa sổ).
   - `--profile`: tự động chọn hồ sơ sau khi đăng nhập (tùy chọn).

## Ghi chú bảo mật

Không nên lưu mật khẩu Netflix trực tiếp trong mã nguồn. Sử dụng biến môi trường hoặc các công cụ quản lý bí mật để bảo vệ thông tin đăng nhập.
