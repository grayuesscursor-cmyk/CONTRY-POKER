#!/usr/bin/env python3
"""
字体兼容性测试工具 - 纯命令行版本
测试macOS系统中可用的字体
"""

import sys
import os
import subprocess

def test_fonts_command_line():
    """测试字体兼容性 - 命令行版本"""
    print("🎨 macOS字体兼容性测试 - 命令行版本")
    print("=" * 50)
    
    # 测试的字体列表
    test_fonts = [
        "Arial",
        "Helvetica", 
        "Times New Roman",
        "黑体",
        "Heiti",
        "微软雅黑",
        "Microsoft YaHei",
        "PingFang SC",
        "Hiragino Sans",
        "STHeiti",
        "STSong"
    ]
    
    print("📋 测试字体列表:")
    for i, font in enumerate(test_fonts, 1):
        print(f"  {i:2d}. {font}")
    
    print("\n🔍 系统字体检查:")
    print("-" * 50)
    
    # 检查系统字体目录
    font_dirs = [
        "/System/Library/Fonts/",
        "/Library/Fonts/",
        "~/Library/Fonts/"
    ]
    
    available_fonts = set()
    
    for font_dir in font_dirs:
        expanded_dir = os.path.expanduser(font_dir)
        if os.path.exists(expanded_dir):
            try:
                for file in os.listdir(expanded_dir):
                    if file.endswith(('.ttf', '.otf', '.ttc')):
                        font_name = os.path.splitext(file)[0]
                        available_fonts.add(font_name)
            except PermissionError:
                print(f"  ⚠️ 无法访问: {expanded_dir}")
    
    print(f"✅ 系统字体目录检查完成")
    print(f"📊 发现 {len(available_fonts)} 个字体文件")
    
    # 测试字体兼容性
    print(f"\n🔍 字体兼容性测试:")
    print("-" * 50)
    
    compatible_fonts = []
    for font in test_fonts:
        # 检查字体是否在系统中
        font_found = False
        for available_font in available_fonts:
            if font.lower() in available_font.lower() or available_font.lower() in font.lower():
                font_found = True
                break
        
        if font_found:
            print(f"  ✅ {font} - 可能可用")
            compatible_fonts.append(font)
        else:
            print(f"  ❌ {font} - 未找到")
    
    # 系统信息
    print(f"\n🔧 系统信息:")
    print(f"  macOS版本: {os.uname().release}")
    print(f"  Python版本: {sys.version}")
    print(f"  架构: {os.uname().machine}")
    
    # 推荐配置
    print(f"\n💡 推荐配置:")
    print(f"  export FLAG_RECOGNITION_FONT_FAMILY=\"Arial\"")
    print(f"  export FLAG_RECOGNITION_FONT_SIZE=22")
    print(f"  export FLAG_RECOGNITION_FONT_COLOR=\"black\"")
    print(f"  export FLAG_RECOGNITION_FONT_WEIGHT=\"bold\"")
    print(f"  # 或者使用:")
    print(f"  export FLAG_RECOGNITION_FONT_FAMILY=\"Helvetica\"")
    print(f"  export FLAG_RECOGNITION_FONT_SIZE=22")
    print(f"  export FLAG_RECOGNITION_FONT_COLOR=\"black\"")
    print(f"  export FLAG_RECOGNITION_FONT_WEIGHT=\"bold\"")
    
    # 字体兼容性建议
    print(f"\n🎯 字体兼容性建议:")
    print(f"  1. Arial - 最安全的选择，所有macOS版本都支持")
    print(f"  2. Helvetica - macOS原生字体，完美兼容")
    print(f"  3. Times New Roman - 经典字体，无兼容性问题")
    print(f"  4. 避免使用中文字体名称，使用英文名称")
    
    # 测试当前配置
    print(f"\n📋 当前程序规则:")
    font_family = os.environ.get('FLAG_RECOGNITION_FONT_FAMILY', '未设置')
    font_size = os.environ.get('FLAG_RECOGNITION_FONT_SIZE', '未设置')
    font_color = os.environ.get('FLAG_RECOGNITION_FONT_COLOR', '未设置')
    font_weight = os.environ.get('FLAG_RECOGNITION_FONT_WEIGHT', '未设置')
    print(f"  字体: {font_family}")
    print(f"  大小: {font_size}")
    print(f"  颜色: {font_color}")
    print(f"  粗细: {font_weight}")
    
    if font_family in compatible_fonts:
        print(f"  ✅ 当前字体配置兼容")
    else:
        print(f"  ⚠️ 当前字体配置可能不兼容")
        print(f"  💡 建议使用: Arial 或 Helvetica")

def main():
    """主函数"""
    test_fonts_command_line()
    
    print(f"\n🎉 字体测试完成！")
    print(f"💡 建议使用Arial或Helvetica字体以确保最佳兼容性")

if __name__ == "__main__":
    main()
