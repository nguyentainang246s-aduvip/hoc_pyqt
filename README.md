# 🖥️ Hệ Thống Cảnh Báo Thông Minh (PyQt5 & YOLOv8)

Chào mừng bạn đến với **Hệ thống Cảnh báo Thông minh** — một ứng dụng Python hiện đại, kết hợp sức mạnh của trí tuệ nhân tạo **YOLOv8** (Computer Vision) và giao diện đồ họa **PyQt5** trực quan để phát hiện và cảnh báo các mối nguy hiểm trong thời gian thực.

Dự án được thiết kế theo mô hình đa luồng (`QThread`), giúp xử lý AI mượt mà và không gây giật lag hoặc đóng băng giao diện người dùng (GUI).

---

## ✨ Các Tính Năng Nổi Bật

*   **👁️ Nhận diện thời gian thực (Real-time Detection):** Kết nối webcam hoặc camera IP thông qua thư viện OpenCV và xử lý hình ảnh trực tiếp bằng mô hình YOLOv8 của Ultralytics.
*   **⏳ Bộ lọc báo động giả thông minh:** Chỉ kích hoạt cảnh báo khi phát hiện vật thể nguy hiểm liên tục trong vòng **5 giây**, giúp giảm thiểu tối đa các tình huống báo động nhầm.
*   **🔊 Cảnh báo âm thanh:** Tự động phát âm thanh cảnh báo tần số cao (`winsound.Beep`) khi xác định có mối nguy hiểm thực sự.
*   **🌐 Đồng bộ hóa API đám mây:** Chụp ảnh bằng chứng (`temp_alert.jpg`) và thực hiện gửi thông tin cảnh báo (bao gồm Token thiết bị, vị trí xảy ra sự cố) tới RESTful API của máy chủ Django.
*   **🎨 Giao diện Dark-mode sang trọng:** Thiết kế giao diện hiện đại sử dụng bảng màu **Catppuccin** đẹp mắt, bo góc tinh tế và tích hợp hiệu ứng hover sinh động cho nút bấm.
*   **⚡ Windows DLL Error Mitigation:** Tối ưu hóa thứ tự nạp thư viện đầu file giúp loại bỏ triệt để lỗi `WinError 1114` (phổ biến khi chạy PyTorch kết hợp PyQt5 trên hệ điều hành Windows).

---

## 📂 Cấu Trúc Dự Án

```text
hoc_pyqt/
├── detection.py              # Luồng phụ (QThread) chứa logic xử lý AI, OpenCV & API
├── detection_window.py       # Luồng giao diện chính (QMainWindow) kết nối và hiển thị
├── detection_window.ui       # File giao diện được thiết kế bằng Qt Designer
├── yolov8n.pt                # Trọng số mô hình YOLOv8 Nano mặc định
├── temp_alert.jpg            # Ảnh chụp bằng chứng khi phát hiện mối nguy hiểm (sinh tự động)
└── README.md                 # Tài liệu hướng dẫn sử dụng dự án
```

---

## 🛠️ Hướng Dẫn Cài Đặt

### 1. Yêu cầu hệ thống
*   Hệ điều hành: Windows 10/11 (Hoặc macOS/Linux - lưu ý phần âm thanh `winsound`).
*   Python từ 3.8 đến 3.11.

### 2. Cài đặt các thư viện cần thiết
Mở Terminal hoặc Command Prompt tại thư mục dự án và chạy lệnh sau để cài đặt các package phụ thuộc:

```bash
pip install ultralytics opencv-python PyQt5 requests
```

---

## 🚀 Hướng Dẫn Vận Hành & Kiểm Thử

### 1. Khởi chạy ứng dụng
Chạy file giao diện chính của hệ thống:

```bash
python detection_window.py
```

### 2. Cách kiểm thử cơ chế cảnh báo (Testing)
Để hỗ trợ việc kiểm tra tính năng mà không cần đốt lửa thực tế:
*   Mô hình mặc định `yolov8n.pt` đang được cấu hình sử dụng lớp **`cell phone` (Điện thoại di động)** để làm vật thể nguy hiểm giả lập.
*   **Cách test:**
    1. Đưa camera hướng vào khuôn mặt hoặc môi trường xung quanh (Hệ thống sẽ chạy bình thường và không có báo động).
    2. Đưa một chiếc **điện thoại di động** trước camera.
    3. Bạn sẽ thấy một khung màu đỏ bao quanh chiếc điện thoại với nhãn `cell phone`.
    4. Giữ điện thoại trước camera liên tục trong **5 giây**. Sau 5 giây, hệ thống sẽ:
        *   Phát âm thanh **Báo động (Beep)** từ loa máy tính.
        *   Lưu một ảnh bằng chứng tên `temp_alert.jpg` trong thư mục dự án.
        *   Thực hiện gửi dữ liệu cảnh báo tới API Server giả định.

---

## 🔍 Chi Tiết Kỹ Thuật Quan Trọng

### 1. Kiến trúc Đa luồng (Multi-threading)
Nếu chạy mô hình AI trực tiếp trên luồng giao diện (Main Thread), việc xử lý khung hình của YOLOv8 sẽ chiếm trọn tài nguyên CPU/GPU khiến giao diện bị đơ. Dự án giải quyết triệt để vấn đề này bằng lớp `Detection` kế thừa từ `QThread`:
*   Luồng phụ liên tục đọc webcam, chạy model dự đoán và phát tín hiệu `changePixmap(QImage)`.
*   Luồng chính kết nối tín hiệu này vào hàm `setImage` để cập nhật widget `camera_label` mượt mà ở tốc độ ~30 FPS.

### 2. Khắc phục lỗi `WinError 1114: A dynamic link library (DLL) initialization routine failed`
Khi sử dụng PyTorch (bên trong Ultralytics) kết hợp với PyQt5 trên môi trường Windows, thi thoảng bạn sẽ gặp lỗi sập app ngay lập tức do xung đột nạp DLL động. 
*   **Giải pháp:** Luôn `import ultralytics` hoặc file chứa nó (`detection.py`) ở **dòng đầu tiên** của file chạy chính (`detection_window.py`), trước khi import bất cứ module nào của `PyQt5`.

---

## 📈 Kế Hoạch Nâng Cấp Trong Tương Lai

1.  **Huấn luyện Model Lửa & Khói (Custom Dataset):** Thay thế file `yolov8n.pt` bằng file trọng số tự train `best.pt` chuyên biệt để nhận diện hỏa hoạn.
2.  **Hoàn thiện Django Backend Integration:** Cấu hình đúng đường dẫn API URL thực tế tại biến `self.api_url` trong file `detection.py` để đồng bộ dữ liệu sự kiện lên hệ thống quản trị tập trung.
3.  **Tích hợp thông báo đa kênh:** Gửi tin nhắn cảnh báo hỏa hoạn ngay lập tức qua Telegram Bot, SMS hoặc Email cho quản trị viên.
