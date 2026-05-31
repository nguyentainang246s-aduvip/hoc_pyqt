from ultralytics import YOLO  # Nạp YOLO lên đầu tiên để tránh lỗi DLL WinError 1114 trên Windows

import time
import math
import cv2
import requests
import winsound
from PyQt5.QtCore import QThread, pyqtSignal
from PyQt5.QtGui import QImage

class Detection(QThread):
    changePixmap = pyqtSignal(QImage)

    def __init__(self, token, location): 
        super(Detection, self).__init__()
        self.running = True
        
        # Dùng model mặc định để test. Nếu có model nhận diện lửa, thay thành 'best.pt'
        print("Đang nạp AI...")
        self.model = YOLO('yolov8n.pt') 
        self.classNames = self.model.names
        
        self.fire_start_time = None
        self.last_alert_time = 0
        self.token = token
        self.location = location
        self.api_url = "http://your-django-server.com/api/alert/" # Thay bằng URL thật sau

    def run(self):
        cap = cv2.VideoCapture(0)
        
        while self.running:
            ret, frame = cap.read()
            if ret:
                results = self.model(frame, stream=True, verbose=False)
                danger_detected_in_frame = False 
                
                for r in results:
                    for box in r.boxes:
                        conf = math.ceil((box.conf[0] * 100)) / 100
                        if conf > 0.5:
                            cls = int(box.cls[0])
                            class_name = self.classNames[cls]
                            
                            # TEST: Vì yolov8n không có 'Fire', ta dùng 'cell phone' (điện thoại) làm vật thể nguy hiểm để test còi!
                            if class_name == 'cell phone':
                                danger_detected_in_frame = True
                                
                            x1, y1, x2, y2 = int(box.xyxy[0][0]), int(box.xyxy[0][1]), int(box.xyxy[0][2]), int(box.xyxy[0][3])
                            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                            cv2.putText(frame, f'{class_name} {conf}', (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                                
                if danger_detected_in_frame:
                    if self.fire_start_time is None:
                        self.fire_start_time = time.time()
                        print("Phát hiện vật thể nguy hiểm! Đang bấm giờ...")
                    elif time.time() - self.fire_start_time >= 5.0:
                        print("BÁO ĐỘNG!")
                        winsound.Beep(2500, 1000)
                        
                        if time.time() - self.last_alert_time >= 10.0:
                            self.last_alert_time = time.time()
                            self.send_api_alert(frame)
                else:
                    self.fire_start_time = None
                    
                rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_image.shape
                qt_image = QImage(rgb_image.data, w, h, ch * w, QImage.Format_RGB888)
                self.changePixmap.emit(qt_image)
            
            time.sleep(0.03)
            
        cap.release()

    def stop(self):
        self.running = False
        self.wait()

    def send_api_alert(self, frame):
        print("Đang gửi API...")
        cv2.imwrite("temp_alert.jpg", frame) 
        try:
            # Code gửi API (Đã học ở Ngày 6)
            print("Giả lập gửi API thành công!")
        except Exception as e:
            print("Lỗi mạng:", e)
