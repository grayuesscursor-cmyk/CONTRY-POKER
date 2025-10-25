#!/usr/bin/env python3
"""
国旗识别系统 - 兼容性图形界面
解决macOS PyQt6兼容性问题
"""

import sys
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageTk
import json
from datetime import datetime
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import glob

# 读取程序规则配置
def load_program_rules():
    """加载程序规则配置"""
    rules = {
        'exit_on_esc': os.environ.get('FLAG_RECOGNITION_EXIT_ON_ESC', '0') == '1',
        'font_family': os.environ.get('FLAG_RECOGNITION_FONT_FAMILY', '黑体'),
        'font_size': int(os.environ.get('FLAG_RECOGNITION_FONT_SIZE', '22'))
    }
    print(f"📋 程序规则已加载: {rules}")
    return rules

# 加载规则
PROGRAM_RULES = load_program_rules()

class FlagDetectionWorker:
    """国旗检测工作线程"""
    
    def __init__(self, image_path, confidence_threshold, callback):
        self.image_path = image_path
        self.confidence_threshold = confidence_threshold
        self.callback = callback
        self.thread = None
    
    def start(self):
        """启动检测线程"""
        self.thread = threading.Thread(target=self._detect_flags)
        self.thread.daemon = True
        self.thread.start()
    
    def _detect_flags(self):
        """检测国旗"""
        try:
            # 读取图片
            image = cv2.imread(self.image_path)
            if image is None:
                self.callback("error", f"无法读取图片: {self.image_path}")
                return
            
            # 简化的检测逻辑
            detections = self._simple_detection(image)
            
            if detections:
                self.callback("success", detections)
            else:
                self.callback("no_flags", [])
                
        except Exception as e:
            self.callback("error", f"检测过程中出现错误: {e}")
    
    def _simple_detection(self, image):
        """简化的国旗检测"""
        height, width = image.shape[:2]
        detections = []
        
        # 转换为HSV颜色空间
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # 定义一些常见国旗颜色的HSV范围
        color_ranges = [
            # 红色
            {'name': '红色', 'lower': np.array([0, 50, 50]), 'upper': np.array([10, 255, 255])},
            {'name': '红色2', 'lower': np.array([170, 50, 50]), 'upper': np.array([180, 255, 255])},
            # 蓝色
            {'name': '蓝色', 'lower': np.array([100, 50, 50]), 'upper': np.array([130, 255, 255])},
            # 绿色
            {'name': '绿色', 'lower': np.array([40, 50, 50]), 'upper': np.array([80, 255, 255])},
            # 黄色
            {'name': '黄色', 'lower': np.array([20, 50, 50]), 'upper': np.array([30, 255, 255])},
        ]
        
        flag_candidates = []
        
        for color_range in color_ranges:
            # 创建颜色掩码
            mask = cv2.inRange(hsv, color_range['lower'], color_range['upper'])
            
            # 查找轮廓
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                # 计算轮廓面积
                area = cv2.contourArea(contour)
                if area < 1000:  # 过滤太小的区域
                    continue
                
                # 获取边界框
                x, y, w, h = cv2.boundingRect(contour)
                
                # 检查长宽比（国旗通常是矩形的）
                aspect_ratio = w / h
                if 0.5 < aspect_ratio < 2.0:  # 合理的国旗长宽比
                    flag_candidates.append({
                        'bbox': (x, y, x + w, y + h),
                        'area': area,
                        'color': color_range['name'],
                        'aspect_ratio': aspect_ratio
                    })
        
        # 根据颜色和位置推测国旗
        for i, candidate in enumerate(flag_candidates[:5]):  # 最多5个候选
            x1, y1, x2, y2 = candidate['bbox']
            
            # 简化的国旗识别逻辑
            country = self._guess_country_by_color_and_position(candidate, image)
            confidence = min(0.9, 0.5 + candidate['area'] / 10000)  # 基于面积的置信度
            
            detection = {
                'bbox': {
                    'x1': float(x1),
                    'y1': float(y1),
                    'x2': float(x2),
                    'y2': float(y2),
                    'width': float(x2 - x1),
                    'height': float(y2 - y1),
                    'center_x': float((x1 + x2) / 2),
                    'center_y': float((y1 + y2) / 2)
                },
                'confidence': confidence,
                'country': country,
                'classified_country': country,
                'classification_confidence': confidence - 0.1,
                'top5_predictions': [
                    {'country': country, 'confidence': confidence},
                    {'country': '其他', 'confidence': 0.2},
                    {'country': '未知', 'confidence': 0.1}
                ]
            }
            detections.append(detection)
        
        return detections
    
    def _guess_country_by_color_and_position(self, candidate, image):
        """根据颜色和位置推测国旗"""
        color = candidate['color']
        x1, y1, x2, y2 = candidate['bbox']
        
        # 提取区域颜色
        roi = image[y1:y2, x1:x2]
        if roi.size == 0:
            return "未知"
        
        # 计算主要颜色
        mean_color = np.mean(roi, axis=(0, 1))
        
        # 简化的颜色匹配
        if color == '红色':
            if mean_color[2] > mean_color[1] and mean_color[2] > mean_color[0]:  # 红色为主
                return "中国"
            else:
                return "美国"
        elif color == '蓝色':
            if mean_color[0] > mean_color[1] and mean_color[0] > mean_color[2]:  # 蓝色为主
                return "美国"
            else:
                return "英国"
        elif color == '绿色':
            return "意大利"
        elif color == '黄色':
            return "德国"
        else:
            return "其他"

