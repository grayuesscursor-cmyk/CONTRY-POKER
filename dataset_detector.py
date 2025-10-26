#!/usr/bin/env python3
"""
基于真实数据集的国旗检测系统
使用生成的数据集进行更准确的检测
"""

import os
import cv2
import numpy as np
from PIL import Image
import json
from datetime import datetime
import glob

class FlagDetectionSystem:
    """基于数据集的国旗检测系统"""
    
    def __init__(self, dataset_dir="flag_dataset"):
        """初始化检测系统"""
        self.dataset_dir = dataset_dir
        self.samples_dir = os.path.join(dataset_dir, "samples")
        self.annotations_dir = os.path.join(dataset_dir, "annotations")
        
        # 加载国旗尺寸约束规则
        self.flag_width = int(os.environ.get('FLAG_RECOGNITION_FLAG_WIDTH', '53'))
        self.flag_height = int(os.environ.get('FLAG_RECOGNITION_FLAG_HEIGHT', '74'))
        self.size_constraint = os.environ.get('FLAG_RECOGNITION_FLAG_SIZE_CONSTRAINT', '0') == '1'
        
        # 加载数据集信息
        self.dataset_info = self.load_dataset_info()
        self.country_patterns = self.load_country_patterns()
        
        print(f"✅ 数据集加载完成: {self.dataset_info['total_samples']} 个样本")
        print(f"🌍 支持国家: {len(self.dataset_info['countries'])} 个")
        if self.size_constraint:
            print(f"📏 国旗尺寸约束: {self.flag_width}×{self.flag_height} 像素")
    
    def load_dataset_info(self):
        """加载数据集信息"""
        info_file = os.path.join(self.dataset_dir, "dataset_info.json")
        if os.path.exists(info_file):
            with open(info_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"total_samples": 0, "countries": []}
    
    def load_country_patterns(self):
        """加载国家图案信息"""
        patterns = {}
        for country_info in self.dataset_info.get("countries", []):
            patterns[country_info["name"]] = {
                "pattern": country_info["pattern"],
                "colors": country_info["colors"],
                "samples": country_info.get("samples", 0)
            }
        return patterns
    
    def is_valid_flag_size(self, bbox):
        """检查检测区域是否符合国旗尺寸约束"""
        if not self.size_constraint:
            return True
        
        width = bbox['width']
        height = bbox['height']
        
        # 允许更大的误差范围（±50%）
        width_tolerance = self.flag_width * 0.5
        height_tolerance = self.flag_height * 0.5
        
        width_valid = abs(width - self.flag_width) <= width_tolerance
        height_valid = abs(height - self.flag_height) <= height_tolerance
        
        return width_valid and height_valid
    
    def detect_flags_in_image(self, image_path, confidence_threshold=0.1):
        """在图片中检测国旗"""
        if not os.path.exists(image_path):
            print(f"❌ 图片文件不存在: {image_path}")
            return []
        
        # 读取图片
        image = cv2.imread(image_path)
        if image is None:
            print(f"❌ 无法读取图片: {image_path}")
            return []
        
        print(f"🔍 正在检测图片: {os.path.basename(image_path)}")
        print(f"📏 图片尺寸: {image.shape[1]} x {image.shape[0]}")
        
        # 使用多种检测方法
        detections = []
        
        # 方法1: 基于颜色和形状的检测
        color_detections = self.detect_by_color_pattern(image, confidence_threshold)
        detections.extend(color_detections)
        
        # 方法2: 基于模板匹配的检测
        template_detections = self.detect_by_template_matching(image, confidence_threshold)
        detections.extend(template_detections)
        
        # 调试信息：显示检测到的候选
        if template_detections:
            print(f"🔍 模板匹配候选详情:")
            for i, det in enumerate(template_detections):
                print(f"  {i+1}. {det['country']} - 置信度: {det['confidence']:.3f} - 位置: {det['bbox']['x1']:.0f},{det['bbox']['y1']:.0f}")
        
        # 方法3: 基于轮廓分析的检测
        contour_detections = self.detect_by_contour_analysis(image, confidence_threshold)
        detections.extend(contour_detections)
        
        # 去重和合并结果
        detections = self.merge_detections(detections)
        
        print(f"✅ 检测完成！发现 {len(detections)} 个国旗")
        return detections
    
    def detect_by_color_pattern(self, image, confidence_threshold):
        """基于颜色图案检测"""
        detections = []
        height, width = image.shape[:2]
        
        # 转换为HSV颜色空间
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        for country, pattern_info in self.country_patterns.items():
            colors = pattern_info["colors"]
            pattern = pattern_info["pattern"]
            
            # 根据图案类型进行检测
            if pattern == "horizontal_stripes":
                detections.extend(self.detect_horizontal_stripes(image, hsv, colors, country))
            elif pattern == "vertical_stripes":
                detections.extend(self.detect_vertical_stripes(image, hsv, colors, country))
            elif pattern == "circle":
                detections.extend(self.detect_circle_pattern(image, hsv, colors, country))
            elif pattern == "cross":
                detections.extend(self.detect_cross_pattern(image, hsv, colors, country))
            elif pattern == "stars_and_stripes":
                detections.extend(self.detect_stars_and_stripes(image, hsv, colors, country))
            elif pattern == "union_jack":
                detections.extend(self.detect_union_jack(image, hsv, colors, country))
        
        return detections
    
    def detect_horizontal_stripes(self, image, hsv, colors, country):
        """检测水平条纹国旗"""
        detections = []
        
        # 检测每种颜色
        for i, color_hex in enumerate(colors):
            color_rgb = self.hex_to_rgb(color_hex)
            color_hsv = self.rgb_to_hsv(color_rgb)
            
            # 创建颜色掩码
            h_value = max(0, color_hsv[0] - 10)
            lower = np.array([h_value, 50, 50])
            upper = np.array([min(179, color_hsv[0] + 10), 255, 255])
            mask = cv2.inRange(hsv, lower, upper)
            
            # 查找轮廓
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 1000:  # 过滤小区域
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # 检查长宽比（国旗通常是矩形的）
                    aspect_ratio = w / h
                    if 0.5 < aspect_ratio < 2.0:
                        bbox = {
                            'x1': float(x),
                            'y1': float(y),
                            'x2': float(x + w),
                            'y2': float(y + h),
                            'width': float(w),
                            'height': float(h),
                            'center_x': float(x + w / 2),
                            'center_y': float(y + h / 2)
                        }
                        
                        # 应用尺寸约束
                        if self.is_valid_flag_size(bbox):
                            confidence = min(0.7, 0.3 + area / 20000)  # 提高敏感度
                            
                            detection = {
                                'bbox': bbox,
                                'confidence': confidence,
                                'country': country,
                                'method': 'color_pattern',
                                'pattern': 'horizontal_stripes'
                            }
                            detections.append(detection)
        
        return detections
    
    def detect_vertical_stripes(self, image, hsv, colors, country):
        """检测垂直条纹国旗"""
        detections = []
        
        # 类似水平条纹，但检查垂直方向
        for color_hex in colors:
            color_rgb = self.hex_to_rgb(color_hex)
            color_hsv = self.rgb_to_hsv(color_rgb)
            
            lower = np.array([color_hsv[0] - 10, 50, 50])
            upper = np.array([color_hsv[0] + 10, 255, 255])
            mask = cv2.inRange(hsv, lower, upper)
            
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 1000:
                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = w / h
                    
                    # 垂直条纹的长宽比通常较小
                    if 0.3 < aspect_ratio < 1.0:
                        confidence = min(0.9, 0.5 + area / 10000)
                        
                        detection = {
                            'bbox': {
                                'x1': float(x),
                                'y1': float(y),
                                'x2': float(x + w),
                                'y2': float(y + h),
                                'width': float(w),
                                'height': float(h),
                                'center_x': float(x + w / 2),
                                'center_y': float(y + h / 2)
                            },
                            'confidence': confidence,
                            'country': country,
                            'method': 'color_pattern',
                            'pattern': 'vertical_stripes'
                        }
                        detections.append(detection)
        
        return detections
    
    def detect_circle_pattern(self, image, hsv, colors, country):
        """检测圆形图案国旗（如日本国旗）"""
        detections = []
        
        # 检测主要颜色
        for color_hex in colors:
            color_rgb = self.hex_to_rgb(color_hex)
            color_hsv = self.rgb_to_hsv(color_rgb)
            
            lower = np.array([color_hsv[0] - 15, 50, 50])
            upper = np.array([color_hsv[0] + 15, 255, 255])
            mask = cv2.inRange(hsv, lower, upper)
            
            # 使用霍夫圆检测
            circles = cv2.HoughCircles(
                mask, cv2.HOUGH_GRADIENT, 1, 20,
                param1=50, param2=30, minRadius=10, maxRadius=100
            )
            
            if circles is not None:
                circles = np.round(circles[0, :]).astype("int")
                for (x, y, r) in circles:
                    confidence = min(0.9, 0.6 + r / 50)
                    
                    detection = {
                        'bbox': {
                            'x1': float(x - r),
                            'y1': float(y - r),
                            'x2': float(x + r),
                            'y2': float(y + r),
                            'width': float(2 * r),
                            'height': float(2 * r),
                            'center_x': float(x),
                            'center_y': float(y)
                        },
                        'confidence': confidence,
                        'country': country,
                        'method': 'circle_detection',
                        'pattern': 'circle'
                    }
                    detections.append(detection)
        
        return detections
    
    def detect_cross_pattern(self, image, hsv, colors, country):
        """检测十字图案国旗（北欧国家）"""
        detections = []
        
        # 检测十字的线条
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # 使用霍夫线检测，提高阈值减少误检
        lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=300)
        
        if lines is not None:
            # 分析线条交叉点
            horizontal_lines = []
            vertical_lines = []
            
            for line in lines:
                rho, theta = line[0]
                if abs(theta) < np.pi/4 or abs(theta - np.pi) < np.pi/4:
                    horizontal_lines.append(line[0])
                elif abs(theta - np.pi/2) < np.pi/4:
                    vertical_lines.append(line[0])
            
            # 需要足够的线条数量，减少误检
            if len(horizontal_lines) >= 3 and len(vertical_lines) >= 3:
                # 估算十字位置
                height, width = image.shape[:2]
                center_x, center_y = width // 2, height // 2
                
                # 更保守的置信度计算
                confidence = min(0.6, 0.2 + len(horizontal_lines) * len(vertical_lines) / 20)
                
                bbox = {
                    'x1': float(center_x - 30),
                    'y1': float(center_y - 20),
                    'x2': float(center_x + 30),
                    'y2': float(center_y + 20),
                    'width': 60.0,
                    'height': 40.0,
                    'center_x': float(center_x),
                    'center_y': float(center_y)
                }
                
                # 应用尺寸约束
                if self.is_valid_flag_size(bbox):
                    detection = {
                        'bbox': bbox,
                        'confidence': confidence,
                        'country': country,
                        'method': 'cross_detection',
                        'pattern': 'cross'
                    }
                    detections.append(detection)
        
        return detections
    
    def detect_stars_and_stripes(self, image, hsv, colors, country):
        """检测星条旗（美国国旗）"""
        detections = []
        
        # 检测红色和蓝色
        red_detections = self.detect_color_regions(image, hsv, colors[0])  # 红色
        blue_detections = self.detect_color_regions(image, hsv, colors[2])  # 蓝色
        
        # 如果同时检测到红色和蓝色区域，可能是美国国旗
        if red_detections and blue_detections:
            for red_det in red_detections:
                for blue_det in blue_detections:
                    # 检查位置关系
                    if self.is_adjacent_regions(red_det['bbox'], blue_det['bbox']):
                        confidence = (red_det['confidence'] + blue_det['confidence']) / 2
                        
                        detection = {
                            'bbox': self.merge_bboxes(red_det['bbox'], blue_det['bbox']),
                            'confidence': confidence,
                            'country': country,
                            'method': 'stars_and_stripes',
                            'pattern': 'stars_and_stripes'
                        }
                        detections.append(detection)
        
        return detections
    
    def detect_union_jack(self, image, hsv, colors, country):
        """检测英国国旗"""
        detections = []
        
        # 检测蓝色背景
        blue_detections = self.detect_color_regions(image, hsv, colors[0])
        
        for blue_det in blue_detections:
            # 在蓝色区域内检测白色和红色线条
            bbox = blue_det['bbox']
            roi = image[int(bbox['y1']):int(bbox['y2']), 
                       int(bbox['x1']):int(bbox['x2'])]
            
            if roi.size > 0:
                roi_hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
                
                # 检测白色线条
                white_mask = cv2.inRange(roi_hsv, np.array([0, 0, 200]), np.array([180, 30, 255]))
                white_lines = cv2.HoughLines(white_mask, 1, np.pi/180, threshold=20)
                
                # 检测红色线条
                red_mask = cv2.inRange(roi_hsv, np.array([0, 50, 50]), np.array([10, 255, 255]))
                red_lines = cv2.HoughLines(red_mask, 1, np.pi/180, threshold=20)
                
                if white_lines is not None and red_lines is not None:
                    confidence = min(0.9, blue_det['confidence'] + 0.2)
                    
                    detection = {
                        'bbox': blue_det['bbox'],
                        'confidence': confidence,
                        'country': country,
                        'method': 'union_jack',
                        'pattern': 'union_jack'
                    }
                    detections.append(detection)
        
        return detections
    
    def detect_by_template_matching(self, image, confidence_threshold):
        """基于模板匹配检测"""
        detections = []
        
        # 获取数据集中的样本作为模板
        sample_files = glob.glob(os.path.join(self.samples_dir, "*.jpg"))
        
        # 限制模板数量，避免计算时间过长
        max_templates = min(5, len(sample_files))
        sample_files = sample_files[:max_templates]
        
        print(f"🔍 使用 {len(sample_files)} 个模板进行匹配...")
        
        for i, sample_file in enumerate(sample_files):
            template = cv2.imread(sample_file)
            if template is None:
                continue
            
            # 如果模板太大，缩放模板
            if template.shape[0] > image.shape[0] or template.shape[1] > image.shape[1]:
                scale = min(image.shape[0] / template.shape[0], image.shape[1] / template.shape[1])
                new_width = int(template.shape[1] * scale)
                new_height = int(template.shape[0] * scale)
                template = cv2.resize(template, (new_width, new_height))
            
            # 模板匹配
            result = cv2.matchTemplate(image, template, cv2.TM_CCOEFF_NORMED)
            # 提高模板匹配的阈值
            template_threshold = max(confidence_threshold, 0.2)
            locations = np.where(result >= template_threshold)
            
            # 获取国家名称
            filename = os.path.basename(sample_file)
            country = filename.split('_')[0]
            
            # 限制检测结果数量，避免过多结果
            max_detections_per_template = 3
            detection_count = 0
            
            for pt in zip(*locations[::-1]):
                if detection_count >= max_detections_per_template:
                    break
                    
                h, w = template.shape[:2]
                confidence = result[pt[1], pt[0]]
                
                bbox = {
                    'x1': float(pt[0]),
                    'y1': float(pt[1]),
                    'x2': float(pt[0] + w),
                    'y2': float(pt[1] + h),
                    'width': float(w),
                    'height': float(h),
                    'center_x': float(pt[0] + w / 2),
                    'center_y': float(pt[1] + h / 2)
                }
                
                # 应用尺寸约束
                if self.is_valid_flag_size(bbox):
                    detection = {
                        'bbox': bbox,
                        'confidence': float(confidence),
                        'country': country,
                        'method': 'template_matching',
                        'pattern': 'template'
                    }
                    detections.append(detection)
                    detection_count += 1
        
        print(f"✅ 模板匹配完成，发现 {len(detections)} 个候选")
        return detections
    
    def detect_by_contour_analysis(self, image, confidence_threshold):
        """基于轮廓分析检测"""
        detections = []
        
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 边缘检测
        edges = cv2.Canny(gray, 50, 150)
        
        # 查找轮廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # 限制处理的轮廓数量
        max_contours = min(20, len(contours))
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:max_contours]
        
        print(f"🔍 分析 {len(contours)} 个轮廓...")
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 2000:  # 过滤小轮廓
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = w / h
                
                # 更严格的国旗形状检查
                if 0.5 < aspect_ratio < 2.0 and area > 5000:  # 增加最小面积要求
                    # 检查轮廓的矩形度（国旗应该是比较规整的矩形）
                    contour_area = cv2.contourArea(contour)
                    rect_area = w * h
                    rectangularity = contour_area / rect_area if rect_area > 0 else 0
                    
                    # 矩形度应该比较高（国旗形状规整）
                    if rectangularity > 0.7:
                        bbox = {
                            'x1': float(x),
                            'y1': float(y),
                            'x2': float(x + w),
                            'y2': float(y + h),
                            'width': float(w),
                            'height': float(h),
                            'center_x': float(x + w / 2),
                            'center_y': float(y + h / 2)
                        }
                        
                        # 应用尺寸约束
                        if self.is_valid_flag_size(bbox):
                            # 分析轮廓内的颜色
                            roi = image[y:y+h, x:x+w]
                            if roi.size > 0:
                                dominant_colors = self.get_dominant_colors(roi)
                                
                                # 根据颜色推测国家
                                country = self.predict_country_by_colors(dominant_colors)
                                if country:
                                    # 更保守的置信度计算
                                    confidence = min(0.8, 0.3 + rectangularity * 0.4 + area / 30000)
                                    
                                    detection = {
                                        'bbox': bbox,
                                        'confidence': confidence,
                                        'country': country,
                                        'method': 'contour_analysis',
                                        'pattern': 'contour'
                                    }
                                    detections.append(detection)
        
        print(f"✅ 轮廓分析完成，发现 {len(detections)} 个候选")
        return detections
    
    def merge_detections(self, detections):
        """合并和去重检测结果"""
        if not detections:
            return []
        
        # 按置信度排序
        detections.sort(key=lambda x: x['confidence'], reverse=True)
        
        merged = []
        for detection in detections:
            # 检查是否与已有检测重叠
            is_duplicate = False
            for existing in merged:
                if self.bbox_overlap(detection['bbox'], existing['bbox']) > 0.5:
                    is_duplicate = True
                    # 保留置信度更高的
                    if detection['confidence'] > existing['confidence']:
                        merged.remove(existing)
                        merged.append(detection)
                    break
            
            if not is_duplicate:
                merged.append(detection)
        
        return merged
    
    def bbox_overlap(self, bbox1, bbox2):
        """计算两个边界框的重叠度"""
        x1 = max(bbox1['x1'], bbox2['x1'])
        y1 = max(bbox1['y1'], bbox2['y1'])
        x2 = min(bbox1['x2'], bbox2['x2'])
        y2 = min(bbox1['y2'], bbox2['y2'])
        
        if x2 <= x1 or y2 <= y1:
            return 0
        
        intersection = (x2 - x1) * (y2 - y1)
        area1 = (bbox1['x2'] - bbox1['x1']) * (bbox1['y2'] - bbox1['y1'])
        area2 = (bbox2['x2'] - bbox2['x1']) * (bbox2['y2'] - bbox2['y1'])
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0
    
    def hex_to_rgb(self, hex_color):
        """十六进制颜色转RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def rgb_to_hsv(self, rgb):
        """RGB转HSV"""
        rgb_normalized = np.array(rgb) / 255.0
        hsv = cv2.cvtColor(np.uint8([[rgb_normalized]]), cv2.COLOR_RGB2HSV)[0][0]
        return hsv
    
    def detect_color_regions(self, image, hsv, color_hex):
        """检测特定颜色的区域"""
        color_rgb = self.hex_to_rgb(color_hex)
        color_hsv = self.rgb_to_hsv(color_rgb)
        
        lower = np.array([color_hsv[0] - 15, 50, 50])
        upper = np.array([color_hsv[0] + 15, 255, 255])
        mask = cv2.inRange(hsv, lower, upper)
        
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        detections = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 500:
                x, y, w, h = cv2.boundingRect(contour)
                confidence = min(0.9, 0.3 + area / 10000)
                
                detection = {
                    'bbox': {
                        'x1': float(x),
                        'y1': float(y),
                        'x2': float(x + w),
                        'y2': float(y + h),
                        'width': float(w),
                        'height': float(h),
                        'center_x': float(x + w / 2),
                        'center_y': float(y + h / 2)
                    },
                    'confidence': confidence
                }
                detections.append(detection)
        
        return detections
    
    def is_adjacent_regions(self, bbox1, bbox2):
        """检查两个区域是否相邻"""
        distance = np.sqrt((bbox1['center_x'] - bbox2['center_x'])**2 + 
                          (bbox1['center_y'] - bbox2['center_y'])**2)
        return distance < 100
    
    def merge_bboxes(self, bbox1, bbox2):
        """合并两个边界框"""
        return {
            'x1': min(bbox1['x1'], bbox2['x1']),
            'y1': min(bbox1['y1'], bbox2['y1']),
            'x2': max(bbox1['x2'], bbox2['x2']),
            'y2': max(bbox1['y2'], bbox2['y2']),
            'width': max(bbox1['x2'], bbox2['x2']) - min(bbox1['x1'], bbox2['x1']),
            'height': max(bbox1['y2'], bbox2['y2']) - min(bbox1['y1'], bbox2['y1']),
            'center_x': (min(bbox1['x1'], bbox2['x1']) + max(bbox1['x2'], bbox2['x2'])) / 2,
            'center_y': (min(bbox1['y1'], bbox2['y1']) + max(bbox1['y2'], bbox2['y2'])) / 2
        }
    
    def get_dominant_colors(self, image):
        """获取图像的主要颜色"""
        # 简化版本：返回前3个主要颜色
        pixels = image.reshape(-1, 3)
        unique_colors = np.unique(pixels, axis=0)
        return unique_colors[:3]
    
    def predict_country_by_colors(self, colors):
        """根据颜色预测国家"""
        # 改进的颜色匹配逻辑
        best_match = None
        best_score = 0
        
        for country, pattern_info in self.country_patterns.items():
            country_colors = pattern_info["colors"]
            total_score = 0
            matched_colors = 0
            
            for country_color in country_colors:
                country_rgb = self.hex_to_rgb(country_color)
                min_distance = float('inf')
                
                for color in colors:
                    distance = np.linalg.norm(color - country_rgb)
                    min_distance = min(min_distance, distance)
                
                # 更严格的颜色匹配阈值
                if min_distance < 30:  # 从50降低到30
                    matched_colors += 1
                    # 距离越小，分数越高
                    score = max(0, 1 - min_distance / 30)
                    total_score += score
            
            # 需要匹配至少70%的颜色，且总分超过阈值
            if matched_colors >= len(country_colors) * 0.7 and total_score > best_score:
                best_match = country
                best_score = total_score
        
        # 只有分数足够高才返回匹配结果
        return best_match if best_score > 1.5 else None
    
    def generate_visualization(self, image_path, detections):
        """生成检测结果可视化图片"""
        if not detections:
            return image_path
        
        # 读取原图
        image = cv2.imread(image_path)
        if image is None:
            return image_path
        
        # 在图片上绘制检测结果
        result_image = image.copy()
        
        for i, detection in enumerate(detections):
            bbox = detection['bbox']
            country = detection['country']
            confidence = detection['confidence']
            
            # 绘制边界框
            x1, y1 = int(bbox['x1']), int(bbox['y1'])
            x2, y2 = int(bbox['x2']), int(bbox['y2'])
            
            # 根据置信度选择颜色
            if confidence > 0.7:
                color = (0, 255, 0)  # 绿色 - 高置信度
            elif confidence > 0.5:
                color = (0, 255, 255)  # 黄色 - 中等置信度
            else:
                color = (0, 0, 255)  # 红色 - 低置信度
            
            # 绘制矩形框
            cv2.rectangle(result_image, (x1, y1), (x2, y2), color, 2)
            
            # 绘制标签
            label = f"{country} ({confidence:.2f})"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
            
            # 标签背景
            cv2.rectangle(result_image, (x1, y1 - label_size[1] - 10), 
                         (x1 + label_size[0], y1), color, -1)
            
            # 标签文字
            cv2.putText(result_image, label, (x1, y1 - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # 保存结果图片
        result_dir = "detection_results"
        os.makedirs(result_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_filename = f"detection_result_{timestamp}.jpg"
        result_path = os.path.join(result_dir, result_filename)
        
        cv2.imwrite(result_path, result_image)
        print(f"✅ 检测结果已保存: {result_path}")
        
        return result_path

def main():
    """主函数"""
    print("🏳️ 基于数据集的国旗检测系统")
    print("="*50)
    
    # 初始化检测系统
    detector = FlagDetectionSystem()
    
    # 测试检测功能
    test_samples = glob.glob("flag_dataset/test_samples/*.jpg")
    
    if test_samples:
        print(f"\n🧪 测试检测功能...")
        for test_file in test_samples[:3]:  # 测试前3个文件
            print(f"\n📁 测试文件: {os.path.basename(test_file)}")
            detections = detector.detect_flags_in_image(test_file, 0.3)
            
            if detections:
                print(f"✅ 检测到 {len(detections)} 个国旗:")
                for i, detection in enumerate(detections):
                    print(f"  {i+1}. {detection['country']} (置信度: {detection['confidence']:.2f})")
                    print(f"     位置: ({detection['bbox']['x1']:.0f}, {detection['bbox']['y1']:.0f}) - ({detection['bbox']['x2']:.0f}, {detection['bbox']['y2']:.0f})")
                    print(f"     方法: {detection['method']}")
            else:
                print("❌ 未检测到国旗")
    else:
        print("❌ 未找到测试样本")
    
    print(f"\n🎉 检测系统测试完成！")

if __name__ == "__main__":
    main()
