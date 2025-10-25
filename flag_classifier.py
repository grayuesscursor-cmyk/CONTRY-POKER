import torch
import torch.nn as nn
import torchvision.transforms as transforms
from PIL import Image
import cv2
import numpy as np
import requests
import json
from typing import List, Dict, Tuple
import os

class FlagClassifier:
    """国旗分类器，用于识别国旗对应的国家"""
    
    def __init__(self, model_path: str = None):
        """
        初始化国旗分类器
        
        Args:
            model_path: 预训练模型路径
        """
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self.country_names = self._load_country_names()
        self.transform = self._get_transform()
        
        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
        else:
            # 使用预训练的ResNet模型作为基础
            self._load_pretrained_model()
    
    def _load_country_names(self) -> Dict[int, str]:
        """加载国家名称映射"""
        return {
            0: "中国", 1: "美国", 2: "英国", 3: "法国", 4: "德国",
            5: "日本", 6: "韩国", 7: "俄罗斯", 8: "加拿大", 9: "澳大利亚",
            10: "巴西", 11: "印度", 12: "意大利", 13: "西班牙", 14: "荷兰",
            15: "瑞士", 16: "瑞典", 17: "挪威", 18: "丹麦", 19: "芬兰",
            20: "波兰", 21: "捷克", 22: "匈牙利", 23: "奥地利", 24: "比利时",
            25: "葡萄牙", 26: "希腊", 27: "土耳其", 28: "以色列", 29: "沙特阿拉伯",
            30: "埃及", 31: "南非", 32: "墨西哥", 33: "阿根廷", 34: "智利",
            35: "新西兰", 36: "泰国", 37: "越南", 38: "菲律宾", 39: "印度尼西亚",
            40: "马来西亚", 41: "新加坡", 42: "其他"
        }
    
    def _get_transform(self):
        """获取图像预处理变换"""
        return transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], 
                               std=[0.229, 0.224, 0.225])
        ])
    
    def _load_pretrained_model(self):
        """加载预训练模型"""
        import torchvision.models as models
        
        # 使用ResNet18作为基础模型
        self.model = models.resnet18(pretrained=True)
        # 修改最后一层以适应我们的分类任务
        num_classes = len(self.country_names)
        self.model.fc = nn.Linear(self.model.fc.in_features, num_classes)
        self.model = self.model.to(self.device)
        
        # 设置为评估模式
        self.model.eval()
    
    def load_model(self, model_path: str):
        """加载训练好的模型"""
        checkpoint = torch.load(model_path, map_location=self.device)
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.eval()
    
    def classify_flag(self, image: np.ndarray) -> Dict:
        """
        分类单个国旗图像
        
        Args:
            image: 国旗图像（numpy数组）
            
        Returns:
            分类结果字典
        """
        # 转换图像格式
        if len(image.shape) == 3 and image.shape[2] == 3:
            # BGR to RGB
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # 转换为PIL图像
        pil_image = Image.fromarray(image)
        
        # 预处理
        input_tensor = self.transform(pil_image).unsqueeze(0).to(self.device)
        
        # 预测
        with torch.no_grad():
            outputs = self.model(input_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            predicted_class = torch.argmax(probabilities, dim=1).item()
            confidence = probabilities[0][predicted_class].item()
        
        # 获取前5个最可能的预测
        top5_probs, top5_indices = torch.topk(probabilities[0], 5)
        top5_predictions = []
        
        for i in range(5):
            idx = top5_indices[i].item()
            prob = top5_probs[i].item()
            country = self.country_names.get(idx, "未知国家")
            top5_predictions.append({
                'country': country,
                'confidence': prob,
                'class_id': idx
            })
        
        return {
            'predicted_country': self.country_names.get(predicted_class, "未知国家"),
            'confidence': confidence,
            'class_id': predicted_class,
            'top5_predictions': top5_predictions
        }
    
    def classify_flags_from_detections(self, image_path: str, detections: List[Dict]) -> List[Dict]:
        """
        对检测到的国旗区域进行分类
        
        Args:
            image_path: 原始图片路径
            detections: 检测结果列表
            
        Returns:
            包含分类结果的检测列表
        """
        # 读取原始图片
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"无法读取图片: {image_path}")
        
        classified_detections = []
        
        for detection in detections:
            bbox = detection['bbox']
            
            # 提取国旗区域
            x1, y1, x2, y2 = int(bbox['x1']), int(bbox['y1']), int(bbox['x2']), int(bbox['y2'])
            
            # 确保坐标在图像范围内
            x1 = max(0, x1)
            y1 = max(0, y1)
            x2 = min(image.shape[1], x2)
            y2 = min(image.shape[0], y2)
            
            flag_region = image[y1:y2, x1:x2]
            
            if flag_region.size > 0:
                # 分类国旗
                classification_result = self.classify_flag(flag_region)
                
                # 合并检测和分类结果
                enhanced_detection = detection.copy()
                enhanced_detection.update({
                    'classified_country': classification_result['predicted_country'],
                    'classification_confidence': classification_result['confidence'],
                    'top5_predictions': classification_result['top5_predictions']
                })
                
                classified_detections.append(enhanced_detection)
            else:
                # 如果无法提取区域，保留原始检测结果
                classified_detections.append(detection)
        
        return classified_detections
    
    def get_country_info(self, country_name: str) -> Dict:
        """
        获取国家信息
        
        Args:
            country_name: 国家名称
            
        Returns:
            国家信息字典
        """
        # 这里可以集成外部API获取更详细的国家信息
        country_info = {
            'name': country_name,
            'name_en': self._get_english_name(country_name),
            'continent': self._get_continent(country_name),
            'capital': self._get_capital(country_name),
            'population': self._get_population(country_name),
            'area': self._get_area(country_name)
        }
        return country_info
    
    def _get_english_name(self, chinese_name: str) -> str:
        """获取英文国家名称"""
        name_mapping = {
            "中国": "China",
            "美国": "United States",
            "英国": "United Kingdom",
            "法国": "France",
            "德国": "Germany",
            "日本": "Japan",
            "韩国": "South Korea",
            "俄罗斯": "Russia",
            "加拿大": "Canada",
            "澳大利亚": "Australia",
            "巴西": "Brazil",
            "印度": "India",
            "意大利": "Italy",
            "西班牙": "Spain",
            "荷兰": "Netherlands",
            "瑞士": "Switzerland",
            "瑞典": "Sweden",
            "挪威": "Norway",
            "丹麦": "Denmark",
            "芬兰": "Finland",
            "波兰": "Poland",
            "捷克": "Czech Republic",
            "匈牙利": "Hungary",
            "奥地利": "Austria",
            "比利时": "Belgium",
            "葡萄牙": "Portugal",
            "希腊": "Greece",
            "土耳其": "Turkey",
            "以色列": "Israel",
            "沙特阿拉伯": "Saudi Arabia",
            "埃及": "Egypt",
            "南非": "South Africa",
            "墨西哥": "Mexico",
            "阿根廷": "Argentina",
            "智利": "Chile",
            "新西兰": "New Zealand",
            "泰国": "Thailand",
            "越南": "Vietnam",
            "菲律宾": "Philippines",
            "印度尼西亚": "Indonesia",
            "马来西亚": "Malaysia",
            "新加坡": "Singapore"
        }
        return name_mapping.get(chinese_name, chinese_name)
    
    def _get_continent(self, country_name: str) -> str:
        """获取国家所在大洲"""
        continent_mapping = {
            "中国": "亚洲", "日本": "亚洲", "韩国": "亚洲", "印度": "亚洲",
            "泰国": "亚洲", "越南": "亚洲", "菲律宾": "亚洲", "印度尼西亚": "亚洲",
            "马来西亚": "亚洲", "新加坡": "亚洲", "以色列": "亚洲", "沙特阿拉伯": "亚洲",
            "土耳其": "亚洲",
            "美国": "北美洲", "加拿大": "北美洲", "墨西哥": "北美洲",
            "英国": "欧洲", "法国": "欧洲", "德国": "欧洲", "意大利": "欧洲",
            "西班牙": "欧洲", "荷兰": "欧洲", "瑞士": "欧洲", "瑞典": "欧洲",
            "挪威": "欧洲", "丹麦": "欧洲", "芬兰": "欧洲", "波兰": "欧洲",
            "捷克": "欧洲", "匈牙利": "欧洲", "奥地利": "欧洲", "比利时": "欧洲",
            "葡萄牙": "欧洲", "希腊": "欧洲", "俄罗斯": "欧洲",
            "澳大利亚": "大洋洲", "新西兰": "大洋洲",
            "巴西": "南美洲", "阿根廷": "南美洲", "智利": "南美洲",
            "埃及": "非洲", "南非": "非洲"
        }
        return continent_mapping.get(country_name, "未知")
    
    def _get_capital(self, country_name: str) -> str:
        """获取国家首都"""
        capital_mapping = {
            "中国": "北京", "美国": "华盛顿", "英国": "伦敦", "法国": "巴黎",
            "德国": "柏林", "日本": "东京", "韩国": "首尔", "俄罗斯": "莫斯科",
            "加拿大": "渥太华", "澳大利亚": "堪培拉", "巴西": "巴西利亚",
            "印度": "新德里", "意大利": "罗马", "西班牙": "马德里",
            "荷兰": "阿姆斯特丹", "瑞士": "伯尔尼", "瑞典": "斯德哥尔摩",
            "挪威": "奥斯陆", "丹麦": "哥本哈根", "芬兰": "赫尔辛基",
            "波兰": "华沙", "捷克": "布拉格", "匈牙利": "布达佩斯",
            "奥地利": "维也纳", "比利时": "布鲁塞尔", "葡萄牙": "里斯本",
            "希腊": "雅典", "土耳其": "安卡拉", "以色列": "耶路撒冷",
            "沙特阿拉伯": "利雅得", "埃及": "开罗", "南非": "开普敦",
            "墨西哥": "墨西哥城", "阿根廷": "布宜诺斯艾利斯", "智利": "圣地亚哥",
            "新西兰": "惠灵顿", "泰国": "曼谷", "越南": "河内",
            "菲律宾": "马尼拉", "印度尼西亚": "雅加达", "马来西亚": "吉隆坡",
            "新加坡": "新加坡"
        }
        return capital_mapping.get(country_name, "未知")
    
    def _get_population(self, country_name: str) -> str:
        """获取国家人口（简化版本）"""
        population_mapping = {
            "中国": "14.1亿", "美国": "3.3亿", "英国": "6700万", "法国": "6700万",
            "德国": "8300万", "日本": "1.25亿", "韩国": "5200万", "俄罗斯": "1.44亿",
            "加拿大": "3800万", "澳大利亚": "2600万", "巴西": "2.15亿",
            "印度": "13.8亿", "意大利": "6000万", "西班牙": "4700万",
            "荷兰": "1700万", "瑞士": "870万", "瑞典": "1000万",
            "挪威": "540万", "丹麦": "580万", "芬兰": "550万",
            "波兰": "3800万", "捷克": "1070万", "匈牙利": "970万",
            "奥地利": "890万", "比利时": "1150万", "葡萄牙": "1030万",
            "希腊": "1070万", "土耳其": "8400万", "以色列": "930万",
            "沙特阿拉伯": "3500万", "埃及": "1.02亿", "南非": "6000万",
            "墨西哥": "1.29亿", "阿根廷": "4500万", "智利": "1900万",
            "新西兰": "500万", "泰国": "7000万", "越南": "9700万",
            "菲律宾": "1.1亿", "印度尼西亚": "2.7亿", "马来西亚": "3200万",
            "新加坡": "590万"
        }
        return population_mapping.get(country_name, "未知")
    
    def _get_area(self, country_name: str) -> str:
        """获取国家面积（简化版本）"""
        area_mapping = {
            "中国": "960万平方公里", "美国": "937万平方公里", "英国": "24.4万平方公里",
            "法国": "55.2万平方公里", "德国": "35.7万平方公里", "日本": "37.8万平方公里",
            "韩国": "10万平方公里", "俄罗斯": "1709万平方公里", "加拿大": "998万平方公里",
            "澳大利亚": "769万平方公里", "巴西": "851万平方公里", "印度": "328万平方公里",
            "意大利": "30.1万平方公里", "西班牙": "50.6万平方公里", "荷兰": "4.1万平方公里",
            "瑞士": "4.1万平方公里", "瑞典": "45万平方公里", "挪威": "38.5万平方公里",
            "丹麦": "4.3万平方公里", "芬兰": "33.8万平方公里", "波兰": "31.3万平方公里",
            "捷克": "7.9万平方公里", "匈牙利": "9.3万平方公里", "奥地利": "8.4万平方公里",
            "比利时": "3.1万平方公里", "葡萄牙": "9.2万平方公里", "希腊": "13.2万平方公里",
            "土耳其": "78.4万平方公里", "以色列": "2.2万平方公里", "沙特阿拉伯": "215万平方公里",
            "埃及": "100万平方公里", "南非": "122万平方公里", "墨西哥": "196万平方公里",
            "阿根廷": "278万平方公里", "智利": "75.6万平方公里", "新西兰": "26.8万平方公里",
            "泰国": "51.3万平方公里", "越南": "33.1万平方公里", "菲律宾": "30万平方公里",
            "印度尼西亚": "190万平方公里", "马来西亚": "33万平方公里", "新加坡": "719平方公里"
        }
        return area_mapping.get(country_name, "未知")

