#!/usr/bin/env python3
"""
国旗识别系统 - PyQt6集成数据集版本
集成数据集管理、样本浏览和基于数据集的检测功能
"""

import sys
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw
import json
from datetime import datetime
import threading
import glob
import shutil

# 设置环境变量解决macOS兼容性问题
os.environ['QT_MAC_WANTS_LAYER'] = '1'
os.environ['QT_AUTO_SCREEN_SCALE_FACTOR'] = '1'

try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
        QGridLayout, QLabel, QPushButton, QComboBox, QCheckBox, 
        QTextEdit, QTabWidget, QFileDialog, QMessageBox, QProgressBar,
        QSlider, QSpinBox, QGroupBox, QSplitter, QScrollArea,
        QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
        QListWidget, QListWidgetItem, QTreeWidget, QTreeWidgetItem,
        QDialog, QSizePolicy
    )
    from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QSize
    from PyQt6.QtGui import QPixmap, QFont, QIcon, QPalette, QColor, QKeySequence, QShortcut, QImage
    print("✅ PyQt6导入成功")
except ImportError as e:
    print(f"❌ PyQt6导入失败: {e}")
    print("请安装PyQt6: pip3 install PyQt6")
    sys.exit(1)

# 导入数据集相关模块
try:
    from create_dataset import FlagDatasetGenerator
    from dataset_detector import FlagDetectionSystem
    print("✅ 数据集模块导入成功")
except ImportError as e:
    print(f"⚠️ 数据集模块导入失败: {e}")
    FlagDatasetGenerator = None
    FlagDetectionSystem = None

# 读取程序规则配置
def load_program_rules():
    """加载程序规则配置"""
    rules = {
        'exit_on_esc': os.environ.get('FLAG_RECOGNITION_EXIT_ON_ESC', '0') == '1',
        'font_family': os.environ.get('FLAG_RECOGNITION_FONT_FAMILY', 'Arial'),
        'font_size': int(os.environ.get('FLAG_RECOGNITION_FONT_SIZE', '22')),
        'font_color': os.environ.get('FLAG_RECOGNITION_FONT_COLOR', 'black'),
        'font_weight': os.environ.get('FLAG_RECOGNITION_FONT_WEIGHT', 'bold'),
        'flag_width': int(os.environ.get('FLAG_RECOGNITION_FLAG_WIDTH', '53')),
        'flag_height': int(os.environ.get('FLAG_RECOGNITION_FLAG_HEIGHT', '74')),
        'size_constraint': os.environ.get('FLAG_RECOGNITION_FLAG_SIZE_CONSTRAINT', '0') == '1'
    }
    print(f"📋 程序规则已加载: {rules}")
    return rules

# 加载规则
PROGRAM_RULES = load_program_rules()

