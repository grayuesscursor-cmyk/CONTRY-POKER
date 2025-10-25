#!/usr/bin/env python3
"""
国旗识别系统测试脚本
用于测试系统的各个功能模块
"""

import os
import sys
import numpy as np
import cv2
from PIL import Image, ImageDraw
import tempfile
from flag_detector import FlagDetector
from flag_classifier import FlagClassifier

def create_test_image():
    """创建一个包含模拟国旗的测试图片"""
    # 创建一个白色背景的图片
    width, height = 800, 600
    image = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(image)
    
    # 绘制一些模拟的国旗（简单的矩形和颜色）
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
        
        # 添加国旗名称
        draw.text((x, y - 20), flag['name'], fill='black')
    
    return image

def test_flag_detector():
    """测试国旗检测器"""
    print("🧪 测试国旗检测器...")
    
    try:
        detector = FlagDetector()
        print("✅ 检测器初始化成功")
        
        # 创建测试图片
        test_image = create_test_image()
        
        # 保存测试图片
        test_image_path = "test_flags.jpg"
        test_image.save(test_image_path)
        print(f"✅ 测试图片已创建: {test_image_path}")
        
        # 测试检测功能
        detections = detector.detect_flags(test_image_path, confidence_threshold=0.3)
        print(f"✅ 检测完成，发现 {len(detections)} 个目标")
        
        # 测试可视化功能
        if detections:
            output_path = "test_detection_result.jpg"
            detector.visualize_detections(test_image_path, detections, output_path)
            print(f"✅ 可视化结果已保存: {output_path}")
        
        # 测试摘要功能
        summary = detector.get_detection_summary(detections)
        print(f"✅ 检测摘要生成成功")
        print(f"   - 总目标数: {summary['total_flags']}")
        print(f"   - 平均置信度: {summary['average_confidence']:.2f}")
        
        return True
        
    except Exception as e:
        print(f"❌ 检测器测试失败: {e}")
        return False

def test_flag_classifier():
    """测试国旗分类器"""
    print("\n🧪 测试国旗分类器...")
    
    try:
        classifier = FlagClassifier()
        print("✅ 分类器初始化成功")
        
        # 创建一个测试图像
        test_image = np.random.randint(0, 255, (100, 150, 3), dtype=np.uint8)
        
        # 测试分类功能
        result = classifier.classify_flag(test_image)
        print("✅ 分类功能测试成功")
        print(f"   - 预测国家: {result['predicted_country']}")
        print(f"   - 置信度: {result['confidence']:.2f}")
        
        # 测试国家信息功能
        country_info = classifier.get_country_info("中国")
        print("✅ 国家信息功能测试成功")
        print(f"   - 中文名: {country_info['name']}")
        print(f"   - 英文名: {country_info['name_en']}")
        print(f"   - 大洲: {country_info['continent']}")
        
        return True
        
    except Exception as e:
        print(f"❌ 分类器测试失败: {e}")
        return False

def test_integration():
    """测试集成功能"""
    print("\n🧪 测试集成功能...")
    
    try:
        detector = FlagDetector()
        classifier = FlagClassifier()
        print("✅ 模型初始化成功")
        
        # 创建测试图片
        test_image = create_test_image()
        test_image_path = "integration_test.jpg"
        test_image.save(test_image_path)
        
        # 检测国旗
        detections = detector.detect_flags(test_image_path, confidence_threshold=0.3)
        print(f"✅ 检测到 {len(detections)} 个目标")
        
        if detections:
            # 分类国旗
            classified_detections = classifier.classify_flags_from_detections(test_image_path, detections)
            print(f"✅ 分类完成，处理了 {len(classified_detections)} 个目标")
            
            # 显示结果
            for i, detection in enumerate(classified_detections):
                country = detection.get('classified_country', detection['country'])
                confidence = detection['confidence']
                print(f"   目标 {i+1}: {country} (置信度: {confidence:.2f})")
        
        return True
        
    except Exception as e:
        print(f"❌ 集成测试失败: {e}")
        return False

def cleanup_test_files():
    """清理测试文件"""
    test_files = [
        "test_flags.jpg",
        "test_detection_result.jpg", 
        "integration_test.jpg"
    ]
    
    for file in test_files:
        if os.path.exists(file):
            os.remove(file)
            print(f"🗑️ 已删除测试文件: {file}")

def main():
    """主测试函数"""
    print("🏳️ 国旗识别系统 - 功能测试")
    print("=" * 50)
    
    # 运行各项测试
    tests = [
        ("国旗检测器", test_flag_detector),
        ("国旗分类器", test_flag_classifier),
        ("集成功能", test_integration)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 开始测试: {test_name}")
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ 测试 {test_name} 出现异常: {e}")
            results.append((test_name, False))
    
    # 显示测试结果
    print("\n" + "=" * 50)
    print("📊 测试结果汇总:")
    print("-" * 30)
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        print(f"{test_name}: {status}")
        if success:
            passed += 1
    
    print("-" * 30)
    print(f"总计: {passed}/{total} 个测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！系统运行正常。")
    else:
        print("⚠️ 部分测试失败，请检查系统配置。")
    
    # 清理测试文件
    print("\n🧹 清理测试文件...")
    cleanup_test_files()
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

