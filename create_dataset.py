#!/usr/bin/env python3
"""
国旗数据集生成器
创建真实的国旗图片数据集用于训练和测试
"""

import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import json
import time

class FlagDatasetGenerator:
    """国旗数据集生成器"""
    
    def __init__(self):
        """初始化数据集生成器"""
        self.dataset_dir = "flag_dataset"
        self.samples_dir = os.path.join(self.dataset_dir, "samples")
        self.annotations_dir = os.path.join(self.dataset_dir, "annotations")
        
        # 创建目录
        os.makedirs(self.dataset_dir, exist_ok=True)
        os.makedirs(self.samples_dir, exist_ok=True)
        os.makedirs(self.annotations_dir, exist_ok=True)
        
        # 国旗颜色和图案定义
        self.flag_patterns = {
            "中国": {
                "colors": ["#FF0000", "#FFFF00"],
                "pattern": "stars_on_red",
                "symbol": "★",
                "description": "红色背景，左上角黄色五角星"
            },
            "美国": {
                "colors": ["#B22234", "#FFFFFF", "#3C3B6E"],
                "pattern": "stars_and_stripes",
                "symbol": "★",
                "description": "红白条纹，左上角蓝色区域配白色星星"
            },
            "英国": {
                "colors": ["#012169", "#FFFFFF", "#C8102E"],
                "pattern": "union_jack",
                "symbol": "✚",
                "description": "蓝色背景，白色和红色十字"
            },
            "法国": {
                "colors": ["#002395", "#FFFFFF", "#ED2939"],
                "pattern": "vertical_stripes",
                "symbol": "⚜",
                "description": "蓝白红垂直条纹"
            },
            "德国": {
                "colors": ["#000000", "#DD0000", "#FFCE00"],
                "pattern": "horizontal_stripes",
                "symbol": "🦅",
                "description": "黑红黄水平条纹"
            },
            "日本": {
                "colors": ["#FFFFFF", "#BC002D"],
                "pattern": "circle",
                "symbol": "●",
                "description": "白色背景，中央红色圆圈"
            },
            "韩国": {
                "colors": ["#FFFFFF", "#CD2E3A", "#003478"],
                "pattern": "taegukgi",
                "symbol": "☯",
                "description": "白色背景，中央太极图案"
            },
            "俄罗斯": {
                "colors": ["#FFFFFF", "#0039A6", "#D52B1E"],
                "pattern": "horizontal_stripes",
                "symbol": "🦅",
                "description": "白蓝红水平条纹"
            },
            "加拿大": {
                "colors": ["#FF0000", "#FFFFFF"],
                "pattern": "maple_leaf",
                "symbol": "🍁",
                "description": "红色背景，中央白色枫叶"
            },
            "澳大利亚": {
                "colors": ["#00008B", "#FFFFFF", "#FF0000"],
                "pattern": "union_jack_stars",
                "symbol": "★",
                "description": "蓝色背景，左上角英国国旗，右侧白色星星"
            },
            "巴西": {
                "colors": ["#009739", "#FEDD00", "#012169"],
                "pattern": "diamond_circle",
                "symbol": "🌍",
                "description": "绿色背景，黄色菱形，蓝色圆圈"
            },
            "印度": {
                "colors": ["#FF9933", "#FFFFFF", "#138808"],
                "pattern": "horizontal_stripes_wheel",
                "symbol": "☸",
                "description": "橙白绿水平条纹，中央蓝色轮子"
            },
            "意大利": {
                "colors": ["#009246", "#FFFFFF", "#CE2B37"],
                "pattern": "vertical_stripes",
                "symbol": "⚜",
                "description": "绿白红垂直条纹"
            },
            "西班牙": {
                "colors": ["#C60B1E", "#FFC400", "#FFC400"],
                "pattern": "horizontal_stripes_coat",
                "symbol": "🦁",
                "description": "红黄红水平条纹，左侧黄色区域有徽章"
            },
            "荷兰": {
                "colors": ["#AE1C28", "#FFFFFF", "#21468B"],
                "pattern": "horizontal_stripes",
                "symbol": "🦁",
                "description": "红白蓝水平条纹"
            },
            "瑞士": {
                "colors": ["#FF0000", "#FFFFFF"],
                "pattern": "cross",
                "symbol": "✚",
                "description": "红色背景，白色十字"
            },
            "瑞典": {
                "colors": ["#006AA7", "#FECC00"],
                "pattern": "cross",
                "symbol": "✚",
                "description": "蓝色背景，黄色十字"
            },
            "挪威": {
                "colors": ["#EF2B2D", "#FFFFFF", "#002868"],
                "pattern": "cross",
                "symbol": "✚",
                "description": "红色背景，白色和蓝色十字"
            },
            "丹麦": {
                "colors": ["#C60C30", "#FFFFFF"],
                "pattern": "cross",
                "symbol": "✚",
                "description": "红色背景，白色十字"
            },
            "芬兰": {
                "colors": ["#FFFFFF", "#003580"],
                "pattern": "cross",
                "symbol": "✚",
                "description": "白色背景，蓝色十字"
            }
        }
    
    def create_flag_image(self, country, width=200, height=120):
        """创建国旗图片"""
        if country not in self.flag_patterns:
            return None
        
        pattern = self.flag_patterns[country]
        colors = pattern["colors"]
        
        # 创建图片
        image = Image.new('RGB', (width, height), colors[0])
        draw = ImageDraw.Draw(image)
        
        # 根据图案类型绘制
        if pattern["pattern"] == "horizontal_stripes":
            stripe_height = height // len(colors)
            for i, color in enumerate(colors):
                y1 = i * stripe_height
                y2 = (i + 1) * stripe_height
                draw.rectangle([0, y1, width, y2], fill=color)
        
        elif pattern["pattern"] == "vertical_stripes":
            stripe_width = width // len(colors)
            for i, color in enumerate(colors):
                x1 = i * stripe_width
                x2 = (i + 1) * stripe_width
                draw.rectangle([x1, 0, x2, height], fill=color)
        
        elif pattern["pattern"] == "circle":
            # 日本国旗样式
            center_x, center_y = width // 2, height // 2
            radius = min(width, height) // 3
            draw.ellipse([center_x - radius, center_y - radius, 
                         center_x + radius, center_y + radius], fill=colors[1])
        
        elif pattern["pattern"] == "cross":
            # 北欧十字
            cross_width = width // 5
            cross_height = height // 5
            
            # 水平十字
            draw.rectangle([0, height//2 - cross_height//2, 
                           width, height//2 + cross_height//2], fill=colors[1])
            # 垂直十字
            draw.rectangle([width//2 - cross_width//2, 0, 
                           width//2 + cross_width//2, height], fill=colors[1])
        
        elif pattern["pattern"] == "stars_on_red":
            # 中国国旗：红色背景配黄色五角星
            # 红色背景
            draw.rectangle([0, 0, width, height], fill=colors[0])
            
            # 大五角星（左上角）
            big_star_x = width // 4
            big_star_y = height // 4
            big_star_size = min(width, height) // 8
            self.draw_star(draw, big_star_x, big_star_y, big_star_size, colors[1])
            
            # 四个小五角星（围绕大五角星）
            small_star_size = big_star_size // 3
            small_stars = [
                (big_star_x + big_star_size * 2, big_star_y - big_star_size),
                (big_star_x + big_star_size * 2.5, big_star_y + big_star_size * 0.5),
                (big_star_x + big_star_size * 2, big_star_y + big_star_size * 1.5),
                (big_star_x + big_star_size * 1.2, big_star_y + big_star_size * 0.8)
            ]
            
            for star_x, star_y in small_stars:
                self.draw_star(draw, star_x, star_y, small_star_size, colors[1])
        
        elif pattern["pattern"] == "stars_and_stripes":
            # 美国国旗简化版
            # 条纹
            stripe_height = height // 13
            for i in range(13):
                color = colors[0] if i % 2 == 0 else colors[1]
                y1 = i * stripe_height
                y2 = (i + 1) * stripe_height
                draw.rectangle([0, y1, width, y2], fill=color)
            
            # 蓝色区域
            blue_width = width // 2.5
            draw.rectangle([0, 0, blue_width, stripe_height * 7], fill=colors[2])
            
            # 星星（简化）
            star_size = 8
            for row in range(5):
                for col in range(6):
                    x = 20 + col * 25
                    y = 15 + row * 15
                    self.draw_star(draw, x, y, star_size, colors[1])
        
        elif pattern["pattern"] == "union_jack":
            # 英国国旗简化版
            # 蓝色背景
            draw.rectangle([0, 0, width, height], fill=colors[0])
            
            # 白色十字
            cross_width = width // 8
            cross_height = height // 8
            
            # 水平十字
            draw.rectangle([0, height//2 - cross_height//2, 
                           width, height//2 + cross_height//2], fill=colors[1])
            # 垂直十字
            draw.rectangle([width//2 - cross_width//2, 0, 
                           width//2 + cross_width//2, height], fill=colors[1])
            
            # 红色斜十字（简化）
            self.draw_diagonal_cross(draw, width, height, colors[2])
        
        # 添加符号（如果有）
        if "symbol" in pattern and pattern["symbol"]:
            try:
                # 尝试使用系统字体
                font_size = min(width, height) // 8
                font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", font_size)
                
                # 计算符号位置
                bbox = draw.textbbox((0, 0), pattern["symbol"], font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                x = (width - text_width) // 2
                y = (height - text_height) // 2
                
                draw.text((x, y), pattern["symbol"], fill=colors[0] if len(colors) > 1 else "#000000", font=font)
            except:
                # 如果字体加载失败，跳过符号
                pass
        
        return image
    
    def draw_star(self, draw, x, y, size, color):
        """绘制五角星"""
        points = []
        for i in range(10):
            angle = i * 36 * np.pi / 180
            if i % 2 == 0:
                radius = size
            else:
                radius = size // 2
            px = x + radius * np.cos(angle)
            py = y + radius * np.sin(angle)
            points.append((px, py))
        
        if len(points) >= 3:
            draw.polygon(points, fill=color)
    
    def draw_diagonal_cross(self, draw, width, height, color):
        """绘制斜十字"""
        # 简化的斜十字
        line_width = min(width, height) // 15
        
        # 从左上到右下
        for i in range(int(line_width)):
            for j in range(min(width, height)):
                x = j + i
                y = j + i
                if x < width and y < height:
                    draw.point((x, y), fill=color)
        
        # 从右上到左下
        for i in range(int(line_width)):
            for j in range(min(width, height)):
                x = width - j - i
                y = j + i
                if x >= 0 and y < height:
                    draw.point((x, y), fill=color)
    
    def generate_dataset(self, samples_per_country=10):
        """生成完整数据集"""
        print("🏳️ 开始生成国旗数据集...")
        print(f"📁 数据集目录: {self.dataset_dir}")
        
        dataset_info = {
            "name": "国旗识别数据集",
            "version": "1.0",
            "description": "包含20个国家国旗的合成数据集",
            "total_samples": 0,
            "countries": [],
            "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        total_samples = 0
        
        for country, pattern in self.flag_patterns.items():
            print(f"🎨 生成 {country} 国旗样本...")
            
            country_samples = []
            
            # 生成不同尺寸的样本
            sizes = [
                (200, 120),   # 标准尺寸
                (300, 180),   # 大尺寸
                (150, 90),    # 小尺寸
                (400, 240),   # 超大尺寸
                (100, 60),    # 超小尺寸
            ]
            
            for i, (width, height) in enumerate(sizes):
                for j in range(samples_per_country // len(sizes)):
                    # 创建国旗图片
                    flag_image = self.create_flag_image(country, width, height)
                    
                    if flag_image:
                        # 添加一些变化
                        if j % 3 == 1:
                            # 添加轻微旋转
                            flag_image = flag_image.rotate(np.random.uniform(-5, 5), expand=True)
                        elif j % 3 == 2:
                            # 添加轻微缩放
                            scale = np.random.uniform(0.9, 1.1)
                            new_size = (int(width * scale), int(height * scale))
                            flag_image = flag_image.resize(new_size, Image.Resampling.LANCZOS)
                        
                        # 保存图片
                        filename = f"{country}_{i}_{j}.jpg"
                        filepath = os.path.join(self.samples_dir, filename)
                        flag_image.save(filepath, "JPEG", quality=95)
                        
                        # 创建标注信息
                        annotation = {
                            "filename": filename,
                            "country": country,
                            "width": width,
                            "height": height,
                            "bbox": [0, 0, width, height],  # 整个图片都是国旗
                            "pattern": pattern["pattern"],
                            "colors": pattern["colors"],
                            "description": pattern["description"]
                        }
                        
                        country_samples.append(annotation)
                        total_samples += 1
            
            # 保存国家标注
            country_file = os.path.join(self.annotations_dir, f"{country}.json")
            with open(country_file, 'w', encoding='utf-8') as f:
                json.dump(country_samples, f, ensure_ascii=False, indent=2)
            
            dataset_info["countries"].append({
                "name": country,
                "samples": len(country_samples),
                "pattern": pattern["pattern"],
                "colors": pattern["colors"]
            })
            
            print(f"✅ {country}: {len(country_samples)} 个样本")
        
        # 保存数据集信息
        dataset_info["total_samples"] = total_samples
        info_file = os.path.join(self.dataset_dir, "dataset_info.json")
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump(dataset_info, f, ensure_ascii=False, indent=2)
        
        print(f"\n🎉 数据集生成完成！")
        print(f"📊 总样本数: {total_samples}")
        print(f"🌍 国家数量: {len(self.flag_patterns)}")
        print(f"📁 样本目录: {self.samples_dir}")
        print(f"📋 标注目录: {self.annotations_dir}")
        
        return dataset_info
    
    def create_test_samples(self):
        """创建测试样本"""
        print("🧪 创建测试样本...")
        
        test_dir = os.path.join(self.dataset_dir, "test_samples")
        os.makedirs(test_dir, exist_ok=True)
        
        # 创建一些混合样本用于测试
        test_countries = ["中国", "美国", "英国", "法国", "德国"]
        
        for i, country in enumerate(test_countries):
            # 创建单个国旗
            flag_image = self.create_flag_image(country, 300, 180)
            if flag_image:
                filename = f"test_{country}.jpg"
                filepath = os.path.join(test_dir, filename)
                flag_image.save(filepath, "JPEG", quality=95)
            
            # 创建多国旗混合样本
            if i < len(test_countries) - 1:
                mixed_image = Image.new('RGB', (600, 400), '#FFFFFF')
                draw = ImageDraw.Draw(mixed_image)
                
                # 添加多个国旗
                for j, test_country in enumerate(test_countries[:3]):
                    flag_img = self.create_flag_image(test_country, 150, 90)
                    if flag_img:
                        x = j * 200
                        y = 100
                        mixed_image.paste(flag_img, (x, y))
                
                filename = f"test_mixed_{i}.jpg"
                filepath = os.path.join(test_dir, filename)
                mixed_image.save(filepath, "JPEG", quality=95)
        
        print(f"✅ 测试样本已保存到: {test_dir}")

def main():
    """主函数"""
    print("🏳️ 国旗数据集生成器")
    print("="*50)
    
    generator = FlagDatasetGenerator()
    
    # 生成完整数据集
    dataset_info = generator.generate_dataset(samples_per_country=5)
    
    # 创建测试样本
    generator.create_test_samples()
    
    print("\n📋 数据集统计:")
    print(f"总样本数: {dataset_info['total_samples']}")
    print(f"国家数量: {len(dataset_info['countries'])}")
    
    print("\n💡 使用方法:")
    print("1. 查看样本: ls flag_dataset/samples/")
    print("2. 查看标注: ls flag_dataset/annotations/")
    print("3. 查看测试: ls flag_dataset/test_samples/")
    print("4. 数据集信息: cat flag_dataset/dataset_info.json")

if __name__ == "__main__":
    main()