class DetectionDetailsDialog(QDialog):
    """检测详细信息弹窗"""
    
    def __init__(self, detection, index, image_path, parent=None):
        super().__init__(parent)
        self.detection = detection
        self.index = index
        self.image_path = image_path
        self.parent_window = parent
        
        self.setWindowTitle(f"检测详情 - #{index}")
        self.setModal(True)
        self.resize(1200, 700)
        
        self.init_ui()
        self.load_detection_data()
    
    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        
        # 标题
        title_label = QLabel(f"🏳️ 检测详情 - #{self.index}")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin: 10px;")
        layout.addWidget(title_label)
        
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(splitter)
        
        # 左侧：检测信息
        left_panel = QWidget()
        left_panel.setMaximumWidth(300)
        left_layout = QVBoxLayout(left_panel)
        
        # 基本信息
        info_group = QGroupBox("基本信息")
        info_layout = QVBoxLayout(info_group)
        
        self.country_label = QLabel()
        self.confidence_label = QLabel()
        self.method_label = QLabel()
        self.pattern_label = QLabel()
        
        info_layout.addWidget(self.country_label)
        info_layout.addWidget(self.confidence_label)
        info_layout.addWidget(self.method_label)
        info_layout.addWidget(self.pattern_label)
        
        left_layout.addWidget(info_group)
        
        # 位置信息
        position_group = QGroupBox("位置信息")
        position_layout = QVBoxLayout(position_group)
        
        self.position_label = QLabel()
        self.size_label = QLabel()
        self.center_label = QLabel()
        
        position_layout.addWidget(self.position_label)
        position_layout.addWidget(self.size_label)
        position_layout.addWidget(self.center_label)
        
        left_layout.addWidget(position_group)
        
        # 国家详细信息
        country_info_group = QGroupBox("国家信息")
        country_info_layout = QVBoxLayout(country_info_group)
        
        self.country_info_text = QTextEdit()
        self.country_info_text.setMaximumHeight(150)
        self.country_info_text.setReadOnly(True)
        
        country_info_layout.addWidget(self.country_info_text)
        left_layout.addWidget(country_info_group)
        
        splitter.addWidget(left_panel)
        
        # 右侧：图片显示
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # 创建水平分割器用于三个图像
        image_splitter = QSplitter(Qt.Orientation.Horizontal)
        right_layout.addWidget(image_splitter)
        
        # 原图显示
        original_group = QGroupBox("原始图像")
        original_layout = QVBoxLayout(original_group)
        
        self.original_image_label = QLabel("加载中...")
        self.original_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.original_image_label.setStyleSheet("""
            QLabel {
                border: 2px solid #cccccc;
                border-radius: 8px;
                background-color: white;
                min-height: 200px;
                font-size: 16px;
                color: #666666;
            }
        """)
        
        original_scroll = QScrollArea()
        original_scroll.setWidget(self.original_image_label)
        original_scroll.setWidgetResizable(True)
        original_scroll.setMinimumHeight(200)
        
        original_layout.addWidget(original_scroll)
        image_splitter.addWidget(original_group)
        
        # 截取区域显示
        cropped_group = QGroupBox("检测区域")
        cropped_layout = QVBoxLayout(cropped_group)
        
        self.cropped_image_label = QLabel("截取中...")
        self.cropped_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cropped_image_label.setStyleSheet("""
            QLabel {
                border: 2px solid #4CAF50;
                border-radius: 8px;
                background-color: white;
                min-height: 200px;
                font-size: 16px;
                color: #666666;
            }
        """)
        
        cropped_scroll = QScrollArea()
        cropped_scroll.setWidget(self.cropped_image_label)
        cropped_scroll.setWidgetResizable(True)
        cropped_scroll.setMinimumHeight(200)
        
        cropped_layout.addWidget(cropped_scroll)
        image_splitter.addWidget(cropped_group)
        
        # 数据集国旗图像显示
        dataset_group = QGroupBox("数据集国旗")
        dataset_layout = QVBoxLayout(dataset_group)
        
        self.dataset_flag_label = QLabel("匹配中...")
        self.dataset_flag_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.dataset_flag_label.setStyleSheet("""
            QLabel {
                border: 2px solid #2196F3;
                border-radius: 8px;
                background-color: white;
                min-height: 200px;
                font-size: 16px;
                color: #666666;
            }
        """)
        
        dataset_scroll = QScrollArea()
        dataset_scroll.setWidget(self.dataset_flag_label)
        dataset_scroll.setWidgetResizable(True)
        dataset_scroll.setMinimumHeight(200)
        
        dataset_layout.addWidget(dataset_scroll)
        image_splitter.addWidget(dataset_group)
        
        # 设置分割器比例
        image_splitter.setSizes([300, 300, 300])
        
        splitter.addWidget(right_panel)
        
        # 设置分割器比例
        splitter.setSizes([300, 500])
        
        # 按钮
        button_layout = QHBoxLayout()
        
        self.save_crop_button = QPushButton("保存截取区域")
        self.save_crop_button.clicked.connect(self.save_cropped_image)
        
        self.close_button = QPushButton("关闭")
        self.close_button.clicked.connect(self.accept)
        
        button_layout.addWidget(self.save_crop_button)
        button_layout.addStretch()
        button_layout.addWidget(self.close_button)
        
        layout.addLayout(button_layout)
    
    def load_detection_data(self):
        """加载检测数据"""
        bbox = self.detection['bbox']
        country = self.detection.get('country', '未知')
        confidence = self.detection['confidence']
        method = self.detection.get('method', '未知')
        pattern = self.detection.get('pattern', '未知')
        
        # 基本信息
        self.country_label.setText(f"🌍 国家: {country}")
        self.confidence_label.setText(f"📊 置信度: {confidence:.3f}")
        self.method_label.setText(f"🔧 检测方法: {method}")
        self.pattern_label.setText(f"🎨 图案类型: {pattern}")
        
        # 位置信息
        self.position_label.setText(f"📍 位置: ({bbox['x1']:.0f}, {bbox['y1']:.0f}) - ({bbox['x2']:.0f}, {bbox['y2']:.0f})")
        self.size_label.setText(f"📏 大小: {bbox['width']:.0f} × {bbox['height']:.0f}")
        self.center_label.setText(f"🎯 中心: ({bbox['center_x']:.0f}, {bbox['center_y']:.0f})")
        
        # 国家详细信息
        if hasattr(self.parent_window, 'country_info') and country in self.parent_window.country_info:
            info = self.parent_window.country_info[country]
            country_text = f"""国家: {country}
英文名: {info['name_en']}
大洲: {info['continent']}
首都: {info['capital']}
人口: {info['population']}
面积: {info['area']}"""
            self.country_info_text.setText(country_text)
        else:
            self.country_info_text.setText(f"暂无 {country} 的详细信息")
        
        # 加载图片
        self.load_images()
        
        # 加载数据集国旗图像
        self.load_dataset_flag_image()
    
    def load_images(self):
        """加载图片"""
        if not os.path.exists(self.image_path):
            self.original_image_label.setText("❌ 图片文件不存在")
            self.cropped_image_label.setText("❌ 无法截取")
            return
        
        try:
            # 加载原图
            image = cv2.imread(self.image_path)
            if image is None:
                self.original_image_label.setText("❌ 无法读取图片")
                return
            
            # 显示原图
            self.display_original_image(image)
            
            # 截取检测区域
            self.crop_and_display_region(image)
            
        except Exception as e:
            self.original_image_label.setText(f"❌ 加载失败: {e}")
            self.cropped_image_label.setText(f"❌ 截取失败: {e}")
    
    def display_original_image(self, image):
        """显示原始图像"""
        # 在图像上绘制检测框
        result_image = image.copy()
        bbox = self.detection['bbox']
        
        # 绘制边界框
        x1, y1 = int(bbox['x1']), int(bbox['y1'])
        x2, y2 = int(bbox['x2']), int(bbox['y2'])
        
        # 根据置信度选择颜色
        confidence = self.detection['confidence']
        if confidence > 0.7:
            color = (0, 255, 0)  # 绿色
        elif confidence > 0.5:
            color = (0, 255, 255)  # 黄色
        else:
            color = (0, 0, 255)  # 红色
        
        cv2.rectangle(result_image, (x1, y1), (x2, y2), color, 3)
        
        # 绘制标签
        country = self.detection.get('country', '未知')
        label = f"{country} ({confidence:.2f})"
        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
        
        # 标签背景
        cv2.rectangle(result_image, (x1, y1 - label_size[1] - 10), 
                     (x1 + label_size[0], y1), color, -1)
        
        # 标签文字
        cv2.putText(result_image, label, (x1, y1 - 5), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # 转换为QPixmap显示
        height, width, channel = result_image.shape
        bytes_per_line = 3 * width
        
        # 确保数据是连续的
        if not result_image.flags['C_CONTIGUOUS']:
            result_image = np.ascontiguousarray(result_image)
        
        # 转换BGR到RGB
        rgb_image = cv2.cvtColor(result_image, cv2.COLOR_BGR2RGB)
        
        # 创建QImage
        q_image = QImage(rgb_image.data, width, height, bytes_per_line, QImage.Format.Format_RGB888)
        
        # 缩放图像以适应标签
        pixmap = QPixmap.fromImage(q_image)
        scaled_pixmap = pixmap.scaled(400, 300, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        
        self.original_image_label.setPixmap(scaled_pixmap)
    
    def crop_and_display_region(self, image):
        """截取并显示检测区域"""
        bbox = self.detection['bbox']
        
        # 确保坐标在图像范围内
        x1 = max(0, int(bbox['x1']))
        y1 = max(0, int(bbox['y1']))
        x2 = min(image.shape[1], int(bbox['x2']))
        y2 = min(image.shape[0], int(bbox['y2']))
        
        # 截取区域
        cropped = image[y1:y2, x1:x2]
        
        if cropped.size == 0:
            self.cropped_image_label.setText("❌ 截取区域为空")
            return
        
        # 转换为QPixmap显示
        height, width, channel = cropped.shape
        bytes_per_line = 3 * width
        
        # 确保数据是连续的
        if not cropped.flags['C_CONTIGUOUS']:
            cropped = np.ascontiguousarray(cropped)
        
        # 转换BGR到RGB
        rgb_cropped = cv2.cvtColor(cropped, cv2.COLOR_BGR2RGB)
        
        # 创建QImage
        q_image = QImage(rgb_cropped.data, width, height, bytes_per_line, QImage.Format.Format_RGB888)
        
        # 缩放图像以适应标签
        pixmap = QPixmap.fromImage(q_image)
        scaled_pixmap = pixmap.scaled(300, 200, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        
        self.cropped_image_label.setPixmap(scaled_pixmap)
        
        # 保存截取区域到实例变量
        self.cropped_image = cropped
    
    def load_dataset_flag_image(self):
        """加载数据集中的国旗图像"""
        try:
            country = self.detection.get('country', '未知')
            if country == '未知':
                self.dataset_flag_label.setText("❌ 未知国家")
                return
            
            # 查找数据集中的国旗图像
            dataset_samples_dir = "flag_dataset/samples"
            if not os.path.exists(dataset_samples_dir):
                self.dataset_flag_label.setText("❌ 数据集不存在")
                return
            
            # 查找该国家的样本图像
            country_files = []
            for file in os.listdir(dataset_samples_dir):
                if file.lower().startswith(country.lower()) and file.lower().endswith('.jpg'):
                    country_files.append(os.path.join(dataset_samples_dir, file))
            
            if not country_files:
                self.dataset_flag_label.setText(f"❌ 未找到 {country} 的样本")
                return
            
            # 选择第一个样本
            sample_image_path = country_files[0]
            
            # 加载并显示图像
            pixmap = QPixmap(sample_image_path)
            if pixmap.isNull():
                self.dataset_flag_label.setText(f"❌ 无法加载 {country} 样本")
                return
            
            # 缩放图像以适应标签
            scaled_pixmap = pixmap.scaled(
                200, 150, 
                Qt.AspectRatioMode.KeepAspectRatio, 
                Qt.TransformationMode.SmoothTransformation
            )
            
            self.dataset_flag_label.setPixmap(scaled_pixmap)
            self.dataset_flag_label.setScaledContents(False)
            
            print(f"✅ 已加载数据集国旗图像: {os.path.basename(sample_image_path)}")
            
        except Exception as e:
            self.dataset_flag_label.setText(f"❌ 加载失败: {e}")
            print(f"❌ 加载数据集国旗图像失败: {e}")
    
    def save_cropped_image(self):
        """保存截取的区域"""
        if not hasattr(self, 'cropped_image'):
            QMessageBox.warning(self, "警告", "没有可保存的截取区域")
            return
        
        # 选择保存路径
        country = self.detection.get('country', '未知')
        confidence = self.detection['confidence']
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        default_filename = f"cropped_{country}_{confidence:.2f}_{timestamp}.jpg"
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, 
            "保存截取区域", 
            default_filename,
            "图片文件 (*.jpg *.png *.bmp)"
        )
        
        if file_path:
            try:
                cv2.imwrite(file_path, self.cropped_image)
                QMessageBox.information(self, "成功", f"截取区域已保存到:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存失败: {e}")

class DatasetWorker(QThread):
    """数据集操作工作线程"""
    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    progress = pyqtSignal(int)
    
    def __init__(self, operation, params=None):
        super().__init__()
        self.operation = operation
        self.params = params or {}
    
    def run(self):
        """运行数据集操作"""
        try:
            if self.operation == "generate_dataset":
                self.generate_dataset()
            elif self.operation == "load_dataset":
                self.load_dataset()
            elif self.operation == "detect_with_dataset":
                self.detect_with_dataset()
            else:
                self.error.emit(f"未知操作: {self.operation}")
                
        except Exception as e:
            self.error.emit(f"操作失败: {e}")
    
    def generate_dataset(self):
        """生成数据集"""
        self.progress.emit(10)
        
        if not FlagDatasetGenerator:
            self.error.emit("数据集生成器不可用")
            return
        
        generator = FlagDatasetGenerator()
        self.progress.emit(30)
        
        # 生成数据集
        samples_per_country = self.params.get('samples_per_country', 5)
        generator.generate_dataset(samples_per_country=samples_per_country)
        
        self.progress.emit(80)
        
        # 统计信息
        dataset_info = generator.get_dataset_info()
        self.progress.emit(100)
        
        result = f"数据集生成完成！\n总样本数: {dataset_info['total_samples']}\n支持国家: {len(dataset_info['countries'])}"
        self.finished.emit(result)
    
    def load_dataset(self):
        """加载数据集"""
        self.progress.emit(20)
        
        if not FlagDetectionSystem:
            self.error.emit("数据集检测系统不可用")
            return
        
        detector = FlagDetectionSystem()
        self.progress.emit(60)
        
        dataset_info = detector.dataset_info
        self.progress.emit(100)
        
        result = f"数据集加载完成！\n总样本数: {dataset_info['total_samples']}\n支持国家: {len(dataset_info['countries'])}"
        self.finished.emit(result)
    
    def detect_with_dataset(self):
        """使用数据集进行检测"""
        self.progress.emit(10)
        
        if not FlagDetectionSystem:
            self.error.emit("数据集检测系统不可用")
            return
        
        detector = FlagDetectionSystem()
        self.progress.emit(30)
        
        image_path = self.params.get('image_path')
        confidence_threshold = self.params.get('confidence_threshold', 0.5)
        
        if not os.path.exists(image_path):
            self.error.emit(f"图片文件不存在: {image_path}")
            return
        
        print(f"🔍 开始检测图片: {os.path.basename(image_path)}")
        detections = detector.detect_flags_in_image(image_path, confidence_threshold)
        
        self.progress.emit(80)
        
        # 保存检测结果到检测器实例
        detector.last_detections = detections
        
        # 生成可视化结果
        try:
            result_image_path = detector.generate_visualization(image_path, detections)
            detector.result_image_path = result_image_path
        except Exception as e:
            print(f"⚠️ 可视化生成失败: {e}")
            detector.result_image_path = image_path
        
        self.progress.emit(100)
        
        # 将检测器实例保存到全局变量，供GUI使用
        import sys
        if hasattr(sys, '_gui_instance'):
            sys._gui_instance.dataset_detector = detector
        
        self.finished.emit("检测完成")

class FlagRecognitionGUI(QMainWindow):
    """国旗识别系统主窗口 - 集成数据集版本"""
    
    def __init__(self):
        super().__init__()
        self.current_image_path = None
        self.detections = []
        self.result_image_path = None
        self.dataset_detector = None
        
        # 默认图像路径
        self.default_image_path = "/Users/black.huang/文档/POKER/TOOL/CONTRY-POKER/ALLIMG"
        
        # 保存GUI实例引用到全局变量，供工作线程使用
        import sys
        sys._gui_instance = self
        
        # 国家信息
        self.country_info = {
            "中国": {"name_en": "China", "continent": "亚洲", "capital": "北京", "population": "14.1亿", "area": "960万平方公里"},
            "美国": {"name_en": "United States", "continent": "北美洲", "capital": "华盛顿", "population": "3.3亿", "area": "937万平方公里"},
            "英国": {"name_en": "United Kingdom", "continent": "欧洲", "capital": "伦敦", "population": "6700万", "area": "24.4万平方公里"},
            "法国": {"name_en": "France", "continent": "欧洲", "capital": "巴黎", "population": "6700万", "area": "55.2万平方公里"},
            "德国": {"name_en": "Germany", "continent": "欧洲", "capital": "柏林", "population": "8300万", "area": "35.7万平方公里"},
            "日本": {"name_en": "Japan", "continent": "亚洲", "capital": "东京", "population": "1.25亿", "area": "37.8万平方公里"},
            "韩国": {"name_en": "South Korea", "continent": "亚洲", "capital": "首尔", "population": "5200万", "area": "10万平方公里"},
            "俄罗斯": {"name_en": "Russia", "continent": "欧洲", "capital": "莫斯科", "population": "1.44亿", "area": "1709万平方公里"},
            "加拿大": {"name_en": "Canada", "continent": "北美洲", "capital": "渥太华", "population": "3800万", "area": "998万平方公里"},
            "澳大利亚": {"name_en": "Australia", "continent": "大洋洲", "capital": "堪培拉", "population": "2600万", "area": "769万平方公里"},
            "巴西": {"name_en": "Brazil", "continent": "南美洲", "capital": "巴西利亚", "population": "2.15亿", "area": "851万平方公里"},
            "印度": {"name_en": "India", "continent": "亚洲", "capital": "新德里", "population": "13.8亿", "area": "328万平方公里"},
            "意大利": {"name_en": "Italy", "continent": "欧洲", "capital": "罗马", "population": "6000万", "area": "30.1万平方公里"},
            "西班牙": {"name_en": "Spain", "continent": "欧洲", "capital": "马德里", "population": "4700万", "area": "50.6万平方公里"},
            "荷兰": {"name_en": "Netherlands", "continent": "欧洲", "capital": "阿姆斯特丹", "population": "1700万", "area": "4.1万平方公里"},
            "瑞士": {"name_en": "Switzerland", "continent": "欧洲", "capital": "伯尔尼", "population": "870万", "area": "4.1万平方公里"},
            "瑞典": {"name_en": "Sweden", "continent": "欧洲", "capital": "斯德哥尔摩", "population": "1000万", "area": "45万平方公里"},
            "挪威": {"name_en": "Norway", "continent": "欧洲", "capital": "奥斯陆", "population": "540万", "area": "38.5万平方公里"},
            "丹麦": {"name_en": "Denmark", "continent": "欧洲", "capital": "哥本哈根", "population": "580万", "area": "4.3万平方公里"},
            "芬兰": {"name_en": "Finland", "continent": "欧洲", "capital": "赫尔辛基", "population": "550万", "area": "33.8万平方公里"}
        }
        
        self.init_ui()
        # 延迟加载数据集信息和默认图片
        QTimer.singleShot(100, self.load_dataset_info)
        QTimer.singleShot(200, self.load_default_image)
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("🏳️ 国旗识别系统 - 集成数据集版本")
        self.setGeometry(100, 100, 1400, 900)
        
        # 应用程序规则 - 设置字体
        self.apply_font_rules()
        
        # 应用程序规则 - 设置ESC键退出
        self.setup_esc_key_exit()
        
        # 设置样式
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: #f0f0f0;
            }}
            QGroupBox {{
                font-weight: bold;
                border: 2px solid #cccccc;
                border-radius: 5px;
                margin-top: 1ex;
                padding-top: 10px;
                font-family: "{PROGRAM_RULES['font_family']}";
                font-size: {PROGRAM_RULES['font_size']}px;
                color: {PROGRAM_RULES['font_color']};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
                font-family: "{PROGRAM_RULES['font_family']}";
                font-size: {PROGRAM_RULES['font_size']}px;
                color: {PROGRAM_RULES['font_color']};
            }}
            QPushButton {{
                background-color: #4CAF50;
                border: none;
                color: white;
                padding: 8px 16px;
                text-align: center;
                font-family: "{PROGRAM_RULES['font_family']}";
                font-size: {PROGRAM_RULES['font_size']}px;
                font-weight: {PROGRAM_RULES['font_weight']};
                border-radius: 4px;
            }}
            QPushButton:hover {{
                background-color: #45a049;
            }}
            QPushButton:pressed {{
                background-color: #3d8b40;
            }}
            QPushButton:disabled {{
                background-color: #cccccc;
                color: #666666;
            }}
            QLabel {{
                font-family: "{PROGRAM_RULES['font_family']}";
                font-size: {PROGRAM_RULES['font_size']}px;
                color: {PROGRAM_RULES['font_color']};
            }}
            QComboBox {{
                font-family: "{PROGRAM_RULES['font_family']}";
                font-size: {PROGRAM_RULES['font_size']}px;
            }}
            QTextEdit {{
                font-family: "{PROGRAM_RULES['font_family']}";
                font-size: {PROGRAM_RULES['font_size']}px;
            }}
            QTableWidget {{
                font-family: "{PROGRAM_RULES['font_family']}";
                font-size: {PROGRAM_RULES['font_size']}px;
            }}
            QTabWidget::pane {{
                font-family: "{PROGRAM_RULES['font_family']}";
                font-size: {PROGRAM_RULES['font_size']}px;
            }}
            QTabBar::tab {{
                font-family: "{PROGRAM_RULES['font_family']}";
                font-size: {PROGRAM_RULES['font_size']}px;
            }}
            QListWidget {{
                font-family: "{PROGRAM_RULES['font_family']}";
                font-size: {PROGRAM_RULES['font_size']}px;
            }}
            QTreeWidget {{
                font-family: "{PROGRAM_RULES['font_family']}";
                font-size: {PROGRAM_RULES['font_size']}px;
            }}
        """)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QHBoxLayout(central_widget)
        
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        # 左侧控制面板
        self.create_control_panel(splitter)
        
        # 右侧显示区域
        self.create_display_area(splitter)
        
        # 设置分割器比例
        splitter.setSizes([400, 1000])
        
        # 创建状态栏
        self.create_status_bar()
    
    def apply_font_rules(self):
        """应用字体规则"""
        if PROGRAM_RULES['font_family'] and PROGRAM_RULES['font_size']:
            print(f"🎨 应用字体规则: {PROGRAM_RULES['font_family']} {PROGRAM_RULES['font_size']}号")
            
            # 设置应用程序默认字体
            app = QApplication.instance()
            if app:
                font = QFont(PROGRAM_RULES['font_family'], PROGRAM_RULES['font_size'])
                app.setFont(font)
    
    def setup_esc_key_exit(self):
        """设置ESC键退出功能"""
        if PROGRAM_RULES['exit_on_esc']:
            print("⌨️ 启用ESC键退出功能")
            
            # 创建ESC键快捷键
            esc_shortcut = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
            esc_shortcut.activated.connect(self.close_application)
    
    def close_application(self):
        """关闭应用程序"""
        print("🚪 ESC键触发 - 正在退出程序...")
        
        # 如果有正在运行的线程，先停止
        if hasattr(self, 'dataset_worker') and self.dataset_worker.isRunning():
            self.dataset_worker.terminate()
            self.dataset_worker.wait()
        
        # 关闭应用程序
        QApplication.quit()
    
    def create_control_panel(self, parent):
        """创建控制面板"""
        control_widget = QWidget()
        control_widget.setMaximumWidth(400)
        control_layout = QVBoxLayout(control_widget)
        
        # 文件操作组
        file_group = QGroupBox("文件操作")
        file_layout = QVBoxLayout(file_group)
        
        self.load_button = QPushButton("📁 选择图片")
        self.load_button.clicked.connect(self.load_image)
        file_layout.addWidget(self.load_button)
        
        self.create_test_button = QPushButton("🎨 创建测试图片")
        self.create_test_button.clicked.connect(self.create_test_image)
        file_layout.addWidget(self.create_test_button)
        
        control_layout.addWidget(file_group)
        
        # 数据集管理组
        dataset_group = QGroupBox("数据集管理")
        dataset_layout = QVBoxLayout(dataset_group)
        
        # 数据集生成
        generate_layout = QHBoxLayout()
        self.generate_button = QPushButton("🔄 生成数据集")
        self.generate_button.clicked.connect(self.generate_dataset)
        generate_layout.addWidget(self.generate_button)
        
        self.samples_spinbox = QSpinBox()
        self.samples_spinbox.setMinimum(1)
        self.samples_spinbox.setMaximum(20)
        self.samples_spinbox.setValue(5)
        self.samples_spinbox.setSuffix(" 样本/国家")
        generate_layout.addWidget(self.samples_spinbox)
        
        dataset_layout.addLayout(generate_layout)
        
        # 数据集加载
        self.load_dataset_button = QPushButton("📂 加载数据集")
        self.load_dataset_button.clicked.connect(self.load_dataset)
        dataset_layout.addWidget(self.load_dataset_button)
        
        # 数据集统计
        self.dataset_stats_button = QPushButton("📊 数据集统计")
        self.dataset_stats_button.clicked.connect(self.show_dataset_stats)
        dataset_layout.addWidget(self.dataset_stats_button)
        
        # 数据集进度条
        self.dataset_progress_bar = QProgressBar()
        self.dataset_progress_bar.setVisible(False)
        dataset_layout.addWidget(self.dataset_progress_bar)
        
        control_layout.addWidget(dataset_group)
        
        # 检测设置组
        detect_group = QGroupBox("检测设置")
        detect_layout = QVBoxLayout(detect_group)
        
        # 检测模式选择
        mode_layout = QHBoxLayout()
        mode_layout.addWidget(QLabel("检测模式:"))
        self.detection_mode = QComboBox()
        self.detection_mode.addItems(["基础检测", "数据集检测"])
        self.detection_mode.setCurrentText("数据集检测")
        mode_layout.addWidget(self.detection_mode)
        detect_layout.addLayout(mode_layout)
        
        # 置信度阈值
        confidence_layout = QHBoxLayout()
        confidence_layout.addWidget(QLabel("置信度阈值:"))
        self.confidence_slider = QSlider(Qt.Orientation.Horizontal)
        self.confidence_slider.setMinimum(10)
        self.confidence_slider.setMaximum(100)
        self.confidence_slider.setValue(50)
        self.confidence_slider.valueChanged.connect(self.update_confidence_label)
        confidence_layout.addWidget(self.confidence_slider)
        
        self.confidence_label = QLabel("0.5")
        self.confidence_label.setMinimumWidth(40)
        confidence_layout.addWidget(self.confidence_label)
        
        detect_layout.addLayout(confidence_layout)
        
        # 检测按钮
        self.detect_button = QPushButton("🔍 开始检测")
        self.detect_button.clicked.connect(self.start_detection)
        detect_layout.addWidget(self.detect_button)
        
        # 检测进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        detect_layout.addWidget(self.progress_bar)
        
        control_layout.addWidget(detect_group)
        
        # 保存操作组
        save_group = QGroupBox("保存操作")
        save_layout = QVBoxLayout(save_group)
        
        self.save_results_button = QPushButton("💾 保存结果")
        self.save_results_button.clicked.connect(self.save_results)
        self.save_results_button.setEnabled(False)
        save_layout.addWidget(self.save_results_button)
        
        self.save_image_button = QPushButton("🖼️ 保存图片")
        self.save_image_button.clicked.connect(self.save_image)
        self.save_image_button.setEnabled(False)
        save_layout.addWidget(self.save_image_button)
        
        control_layout.addWidget(save_group)
        
        # 国家信息组
        country_group = QGroupBox("支持的国家")
        country_layout = QVBoxLayout(country_group)
        
        self.country_combo = QComboBox()
        self.country_combo.addItems(sorted(self.country_info.keys()))
        self.country_combo.currentTextChanged.connect(self.show_country_info)
        country_layout.addWidget(self.country_combo)
        
        self.country_info_text = QTextEdit()
        self.country_info_text.setMaximumHeight(120)
        self.country_info_text.setReadOnly(True)
        country_layout.addWidget(self.country_info_text)
        
        control_layout.addWidget(country_group)
        
        # 添加弹性空间
        control_layout.addStretch()
        
        parent.addWidget(control_widget)
    
    def create_display_area(self, parent):
        """创建显示区域"""
        display_widget = QWidget()
        display_layout = QVBoxLayout(display_widget)
        
        # 创建标签页
        self.tab_widget = QTabWidget()
        
        # 图片显示标签页
        self.image_tab = QWidget()
        image_layout = QVBoxLayout(self.image_tab)
        
        # 图片显示区域
        self.image_label = QLabel("请选择图片文件")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("""
            QLabel {
                border: 2px dashed #cccccc;
                border-radius: 10px;
                background-color: white;
                font-size: 16px;
                color: #666666;
                min-height: 400px;
            }
        """)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidget(self.image_label)
        scroll_area.setWidgetResizable(True)
        scroll_area.setMinimumSize(600, 500)  # 设置最小尺寸
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        image_layout.addWidget(scroll_area)
        
        self.tab_widget.addTab(self.image_tab, "🖼️ 图片显示")
        
        # 检测结果标签页
        self.results_tab = QWidget()
        results_layout = QVBoxLayout(self.results_tab)
        
        # 结果表格
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(5)
        self.results_table.setHorizontalHeaderLabels([
            "序号", "国家", "位置", "大小", "置信度"
        ])
        
        # 设置表格属性
        header = self.results_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        # 连接双击事件
        self.results_table.itemDoubleClicked.connect(self.on_detection_item_double_clicked)
        
        results_layout.addWidget(self.results_table)
        
        self.tab_widget.addTab(self.results_tab, "📊 检测结果")
        
        # 数据集浏览标签页
        self.dataset_tab = QWidget()
        dataset_tab_layout = QHBoxLayout(self.dataset_tab)
        
        # 创建水平分割器
        dataset_splitter = QSplitter(Qt.Orientation.Horizontal)
        dataset_tab_layout.addWidget(dataset_splitter)
        
        # 左侧：国家列表
        left_panel = QWidget()
        left_panel.setMaximumWidth(250)
        left_panel.setMinimumWidth(200)
        left_layout = QVBoxLayout(left_panel)
        
        left_layout.addWidget(QLabel("国家列表:"))
        self.country_list = QListWidget()
        self.country_list.itemClicked.connect(self.on_country_selected)
        left_layout.addWidget(self.country_list)
        
        dataset_splitter.addWidget(left_panel)
        
        # 右侧：样本预览区域
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # 样本文件列表
        sample_group = QGroupBox("样本文件")
        sample_group_layout = QVBoxLayout(sample_group)
        
        self.sample_list = QListWidget()
        self.sample_list.itemClicked.connect(self.on_sample_selected)
        self.sample_list.setMaximumHeight(150)  # 限制高度
        sample_group_layout.addWidget(self.sample_list)
        
        right_layout.addWidget(sample_group)
        
        # 样本图片显示区域
        image_group = QGroupBox("图片预览")
        image_group_layout = QVBoxLayout(image_group)
        
        self.sample_image_label = QLabel("选择样本查看")
        self.sample_image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sample_image_label.setStyleSheet("""
            QLabel {
                border: 2px solid #cccccc;
                border-radius: 8px;
                background-color: white;
                min-height: 400px;
                font-size: 16px;
                color: #666666;
            }
        """)
        
        # 创建滚动区域用于图片显示
        image_scroll = QScrollArea()
        image_scroll.setWidget(self.sample_image_label)
        image_scroll.setWidgetResizable(False)  # 改为False，让图片保持原始大小
        image_scroll.setMinimumHeight(400)
        image_scroll.setMaximumHeight(600)
        image_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        image_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        image_scroll.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        
        image_group_layout.addWidget(image_scroll)
        right_layout.addWidget(image_group)
        
        dataset_splitter.addWidget(right_panel)
        
        # 设置分割器比例，给右侧更多空间
        dataset_splitter.setSizes([200, 800])
        
        self.tab_widget.addTab(self.dataset_tab, "📂 数据集浏览")
        
        # 统计信息标签页
        self.stats_tab = QWidget()
        stats_layout = QVBoxLayout(self.stats_tab)
        
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        stats_layout.addWidget(self.stats_text)
        
        self.tab_widget.addTab(self.stats_tab, "📈 统计信息")
        
        display_layout.addWidget(self.tab_widget)
        
        parent.addWidget(display_widget)
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("就绪")
    
    def load_dataset_info(self):
        """加载数据集信息"""
        try:
            if FlagDetectionSystem:
                self.dataset_detector = FlagDetectionSystem()
                self.refresh_dataset_browser()
                self.status_bar.showMessage("数据集已加载")
            else:
                self.status_bar.showMessage("数据集模块不可用")
        except Exception as e:
            self.status_bar.showMessage(f"数据集加载失败: {e}")
    
    def refresh_dataset_browser(self):
        """刷新数据集浏览器"""
        if not self.dataset_detector:
            return
        
        # 清空列表
        self.country_list.clear()
        self.sample_list.clear()
        
        # 添加国家列表
        countries = sorted(self.dataset_detector.dataset_info.get('countries', []), key=lambda x: x['name'])
        
        for country_info in countries:
            country_name = country_info['name']
            sample_count = country_info.get('samples', 0)  # 使用'samples'字段
            item = QListWidgetItem(f"{country_name} ({sample_count}个样本)")
            item.setData(Qt.ItemDataRole.UserRole, country_name)
            self.country_list.addItem(item)
    
    def on_country_selected(self, item):
        """国家选择回调"""
        country_name = item.data(Qt.ItemDataRole.UserRole)
        self.load_country_samples(country_name)
    
    def load_country_samples(self, country_name):
        """加载国家样本"""
        self.sample_list.clear()
        
        # 查找该国家的样本文件
        samples_dir = os.path.join("flag_dataset", "samples")
        if os.path.exists(samples_dir):
            pattern = os.path.join(samples_dir, f"{country_name}_*.jpg")
            sample_files = glob.glob(pattern)
            
            for sample_file in sorted(sample_files):
                filename = os.path.basename(sample_file)
                item = QListWidgetItem(filename)
                item.setData(Qt.ItemDataRole.UserRole, sample_file)
                self.sample_list.addItem(item)
    
    def on_sample_selected(self, item):
        """样本选择回调"""
        sample_path = item.data(Qt.ItemDataRole.UserRole)
        self.display_sample_image(sample_path)
    
    def display_sample_image(self, image_path):
        """显示样本图片"""
        try:
            if not os.path.exists(image_path):
                self.sample_image_label.setText(f"文件不存在: {os.path.basename(image_path)}")
                return
            
            pixmap = QPixmap(image_path)
            if pixmap.isNull():
                self.sample_image_label.setText(f"无法加载图片: {os.path.basename(image_path)}")
                return
            
            # 直接显示原始图片，让滚动区域处理滚动
            self.sample_image_label.setPixmap(pixmap)
            self.sample_image_label.setScaledContents(False)  # 保持原始比例
            self.sample_image_label.setMinimumSize(pixmap.size())  # 设置最小大小为图片大小
            
        except Exception as e:
            self.sample_image_label.setText(f"显示失败: {e}")
    
    def generate_dataset(self):
        """生成数据集"""
        if not FlagDatasetGenerator:
            QMessageBox.warning(self, "警告", "数据集生成器不可用")
            return
        
        # 禁用按钮
        self.generate_button.setEnabled(False)
        self.dataset_progress_bar.setVisible(True)
        self.dataset_progress_bar.setValue(0)
        
        # 创建数据集工作线程
        samples_per_country = self.samples_spinbox.value()
        self.dataset_worker = DatasetWorker("generate_dataset", {'samples_per_country': samples_per_country})
        self.dataset_worker.finished.connect(self.on_dataset_generated)
        self.dataset_worker.error.connect(self.on_dataset_error)
        self.dataset_worker.progress.connect(self.dataset_progress_bar.setValue)
        
        # 启动线程
        self.dataset_worker.start()
        self.status_bar.showMessage("正在生成数据集...")
    
    def on_dataset_generated(self, result):
        """数据集生成完成回调"""
        self.generate_button.setEnabled(True)
        self.dataset_progress_bar.setVisible(False)
        
        # 重新加载数据集
        self.load_dataset_info()
        self.refresh_dataset_browser()
        
        self.status_bar.showMessage("数据集生成完成")
        QMessageBox.information(self, "成功", result)
    
    def on_dataset_error(self, error_message):
        """数据集操作错误回调"""
        self.generate_button.setEnabled(True)
        self.dataset_progress_bar.setVisible(False)
        self.status_bar.showMessage("数据集操作失败")
        QMessageBox.critical(self, "错误", error_message)
    
    def load_dataset(self):
        """加载数据集"""
        if not FlagDetectionSystem:
            QMessageBox.warning(self, "警告", "数据集检测系统不可用")
            return
        
        # 禁用按钮
        self.load_dataset_button.setEnabled(False)
        self.dataset_progress_bar.setVisible(True)
        self.dataset_progress_bar.setValue(0)
        
        # 创建数据集工作线程
        self.dataset_worker = DatasetWorker("load_dataset")
        self.dataset_worker.finished.connect(self.on_dataset_loaded)
        self.dataset_worker.error.connect(self.on_dataset_error)
        self.dataset_worker.progress.connect(self.dataset_progress_bar.setValue)
        
        # 启动线程
        self.dataset_worker.start()
        self.status_bar.showMessage("正在加载数据集...")
    
    def on_dataset_loaded(self, result):
        """数据集加载完成回调"""
        self.load_dataset_button.setEnabled(True)
        self.dataset_progress_bar.setVisible(False)
        
        # 重新加载数据集
        self.load_dataset_info()
        self.refresh_dataset_browser()
        
        self.status_bar.showMessage("数据集加载完成")
        QMessageBox.information(self, "成功", result)
    
    def show_dataset_stats(self):
        """显示数据集统计"""
        if not self.dataset_detector:
            QMessageBox.warning(self, "警告", "数据集未加载")
            return
        
        dataset_info = self.dataset_detector.dataset_info
        
        stats_text = f"""📊 数据集统计信息
{'='*50}

