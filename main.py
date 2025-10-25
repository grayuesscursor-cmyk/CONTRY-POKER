#!/usr/bin/env python3
"""
国旗识别系统 - 命令行版本
支持检测图片中的国旗位置、大小并识别对应的国家
"""

import argparse
import os
import sys
import json
from datetime import datetime
from flag_detector import FlagDetector
from flag_classifier import FlagClassifier

def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="国旗识别系统 - 检测和识别图片中的国旗",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python main.py --image flag.jpg
  python main.py --image flag.jpg --output results.json
  python main.py --image flag.jpg --confidence 0.7 --visualize
        """
    )
    
    parser.add_argument(
        '--image', '-i',
        required=True,
        help='输入图片路径'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='输出结果文件路径 (JSON格式)'
    )
    
    parser.add_argument(
        '--confidence', '-c',
        type=float,
        default=0.5,
        help='检测置信度阈值 (默认: 0.5)'
    )
    
    parser.add_argument(
        '--visualize', '-v',
        action='store_true',
        help='生成可视化结果图片'
    )
    
    parser.add_argument(
        '--verbose', '-V',
        action='store_true',
        help='显示详细信息'
    )
    
    args = parser.parse_args()
    
    # 检查输入文件
    if not os.path.exists(args.image):
        print(f"错误: 图片文件不存在: {args.image}")
        sys.exit(1)
    
    print("🏳️ 国旗识别系统")
    print("=" * 50)
    print(f"输入图片: {args.image}")
    print(f"置信度阈值: {args.confidence}")
    print()
    
    try:
        # 初始化检测器和分类器
        print("正在初始化模型...")
        detector = FlagDetector()
        classifier = FlagClassifier()
        print("模型初始化完成!")
        print()
        
        # 检测国旗
        print("正在检测国旗...")
        detections = detector.detect_flags(args.image, args.confidence)
        
        if not detections:
            print("❌ 未检测到任何国旗")
            return
        
        print(f"✅ 检测到 {len(detections)} 个国旗")
        print()
        
        # 对检测到的国旗进行分类
        print("正在识别国旗对应的国家...")
        classified_detections = classifier.classify_flags_from_detections(args.image, detections)
        print("分类完成!")
        print()
        
        # 显示结果
        print("📊 检测结果:")
        print("-" * 30)
        
        for i, detection in enumerate(classified_detections):
            bbox = detection['bbox']
            country = detection.get('classified_country', detection['country'])
            confidence = detection['confidence']
            class_confidence = detection.get('classification_confidence', 0)
            
            print(f"国旗 {i+1}:")
            print(f"  国家: {country}")
            print(f"  位置: ({bbox['x1']:.1f}, {bbox['y1']:.1f}) - ({bbox['x2']:.1f}, {bbox['y2']:.1f})")
            print(f"  大小: {bbox['width']:.1f} × {bbox['height']:.1f}")
            print(f"  检测置信度: {confidence:.2f}")
            if class_confidence > 0:
                print(f"  分类置信度: {class_confidence:.2f}")
            
            # 显示前3个预测结果
            if 'top5_predictions' in detection:
                print("  前3个预测:")
                for j, pred in enumerate(detection['top5_predictions'][:3]):
                    print(f"    {j+1}. {pred['country']}: {pred['confidence']:.2f}")
            
            # 显示国家详细信息
            if args.verbose:
                country_info = classifier.get_country_info(country)
                print("  国家信息:")
                print(f"    英文名: {country_info['name_en']}")
                print(f"    大洲: {country_info['continent']}")
                print(f"    首都: {country_info['capital']}")
                print(f"    人口: {country_info['population']}")
                print(f"    面积: {country_info['area']}")
            
            print()
        
        # 生成可视化结果
        if args.visualize:
            print("正在生成可视化结果...")
            output_image_path = f"detected_flags_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            detector.visualize_detections(args.image, classified_detections, output_image_path)
            print(f"可视化结果已保存到: {output_image_path}")
            print()
        
        # 获取检测摘要
        summary = detector.get_detection_summary(classified_detections)
        print("📈 检测摘要:")
        print(f"  总国旗数: {summary['total_flags']}")
        print(f"  检测到的国家: {', '.join(summary['countries'])}")
        print(f"  平均置信度: {summary['average_confidence']:.2f}")
        
        if summary['largest_flag']:
            print(f"  最大国旗: {summary['largest_flag']['country']} (面积: {summary['largest_flag']['size']:.0f})")
        if summary['smallest_flag']:
            print(f"  最小国旗: {summary['smallest_flag']['country']} (面积: {summary['smallest_flag']['size']:.0f})")
        
        print()
        
        # 保存结果到文件
        if args.output:
            print(f"正在保存结果到: {args.output}")
            result_data = {
                'timestamp': datetime.now().isoformat(),
                'input_image': args.image,
                'confidence_threshold': args.confidence,
                'detections': classified_detections,
                'summary': summary
            }
            
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(result_data, f, ensure_ascii=False, indent=2)
            print("结果保存完成!")
        
        print("🎉 处理完成!")
        
    except Exception as e:
        print(f"❌ 处理过程中出现错误: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

