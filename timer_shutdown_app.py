import sys
import subprocess
import time
from datetime import datetime, timedelta
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QWidget, QLabel, QSpinBox, QComboBox, QPushButton, 
                             QGroupBox, QMessageBox)
from PyQt5.QtCore import QTimer, Qt

class ShutdownTimerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("电脑定时休眠/关机工具")
        self.setGeometry(100, 100, 400, 300)
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_display)
        self.remaining_time = 0
        self.target_time = None
        self.is_running = False
        
        self.init_ui()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        
        # 时间设置组
        time_group = QGroupBox("时间设置")
        time_layout = QVBoxLayout()
        
        # 时间输入
        time_input_layout = QHBoxLayout()
        time_input_layout.addWidget(QLabel("时长:"))
        
        self.hours_spin = QSpinBox()
        self.hours_spin.setRange(0, 23)
        self.hours_spin.setSuffix(" 小时")
        
        self.minutes_spin = QSpinBox()
        self.minutes_spin.setRange(0, 59)
        self.minutes_spin.setSuffix(" 分钟")
        
        self.seconds_spin = QSpinBox()
        self.seconds_spin.setRange(0, 59)
        self.seconds_spin.setSuffix(" 秒")
        
        time_input_layout.addWidget(self.hours_spin)
        time_input_layout.addWidget(self.minutes_spin)
        time_input_layout.addWidget(self.seconds_spin)
        time_layout.addLayout(time_input_layout)
        
        # 操作选择
        action_layout = QHBoxLayout()
        action_layout.addWidget(QLabel("执行操作:"))
        
        self.action_combo = QComboBox()
        self.action_combo.addItems(["关机", "休眠", "重启", "注销"])
        action_layout.addWidget(self.action_combo)
        time_layout.addLayout(action_layout)
        
        time_group.setLayout(time_layout)
        layout.addWidget(time_group)
        
        # 显示区域
        self.status_label = QLabel("状态: 未启动")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        
        self.time_label = QLabel("剩余时间: --:--:--")
        self.time_label.setAlignment(Qt.AlignCenter)
        self.time_label.setStyleSheet("font-size: 16px; color: blue;")
        
        self.target_label = QLabel("目标时间: --")
        self.target_label.setAlignment(Qt.AlignCenter)
        
        layout.addWidget(self.status_label)
        layout.addWidget(self.time_label)
        layout.addWidget(self.target_label)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        
        self.start_button = QPushButton("开始")
        self.start_button.clicked.connect(self.start_timer)
        self.start_button.setStyleSheet("background-color: #4CAF50; color: white;")
        
        self.stop_button = QPushButton("停止")
        self.stop_button.clicked.connect(self.stop_timer)
        self.stop_button.setStyleSheet("background-color: #f44336; color: white;")
        self.stop_button.setEnabled(False)
        
        button_layout.addWidget(self.start_button)
        button_layout.addWidget(self.stop_button)
        
        layout.addLayout(button_layout)
        
        central_widget.setLayout(layout)
        
    def start_timer(self):
        # 计算总秒数
        total_seconds = (self.hours_spin.value() * 3600 + 
                        self.minutes_spin.value() * 60 + 
                        self.seconds_spin.value())
        
        if total_seconds <= 0:
            QMessageBox.warning(self, "警告", "请设置有效的时间！")
            return
        
        self.remaining_time = total_seconds
        self.target_time = datetime.now() + timedelta(seconds=total_seconds)
        self.is_running = True
        
        self.timer.start(1000)  # 每秒更新一次
        self.update_display()
        
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.status_label.setText("状态: 运行中")
        
    def stop_timer(self):
        self.timer.stop()
        self.is_running = False
        
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.status_label.setText("状态: 已停止")
        self.time_label.setText("剩余时间: --:--:--")
        self.target_label.setText("目标时间: --")
        
    def update_display(self):
        if not self.is_running:
            return
            
        self.remaining_time -= 1
        
        if self.remaining_time <= 0:
            self.execute_action()
            return
        
        # 更新显示
        hours = self.remaining_time // 3600
        minutes = (self.remaining_time % 3600) // 60
        seconds = self.remaining_time % 60
        
        self.time_label.setText(f"剩余时间: {hours:02d}:{minutes:02d}:{seconds:02d}")
        self.target_label.setText(f"目标时间: {self.target_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
    def execute_action(self):
        action = self.action_combo.currentText()
        
        try:
            if action == "关机":
                subprocess.run(["shutdown", "/s", "/f", "/t", "0"], check=True)
            elif action == "休眠":
                subprocess.run(["shutdown", "/h"], check=True)
            elif action == "重启":
                subprocess.run(["shutdown", "/r", "/f", "/t", "0"], check=True)
            elif action == "注销":
                subprocess.run(["shutdown", "/l"], check=True)
                
        except subprocess.CalledProcessError as e:
            QMessageBox.critical(self, "错误", f"执行操作失败: {e}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"发生未知错误: {e}")
        finally:
            self.stop_timer()

def main():
    app = QApplication(sys.argv)
    
    # 设置应用程序样式
    app.setStyle('Fusion')
    
    window = ShutdownTimerApp()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()