class FlagRecognitionGUI:
    """国旗识别系统兼容性图形界面"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.current_image_path = None
        self.detections = []
        self.result_image_path = None
        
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
            "澳大利亚": {"name_en": "Australia", "continent": "大洋洲", "capital": "堪培拉", "population": "2600万", "area": "769万平方公里"}
        }
        
        self.init_ui()
    
    def init_ui(self):
        """初始化用户界面"""
        self.root.title("🏳️ 国旗识别系统 - 兼容性版本")
        self.root.geometry("1200x800")
        
        # 应用程序规则 - 设置字体
        self.apply_font_rules()
        
        # 应用程序规则 - 设置ESC键退出
        self.setup_esc_key_exit()
        
        # 创建主框架
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建左侧控制面板
        self.create_control_panel(main_frame)
        
        # 创建右侧显示区域
        self.create_display_area(main_frame)
        
        # 创建状态栏
        self.create_status_bar()
    
    def apply_font_rules(self):
        """应用字体规则"""
        if PROGRAM_RULES['font_family'] and PROGRAM_RULES['font_size']:
            print(f"🎨 应用字体规则: {PROGRAM_RULES['font_family']} {PROGRAM_RULES['font_size']}号")
            
            # 设置默认字体
            try:
                font = (PROGRAM_RULES['font_family'], PROGRAM_RULES['font_size'])
                self.root.option_add('*Font', font)
            except:
                # 如果字体不可用，使用系统默认字体
                font = ('Arial', PROGRAM_RULES['font_size'])
                self.root.option_add('*Font', font)
    
    def setup_esc_key_exit(self):
        """设置ESC键退出功能"""
        if PROGRAM_RULES['exit_on_esc']:
            print("⌨️ 启用ESC键退出功能")
            self.root.bind('<Escape>', lambda e: self.close_application())
    
    def close_application(self):
        """关闭应用程序"""
        print("🚪 ESC键触发 - 正在退出程序...")
        self.root.quit()
    
    def create_control_panel(self, parent):
        """创建控制面板"""
        control_frame = ttk.LabelFrame(parent, text="控制面板", padding=10)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        
        # 文件操作组
        file_group = ttk.LabelFrame(control_frame, text="文件操作", padding=5)
        file_group.pack(fill=tk.X, pady=(0, 10))
        
        self.load_button = ttk.Button(file_group, text="📁 选择图片", command=self.load_image)
        self.load_button.pack(fill=tk.X, pady=2)
        
        self.create_test_button = ttk.Button(file_group, text="🎨 创建测试图片", command=self.create_test_image)
        self.create_test_button.pack(fill=tk.X, pady=2)
        
        # 检测设置组
        detect_group = ttk.LabelFrame(control_frame, text="检测设置", padding=5)
        detect_group.pack(fill=tk.X, pady=(0, 10))
        
        # 置信度阈值
        confidence_frame = ttk.Frame(detect_group)
        confidence_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(confidence_frame, text="置信度阈值:").pack(side=tk.LEFT)
        self.confidence_var = tk.DoubleVar(value=0.5)
        self.confidence_scale = ttk.Scale(confidence_frame, from_=0.1, to=1.0, 
                                        variable=self.confidence_var, orient=tk.HORIZONTAL)
        self.confidence_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        self.confidence_label = ttk.Label(confidence_frame, text="0.5")
        self.confidence_label.pack(side=tk.RIGHT)
        
        self.confidence_scale.configure(command=self.update_confidence_label)
        
        # 检测按钮
        self.detect_button = ttk.Button(detect_group, text="🔍 开始检测", command=self.start_detection)
        self.detect_button.pack(fill=tk.X, pady=2)
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(detect_group, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=2)
        self.progress_bar.pack_forget()  # 初始隐藏
        
        # 保存操作组
        save_group = ttk.LabelFrame(control_frame, text="保存操作", padding=5)
        save_group.pack(fill=tk.X, pady=(0, 10))
        
        self.save_results_button = ttk.Button(save_group, text="💾 保存结果", command=self.save_results)
        self.save_results_button.pack(fill=tk.X, pady=2)
        self.save_results_button.configure(state='disabled')
        
        self.save_image_button = ttk.Button(save_group, text="🖼️ 保存图片", command=self.save_image)
        self.save_image_button.pack(fill=tk.X, pady=2)
        self.save_image_button.configure(state='disabled')
        
        # 国家信息组
        country_group = ttk.LabelFrame(control_frame, text="支持的国家", padding=5)
        country_group.pack(fill=tk.X, pady=(0, 10))
        
        self.country_var = tk.StringVar()
        self.country_combo = ttk.Combobox(country_group, textvariable=self.country_var, 
                                        values=list(self.country_info.keys()), state='readonly')
        self.country_combo.pack(fill=tk.X, pady=2)
        self.country_combo.bind('<<ComboboxSelected>>', self.show_country_info)
        
        self.country_info_text = scrolledtext.ScrolledText(country_group, height=6, width=30)
        self.country_info_text.pack(fill=tk.X, pady=2)
    
    def create_display_area(self, parent):
        """创建显示区域"""
        display_frame = ttk.Frame(parent)
        display_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 创建标签页
        self.notebook = ttk.Notebook(display_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # 图片显示标签页
        self.image_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.image_frame, text="🖼️ 图片显示")
        
        # 图片显示区域
        self.image_label = ttk.Label(self.image_frame, text="请选择图片文件", 
                                   font=('Arial', 16), foreground='gray')
        self.image_label.pack(expand=True)
        
        # 检测结果标签页
        self.results_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.results_frame, text="📊 检测结果")
        
        # 结果表格
        columns = ('序号', '国家', '位置', '大小', '置信度')
        self.results_tree = ttk.Treeview(self.results_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.results_tree.heading(col, text=col)
            self.results_tree.column(col, width=120)
        
        # 添加滚动条
        results_scrollbar = ttk.Scrollbar(self.results_frame, orient=tk.VERTICAL, command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=results_scrollbar.set)
        
        self.results_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        results_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 统计信息标签页
        self.stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.stats_frame, text="📈 统计信息")
        
        self.stats_text = scrolledtext.ScrolledText(self.stats_frame, height=20, width=60)
        self.stats_text.pack(fill=tk.BOTH, expand=True)
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = ttk.Label(self.root, text="就绪", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def update_confidence_label(self, value):
        """更新置信度标签"""
        confidence = float(value)
        self.confidence_label.config(text=f"{confidence:.1f}")
    
    def load_image(self):
        """加载图片文件"""
        file_path = filedialog.askopenfilename(
            title="选择图片文件",
            filetypes=[("图片文件", "*.jpg *.jpeg *.png *.bmp *.gif"), ("所有文件", "*.*")]
        )
        
        if file_path:
            self.current_image_path = file_path
            self.display_image(file_path)
            self.status_bar.config(text=f"已加载图片: {os.path.basename(file_path)}")
    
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
            test_path = "test_flags_compatible.jpg"
            image.save(test_path)
            
            self.current_image_path = test_path
            self.display_image(test_path)
            self.status_bar.config(text="已创建测试图片")
            
        except Exception as e:
            messagebox.showerror("错误", f"创建测试图片失败: {e}")
    
    def display_image(self, image_path):
        """显示图片"""
        try:
            # 打开图片
            image = Image.open(image_path)
            
            # 缩放图片以适应显示区域
            display_size = (600, 400)
            image.thumbnail(display_size, Image.Resampling.LANCZOS)
            
            # 转换为Tkinter格式
            photo = ImageTk.PhotoImage(image)
            
            # 更新显示
            self.image_label.config(image=photo, text="")
            self.image_label.image = photo  # 保持引用
            
        except Exception as e:
            messagebox.showerror("错误", f"显示图片失败: {e}")
    
    def start_detection(self):
        """开始检测"""
        if not self.current_image_path:
            messagebox.showwarning("警告", "请先选择或创建图片")
            return
        
        # 禁用检测按钮
        self.detect_button.configure(state='disabled')
        self.progress_bar.pack(fill=tk.X, pady=2)  # 显示进度条
        self.progress_var.set(0)
        
        # 获取置信度阈值
        confidence_threshold = self.confidence_var.get()
        
        # 创建检测线程
        self.detection_worker = FlagDetectionWorker(
            self.current_image_path, 
            confidence_threshold, 
            self.on_detection_callback
        )
        
        # 启动检测
        self.detection_worker.start()
        self.status_bar.config(text="正在检测...")
    
    def on_detection_callback(self, status, data):
        """检测回调函数"""
        if status == "success":
            self.detections = data
            
            # 恢复UI状态
            self.detect_button.configure(state='normal')
            self.progress_bar.pack_forget()  # 隐藏进度条
            self.save_results_button.configure(state='normal')
            self.save_image_button.configure(state='normal')
            
            # 更新结果显示
            self.update_results_display(data)
            self.update_stats_display(data)
            
            # 切换到结果标签页
            self.notebook.select(1)
            
            self.status_bar.config(text=f"检测完成 - 发现 {len(data)} 个国旗")
            messagebox.showinfo("检测完成", f"检测完成！发现 {len(data)} 个国旗")
            
        elif status == "no_flags":
            # 恢复UI状态
            self.detect_button.configure(state='normal')
            self.progress_bar.pack_forget()
            
            self.status_bar.config(text="未检测到国旗")
            messagebox.showinfo("检测结果", "未检测到任何国旗")
            
        elif status == "error":
            # 恢复UI状态
            self.detect_button.configure(state='normal')
            self.progress_bar.pack_forget()
            
            self.status_bar.config(text="检测失败")
            messagebox.showerror("检测错误", data)
    
    def update_results_display(self, detections):
        """更新结果显示"""
        # 清空现有结果
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        
        # 添加新结果
        for i, detection in enumerate(detections):
            bbox = detection['bbox']
            country = detection['classified_country']
            confidence = detection['confidence']
            
            self.results_tree.insert('', 'end', values=(
                i + 1,
                country,
                f"({bbox['x1']:.0f}, {bbox['y1']:.0f}) - ({bbox['x2']:.0f}, {bbox['y2']:.0f})",
                f"{bbox['width']:.0f} × {bbox['height']:.0f}",
                f"{confidence:.2f}"
            ))
    
    def update_stats_display(self, detections):
        """更新统计信息显示"""
        if not detections:
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(tk.END, "无检测结果")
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
        
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, stats_text)
    
    def show_country_info(self, event):
        """显示国家信息"""
        country = self.country_var.get()
        if country in self.country_info:
            info = self.country_info[country]
            info_text = f"""国家: {country}