📁 数据集路径: flag_dataset/
🏳️ 总样本数: {dataset_info['total_samples']}
🌍 支持国家数: {len(dataset_info['countries'])}

📋 国家详情:
"""
        
        for country_info in sorted(dataset_info['countries'], key=lambda x: x['name']):
            stats_text += f"  • {country_info['name']}: {country_info['sample_count']}个样本\n"
        
        stats_text += f"""
📈 数据集信息:
  • 平均每国样本数: {dataset_info['total_samples'] / len(dataset_info['countries']):.1f}
  • 样本格式: JPG
  • 标注格式: JSON
  • 生成时间: {dataset_info.get('created_at', '未知')}
"""
        
        self.stats_text.setText(stats_text)
        self.tab_widget.setCurrentIndex(3)  # 切换到统计标签页
    
    def update_confidence_label(self, value):
        """更新置信度标签"""
        confidence = value / 100.0
        self.confidence_label.setText(f"{confidence:.1f}")
    
    def load_image(self):
        """加载图片文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择图片文件",
            "",
            "图片文件 (*.jpg *.jpeg *.png *.bmp *.gif);;所有文件 (*.*)"
        )
        
        if file_path:
            self.current_image_path = file_path
            self.display_image(file_path)
            self.status_bar.showMessage(f"已加载图片: {os.path.basename(file_path)}")
    
    def create_test_image(self):
        """创建测试图片"""
        try:
            # 创建一个包含模拟国旗的测试图片
            width, height = 800, 600
            image = Image.new('RGB', (width, height), 'white')
            draw = ImageDraw.Draw(image)
            
            # 绘制一些模拟的国旗
            flags = [
                {'name': '中国国旗', 'color': 'red', 'pos': (100, 100), 'size': (120, 80)},
                {'name': '美国国旗', 'color': 'blue', 'pos': (300, 150), 'size': (100, 60)},
                {'name': '英国国旗', 'color': 'darkblue', 'pos': (500, 200), 'size': (90, 60)},
                {'name': '法国国旗', 'color': 'navy', 'pos': (200, 350), 'size': (110, 70)},
                {'name': '德国国旗', 'color': 'black', 'pos': (450, 400), 'size': (100, 65)}
            ]
            
            for flag in flags:
                x, y = flag['pos']
                w, h = flag['size']
                draw.rectangle([x, y, x + w, y + h], fill=flag['color'], outline='black', width=2)
                draw.text((x, y - 20), flag['name'], fill='black')
            
            # 保存测试图片
            test_path = "test_flags_dataset_integrated.jpg"
            image.save(test_path)
            
            self.current_image_path = test_path
            self.display_image(test_path)
            self.status_bar.showMessage("已创建测试图片")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"创建测试图片失败: {e}")
    
    def display_image(self, image_path):
        """显示图片"""
        try:
            if not os.path.exists(image_path):
                self.image_label.setText("❌ 图片文件不存在")
                return
            
            # 打开图片
            pixmap = QPixmap(image_path)
            if pixmap.isNull():
                self.image_label.setText("❌ 无法加载图片")
                return
            
            # 获取滚动区域的大小
            scroll_area = self.image_label.parent()
            if hasattr(scroll_area, 'size'):
                available_size = scroll_area.size()
                max_width = max(600, available_size.width() - 50)
                max_height = max(400, available_size.height() - 50)
            else:
                max_width = 800
                max_height = 600
            
            # 缩放图片以适应显示区域，但保持原始比例
            scaled_pixmap = pixmap.scaled(
                max_width, max_height, 
                Qt.AspectRatioMode.KeepAspectRatio, 
                Qt.TransformationMode.SmoothTransformation
            )
            
            # 更新显示
            self.image_label.setPixmap(scaled_pixmap)
            self.image_label.setScaledContents(False)  # 保持比例
            
            # 更新状态栏
            self.status_bar.showMessage(f"已加载图片: {os.path.basename(image_path)}")
            
        except Exception as e:
            self.image_label.setText(f"❌ 显示图片失败: {e}")
            QMessageBox.critical(self, "错误", f"显示图片失败: {e}")
    
    def start_detection(self):
        """开始检测"""
        if not self.current_image_path:
            QMessageBox.warning(self, "警告", "请先选择或创建图片")
            return
        
        # 禁用检测按钮
        self.detect_button.setEnabled(False)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        # 获取检测模式和置信度阈值
        detection_mode = self.detection_mode.currentText()
        confidence_threshold = self.confidence_slider.value() / 100.0
        
        if detection_mode == "数据集检测" and self.dataset_detector:
            # 使用数据集检测
            self.start_dataset_detection(confidence_threshold)
        else:
            # 使用基础检测
            self.start_basic_detection(confidence_threshold)
    
    def start_dataset_detection(self, confidence_threshold):
        """开始数据集检测"""
        # 创建数据集检测工作线程
        self.dataset_worker = DatasetWorker("detect_with_dataset", {
            'image_path': self.current_image_path,
            'confidence_threshold': confidence_threshold
        })
        self.dataset_worker.finished.connect(self.on_dataset_detection_finished)
        self.dataset_worker.error.connect(self.on_detection_error)
        self.dataset_worker.progress.connect(self.progress_bar.setValue)
        
        # 启动检测
        self.dataset_worker.start()
        self.status_bar.showMessage("正在使用数据集检测...")
    
    def start_basic_detection(self, confidence_threshold):
        """开始基础检测"""
        # 这里可以调用原来的基础检测方法
        # 为了简化，我们使用数据集检测作为默认
        self.start_dataset_detection(confidence_threshold)
    
    def on_dataset_detection_finished(self, result):
        """数据集检测完成回调"""
        self.detect_button.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.save_results_button.setEnabled(True)
        self.save_image_button.setEnabled(True)
        
        # 获取检测结果
        if self.dataset_detector:
            detections = self.dataset_detector.last_detections
            self.detections = detections
            
            if not detections:
                self.status_bar.showMessage("未检测到国旗")
                QMessageBox.information(self, "检测结果", "未检测到任何国旗")
                return
            
            # 更新结果显示
            self.update_results_display(detections)
            self.update_stats_display(detections)
            
            # 更新图片显示（如果有结果图片）
            if hasattr(self.dataset_detector, 'result_image_path'):
                self.display_image(self.dataset_detector.result_image_path)
            
            self.status_bar.showMessage(f"检测完成 - 发现 {len(detections)} 个国旗")
            QMessageBox.information(self, "检测完成", f"检测完成！发现 {len(detections)} 个国旗")
    
    def on_detection_error(self, error_message):
        """检测错误回调"""
        self.detect_button.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.status_bar.showMessage("检测失败")
        QMessageBox.critical(self, "检测错误", error_message)
    
    def update_results_display(self, detections):
        """更新结果显示"""
        self.results_table.setRowCount(len(detections))
        
        for i, detection in enumerate(detections):
            bbox = detection['bbox']
            # 使用正确的字段名
            country = detection.get('country', '未知')
            confidence = detection['confidence']
            
            # 填充表格数据
            self.results_table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.results_table.setItem(i, 1, QTableWidgetItem(country))
            self.results_table.setItem(i, 2, QTableWidgetItem(f"({bbox['x1']:.0f}, {bbox['y1']:.0f}) - ({bbox['x2']:.0f}, {bbox['y2']:.0f})"))
            self.results_table.setItem(i, 3, QTableWidgetItem(f"{bbox['width']:.0f} × {bbox['height']:.0f}"))
            self.results_table.setItem(i, 4, QTableWidgetItem(f"{confidence:.2f}"))
        
        # 切换到结果标签页
        self.tab_widget.setCurrentIndex(1)
    
    def update_stats_display(self, detections):
        """更新统计信息显示"""
        if not detections:
            self.stats_text.setText("无检测结果")
            return
        
        countries = list(set([det['country'] for det in detections]))
        avg_confidence = sum([det['confidence'] for det in detections]) / len(detections)
        
        stats_text = f"""📊 检测统计信息
{'='*50}

🏳️ 总国旗数: {len(detections)}
🌍 检测到的国家: {', '.join(countries)}
📈 平均置信度: {avg_confidence:.2f}

📋 详细统计:
"""
        
        for country in countries:
            country_detections = [det for det in detections if det['country'] == country]
            count = len(country_detections)
            avg_conf = sum([det['confidence'] for det in country_detections]) / count
            stats_text += f"  • {country}: {count}个 (平均置信度: {avg_conf:.2f})\n"
        
        self.stats_text.setText(stats_text)
    
    def load_default_image(self):
        """加载默认路径下的第一张图片"""
        try:
            if not os.path.exists(self.default_image_path):
                print(f"⚠️ 默认图片路径不存在: {self.default_image_path}")
                self.show_startup_message("⚠️ 默认图片路径不存在", "错误")
                return
            
            # 查找bmp文件
            bmp_files = []
            for file in os.listdir(self.default_image_path):
                if file.lower().endswith('.bmp'):
                    bmp_files.append(os.path.join(self.default_image_path, file))
            
            if not bmp_files:
                print(f"⚠️ 默认路径下没有找到bmp文件: {self.default_image_path}")
                self.show_startup_message("⚠️ 默认路径下没有找到bmp文件", "警告")
                return
            
            # 按文件名排序，选择第一张
            bmp_files.sort()
            first_image = bmp_files[0]
            image_name = os.path.basename(first_image)
            
            print(f"🖼️ 自动加载默认图片: {image_name}")
            
            # 显示启动提示框
            image_info = self.get_image_info(first_image)
            self.show_startup_message(f"🖼️ 自动加载默认图片: {image_name}\n\n{image_info}", "程序启动")
            
            # 加载图片
            self.current_image_path = first_image
            self.display_image(first_image)
            
            # 更新状态栏
            self.status_bar.showMessage(f"已自动加载: {image_name}")
            
        except Exception as e:
            print(f"❌ 加载默认图片失败: {e}")
            self.show_startup_message(f"❌ 加载默认图片失败: {e}", "错误")
    
    def get_image_info(self, image_path):
        """获取图片的基本信息"""
        try:
            # 获取文件大小
            file_size = os.path.getsize(image_path)
            file_size_mb = file_size / (1024 * 1024)
            
            # 使用PIL获取图片尺寸
            from PIL import Image
            with Image.open(image_path) as img:
                width, height = img.size
                mode = img.mode
                format_name = img.format
            
            # 格式化文件大小
            if file_size_mb < 1:
                size_str = f"{file_size / 1024:.1f} KB"
            else:
                size_str = f"{file_size_mb:.1f} MB"
            
            # 构建信息字符串
            info = f"📏 图片尺寸: {width} × {height} 像素\n"
            info += f"📁 文件大小: {size_str}\n"
            info += f"🎨 颜色模式: {mode}\n"
            info += f"📄 文件格式: {format_name}\n"
            info += f"📂 文件路径: {os.path.dirname(image_path)}"
            
            return info
            
        except Exception as e:
            return f"❌ 获取图片信息失败: {e}"
    
    def show_startup_message(self, message, title="信息"):
        """显示启动提示框"""
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setIcon(QMessageBox.Icon.Information)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Ok)
        
        # 设置字体
        font = QFont(PROGRAM_RULES['font_family'], PROGRAM_RULES['font_size'])
        msg_box.setFont(font)
        
        # 显示提示框
        msg_box.exec()
    
    def on_detection_item_double_clicked(self, item):
        """处理检测结果表格双击事件"""
        row = item.row()
        if row < len(self.detections):
            detection = self.detections[row]
            self.show_detection_details(detection, row + 1)
    
    def show_detection_details(self, detection, index):
        """显示检测详细信息弹窗"""
        dialog = DetectionDetailsDialog(detection, index, self.current_image_path, self)
        dialog.exec()
    
    def show_country_info(self, country):
        """显示国家信息"""
        if country in self.country_info:
            info = self.country_info[country]
            info_text = f"""国家: {country}
英文名: {info['name_en']}
大洲: {info['continent']}
首都: {info['capital']}
人口: {info['population']}
面积: {info['area']}
"""
            self.country_info_text.setText(info_text)
    
    def save_results(self):
        """保存检测结果"""
        if not self.detections:
            QMessageBox.warning(self, "警告", "没有检测结果可保存")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存检测结果",
            f"flag_detection_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            "JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                confidence_threshold = self.confidence_slider.value() / 100.0
                
                result_data = {
                    'timestamp': datetime.now().isoformat(),
                    'input_image': self.current_image_path,
                    'confidence_threshold': confidence_threshold,
                    'detection_mode': self.detection_mode.currentText(),
                    'detections': self.detections,
                    'summary': {
                        'total_flags': len(self.detections),
                        'countries': list(set([det['country'] for det in self.detections])),
                        'average_confidence': sum([det['confidence'] for det in self.detections]) / len(self.detections)
                    }
                }
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(result_data, f, ensure_ascii=False, indent=2)
                
                QMessageBox.information(self, "成功", f"结果已保存到: {file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存失败: {e}")
    
    def save_image(self):
        """保存结果图片"""
        if not hasattr(self.dataset_detector, 'result_image_path') or not os.path.exists(self.dataset_detector.result_image_path):
            QMessageBox.warning(self, "警告", "没有结果图片可保存")
            return
        
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存结果图片",
            f"detected_flags_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg",
            "JPEG文件 (*.jpg);;PNG文件 (*.png);;所有文件 (*.*)"
        )
        
        if file_path:
            try:
                shutil.copy2(self.dataset_detector.result_image_path, file_path)
                QMessageBox.information(self, "成功", f"图片已保存到: {file_path}")
                
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存失败: {e}")

def main():
    """主函数"""
    app = QApplication(sys.argv)
    
    # 设置应用程序信息
    app.setApplicationName("国旗识别系统 - 集成数据集版本")
    app.setApplicationVersion("2.0")
    app.setOrganizationName("Flag Recognition System")
    
    # 创建主窗口
    window = FlagRecognitionGUI()
    window.show()
    
    # 运行应用程序
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
