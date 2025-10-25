import cv2
import numpy as np
import torch
from ultralytics import YOLO
import os
from typing import List, Tuple, Dict
import json

class FlagDetector:
    """国旗检测器类，用于检测图片中的国旗位置和大小"""
    
    def __init__(self, model_path: str = None):
        """
        初始化国旗检测器
        
        Args:
            model_path: 预训练模型路径，如果为None则使用默认模型
        """
        self.model = None
        self.country_names = self._load_country_names()
        
        # 尝试加载预训练模型
        if model_path and os.path.exists(model_path):
            self.model = YOLO(model_path)
        else:
            # 使用通用的目标检测模型
            self.model = YOLO('yolov8n.pt')
    
    def _load_country_names(self) -> Dict[int, str]:
        """加载国家名称映射"""
        # 这里是一个简化的国家名称映射
        # 在实际应用中，您需要根据您的模型训练结果来调整
        country_mapping = {
            0: "中国",
            1: "美国", 
            2: "英国",
            3: "法国",
            4: "德国",
            5: "日本",
            6: "韩国",
            7: "俄罗斯",
            8: "加拿大",
            9: "澳大利亚",
            10: "巴西",
            11: "印度",
            12: "意大利",
            13: "西班牙",
            14: "荷兰",
            15: "瑞士",
            16: "瑞典",
            17: "挪威",
            18: "丹麦",
            19: "芬兰",
            20: "波兰",
            21: "捷克",
            22: "匈牙利",
            23: "奥地利",
            24: "比利时",
            25: "葡萄牙",
            26: "希腊",
            27: "土耳其",
            28: "以色列",
            29: "沙特阿拉伯",
            30: "埃及",
            31: "南非",
            32: "墨西哥",
            33: "阿根廷",
            34: "智利",
            35: "新西兰",
            36: "泰国",
            37: "越南",
            38: "菲律宾",
            39: "印度尼西亚",
            40: "马来西亚",
            41: "新加坡",
            42: "其他"
        }
        return country_mapping
    
    def detect_flags(self, image_path: str, confidence_threshold: float = 0.5) -> List[Dict]:
        """
        检测图片中的国旗
        
        Args:
            image_path: 图片路径
            confidence_threshold: 置信度阈值
            
        Returns:
            检测结果列表，每个结果包含位置、大小和国家信息
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"图片文件不存在: {image_path}")
        
        # 读取图片
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"无法读取图片: {image_path}")
        
        # 使用YOLO模型进行检测
        results = self.model(image, conf=confidence_threshold)
        
        detections = []
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for i, box in enumerate(boxes):
                    # 获取边界框坐标
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = box.conf[0].cpu().numpy()
                    class_id = int(box.cls[0].cpu().numpy())
                    
                    # 计算位置和大小
                    width = x2 - x1
                    height = y2 - y1
                    center_x = (x1 + x2) / 2
                    center_y = (y1 + y2) / 2
                    
                    # 获取国家名称
                    country_name = self.country_names.get(class_id, "未知国家")
                    
                    detection = {
                        'bbox': {
                            'x1': float(x1),
                            'y1': float(y1),
                            'x2': float(x2),
                            'y2': float(y2),
                            'width': float(width),
                            'height': float(height),
                            'center_x': float(center_x),
                            'center_y': float(center_y)
                        },
                        'confidence': float(confidence),
                        'country': country_name,
                        'class_id': class_id
                    }
                    detections.append(detection)
        
        return detections
    
    def visualize_detections(self, image_path: str, detections: List[Dict], output_path: str = None) -> np.ndarray:
        """
        在图片上可视化检测结果
        
        Args:
            image_path: 原始图片路径
            detections: 检测结果列表
            output_path: 输出图片路径，如果为None则返回numpy数组
            
        Returns:
            带有检测框的图片
        """
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"无法读取图片: {image_path}")
        
        # 在图片上绘制检测框
        for detection in detections:
            bbox = detection['bbox']
            confidence = detection['confidence']
            country = detection['country']
            
            # 绘制边界框
            cv2.rectangle(image, 
                         (int(bbox['x1']), int(bbox['y1'])), 
                         (int(bbox['x2']), int(bbox['y2'])), 
                         (0, 255, 0), 2)
            
            # 添加标签
            label = f"{country}: {confidence:.2f}"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
            
            # 绘制标签背景
            cv2.rectangle(image,
                         (int(bbox['x1']), int(bbox['y1'] - label_size[1] - 10)),
                         (int(bbox['x1'] + label_size[0]), int(bbox['y1'])),
                         (0, 255, 0), -1)
            
            # 绘制标签文字
            cv2.putText(image, label,
                       (int(bbox['x1']), int(bbox['y1'] - 5)),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
        
        # 保存或返回结果
        if output_path:
            cv2.imwrite(output_path, image)
        
        return image
    
    def get_detection_summary(self, detections: List[Dict]) -> Dict:
        """
        获取检测结果摘要
        
        Args:
            detections: 检测结果列表
            
        Returns:
            检测摘要信息
        """
        if not detections:
            return {
                'total_flags': 0,
                'countries': [],
                'average_confidence': 0.0,
                'largest_flag': None,
                'smallest_flag': None
            }
        
        countries = [det['country'] for det in detections]
        confidences = [det['confidence'] for det in detections]
        areas = [det['bbox']['width'] * det['bbox']['height'] for det in detections]
        
        # 找到最大和最小的国旗
        largest_idx = areas.index(max(areas))
        smallest_idx = areas.index(min(areas))
        
        return {
            'total_flags': len(detections),
            'countries': list(set(countries)),
            'average_confidence': sum(confidences) / len(confidences),
            'largest_flag': {
                'country': detections[largest_idx]['country'],
                'size': areas[largest_idx],
                'confidence': detections[largest_idx]['confidence']
            },
            'smallest_flag': {
                'country': detections[smallest_idx]['country'],
                'size': areas[smallest_idx],
                'confidence': detections[smallest_idx]['confidence']
            }
        }

def main():
    """主函数，用于测试国旗检测功能"""
    detector = FlagDetector()
    
    # 测试图片路径（您需要提供实际的图片路径）
    test_image = "test_flag.jpg"
    
    if os.path.exists(test_image):
        try:
            # 检测国旗
            detections = detector.detect_flags(test_image)
            
            # 打印检测结果
            print(f"检测到 {len(detections)} 个国旗:")
            for i, detection in enumerate(detections):
                bbox = detection['bbox']
                print(f"国旗 {i+1}:")
                print(f"  国家: {detection['country']}")
                print(f"  位置: ({bbox['x1']:.1f}, {bbox['y1']:.1f}) - ({bbox['x2']:.1f}, {bbox['y2']:.1f})")
                print(f"  大小: {bbox['width']:.1f} x {bbox['height']:.1f}")
                print(f"  置信度: {detection['confidence']:.2f}")
                print()
            
            # 可视化结果
            output_image = detector.visualize_detections(test_image, detections, "detected_flags.jpg")
            print("检测结果已保存到 detected_flags.jpg")
            
            # 显示摘要
            summary = detector.get_detection_summary(detections)
            print("检测摘要:")
            print(f"  总国旗数: {summary['total_flags']}")
            print(f"  检测到的国家: {', '.join(summary['countries'])}")
            print(f"  平均置信度: {summary['average_confidence']:.2f}")
            
        except Exception as e:
            print(f"检测过程中出现错误: {e}")
    else:
        print(f"测试图片 {test_image} 不存在，请提供一张包含国旗的图片进行测试")

if __name__ == "__main__":
    main()