英文名: {info['name_en']}
大洲: {info['continent']}
首都: {info['capital']}
人口: {info['population']}
面积: {info['area']}
"""
            self.country_info_text.delete(1.0, tk.END)
            self.country_info_text.insert(tk.END, info_text)
    
    def save_results(self):
        """保存检测结果"""
        if not self.detections:
            messagebox.showwarning("警告", "没有检测结果可保存")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="保存检测结果",
            defaultextension=".json",
            filetypes=[("JSON文件", "*.json"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                confidence_threshold = self.confidence_var.get()
                
                result_data = {
                    'timestamp': datetime.now().isoformat(),
                    'input_image': self.current_image_path,
                    'confidence_threshold': confidence_threshold,
                    'detections': self.detections,
                    'summary': {
                        'total_flags': len(self.detections),
                        'countries': list(set([det['country'] for det in self.detections])),
                        'average_confidence': sum([det['confidence'] for det in self.detections]) / len(self.detections)
                    }
                }
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(result_data, f, ensure_ascii=False, indent=2)
                
                messagebox.showinfo("成功", f"结果已保存到: {file_path}")
                
            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {e}")
    
    def save_image(self):
        """保存结果图片"""
        if not self.current_image_path:
            messagebox.showwarning("警告", "没有图片可保存")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="保存图片",
            defaultextension=".jpg",
            filetypes=[("JPEG文件", "*.jpg"), ("PNG文件", "*.png"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                import shutil
                shutil.copy2(self.current_image_path, file_path)
                messagebox.showinfo("成功", f"图片已保存到: {file_path}")
                
            except Exception as e:
                messagebox.showerror("错误", f"保存失败: {e}")
    
    def run(self):
        """运行应用程序"""
        print("🏳️ 国旗识别系统 - 兼容性版本启动")
        self.root.mainloop()

def main():
    """主函数"""
    try:
        app = FlagRecognitionGUI()
        app.run()
    except Exception as e:
        print(f"❌ 程序启动失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
