# =====================================================================
# MẸO TRÁNH LỖI WinError 1114 TRÊN WINDOWS:
# Nhập Detection (chứa YOLO và PyTorch) lên đầu tiên trước mọi thư viện PyQt5
# giúp tránh hoàn toàn lỗi nạp DLL động khi chạy trên môi trường Windows.
# =====================================================================
from detection import Detection 

import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.uic import loadUi
from PyQt5.QtCore import pyqtSlot
from PyQt5.QtGui import QImage, QPixmap

class DetectionWindow(QMainWindow):
    def __init__(self):
        super(DetectionWindow, self).__init__()
        
        current_dir = os.path.dirname(os.path.abspath(__file__))
        ui_path = os.path.join(current_dir, 'detection_window.ui')
        loadUi(ui_path, self)
        
        self.status_label.setText("Hệ thống đã sẵn sàng!")
        self.stop_detection_button.clicked.connect(self.on_button_click)
        
        # Khởi tạo và kết nối luồng AI với Token và Địa điểm
        self.detection_thread = Detection(token="student_token_123", location="Phòng Lab Tầng 2")
        self.detection_thread.changePixmap.connect(self.setImage)
        self.detection_thread.start()

    @pyqtSlot()
    def on_button_click(self):
        self.status_label.setText("Đang dừng hệ thống...")
        self.status_label.setStyleSheet("color: red; font-weight: bold;")
        self.detection_thread.stop() 

    @pyqtSlot(QImage)
    def setImage(self, image):
        if hasattr(self, 'camera_label'):
            self.camera_label.setPixmap(QPixmap.fromImage(image))

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = DetectionWindow()
    window.show()
    sys.exit(app.exec_())
