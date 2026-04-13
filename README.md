# Video to Audio Converter 🎬 ➔ 🎵

**Video to Audio Converter** là một phần mềm mã nguồn mở nhẹ nhàng, được xây dựng bằng Python và giao diện Tkinter, giúp bạn trích xuất âm thanh từ video một cách nhanh chóng và dễ dàng. Ứng dụng hỗ trợ chuyển đổi hàng loạt, cho phép bạn xử lý cùng lúc nhiều video chỉ với vài cú nhấp chuột.

## 🌟 Tính năng chính

- 🚀 **Chuyển đổi hàng loạt:** Thêm nhiều video và chuyển đổi tất cả cùng một lúc.
- 🎼 **Đa dạng định dạng:** Hỗ trợ xuất ra các định dạng phổ biến: **MP3, WAV, AAC, FLAC, OGG**.
- 🛠️ **Tùy chỉnh linh hoạt:** Thay đổi bitrate (từ 64k đến 320k) để tối ưu dung lượng và chất lượng.
- 📊 **Theo dõi tiến độ:** Giao diện trực quan với thanh tiến trình và nhật ký hệ thống (log) chi tiết.
- ⚡ **Hiệu suất cao:** Sử dụng đa luồng (multi-threading) giúp ứng dụng hoạt động mượt mà, không bị treo khi đang xử lý.
- 🔍 **Tự động kiểm tra:** Tự động phát hiện xem hệ thống đã cài đặt FFmpeg hay chưa.

## 📸 Giao diện ứng dụng
![alt text](image.png)

## 📦 Tải bản cài đặt (Releases)

Nếu bạn là người dùng cuối và không muốn cài đặt môi trường lập trình, bạn có thể tải bản thực thi (`.exe`) đã được đóng gói sẵn.

👉 **[Tải xuống phiên bản mới nhất tại đây](../../releases)**

*Lưu ý: Phần mềm yêu cầu **FFmpeg** để hoạt động. Nếu bạn dùng bản `.exe`, hãy đảm bảo máy tính đã được cài đặt FFmpeg.*

## 🛠️ Yêu cầu & Cài đặt (Dành cho Developer)

Nếu bạn muốn chạy mã nguồn trực tiếp:

1. **Yêu cầu:** 
   - Python 3.x
   - **FFmpeg** (Bắt buộc - Phải được thêm vào PATH hệ thống)
2. **Thư viện:** Ứng dụng chỉ sử dụng thư viện tiêu chuẩn của Python (`tkinter`), không cần cài thêm `pip`.
3. **Chạy ứng dụng:**
   ```bash
   python main.py
   ```

## 📝 Cách sử dụng

1. Nhấn **Chọn Video** để thêm các file cần chuyển đổi.
2. Chọn **Định dạng** và **Bitrate** mong muốn ở khung Cài đặt.
3. Chọn thư mục lưu file tại mục **Lưu tại**.
4. Nhấn **▶ Bắt Đầu Chuyển Đổi** và chờ đợi trong giây lát.

## 📄 Giấy phép (License)
Dự án được chia sẻ miễn phí với mục đích học tập, chia dẻ cộng đồng. Sử dụng lõi xử lý mạnh mẽ của **FFmpeg**.