def main():
    """主函数，用于测试国旗分类功能"""
    classifier = FlagClassifier()
    
    # 测试图片路径
    test_image = "test_flag.jpg"
    
    if os.path.exists(test_image):
        try:
            # 读取测试图片
            image = cv2.imread(test_image)
            
            # 分类国旗
            result = classifier.classify_flag(image)
            
            print("分类结果:")
            print(f"预测国家: {result['predicted_country']}")
            print(f"置信度: {result['confidence']:.2f}")
            print("\n前5个预测:")
            for i, pred in enumerate(result['top5_predictions']):
                print(f"{i+1}. {pred['country']}: {pred['confidence']:.2f}")
            
            # 获取国家信息
            country_info = classifier.get_country_info(result['predicted_country'])
            print(f"\n国家信息:")
            print(f"中文名: {country_info['name']}")
            print(f"英文名: {country_info['name_en']}")
            print(f"大洲: {country_info['continent']}")
            print(f"首都: {country_info['capital']}")
            print(f"人口: {country_info['population']}")
            print(f"面积: {country_info['area']}")
            
        except Exception as e:
            print(f"分类过程中出现错误: {e}")
    else:
        print(f"测试图片 {test_image} 不存在，请提供一张包含国旗的图片进行测试")

if __name__ == "__main__":
    main()

