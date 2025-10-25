#!/usr/bin/env python3
"""
字体兼容性测试工具
测试macOS系统中可用的字体
"""

import sys
import os

def test_fonts():
    """测试字体兼容性"""
    print("🎨 macOS字体兼容性测试")
    print("=" * 50)
    
    # 测试的字体列表
    test_fonts = [
        "Arial",
        "Helvetica", 
        "San Francisco",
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
    
    print("\n🔍 测试结果:")
    print("-" * 50)
    
    # 测试Tkinter字体
    try:
        import tkinter as tk
        from tkinter import font as tkfont
        
        root = tk.Tk()
        available_fonts = tkfont.families()
        root.destroy()
        
        print("✅ Tkinter可用字体:")
        compatible_fonts = []
        for font in test_fonts:
            if font in available_fonts:
                print(f"  ✅ {font} - 可用")
                compatible_fonts.append(font)
            else:
                print(f"  ❌ {font} - 不可用")
        
        print(f"\n📊 兼容性统计:")
        print(f"  总测试字体: {len(test_fonts)}")
        print(f"  可用字体: {len(compatible_fonts)}")
        print(f"  兼容率: {len(compatible_fonts)/len(test_fonts)*100:.1f}%")
        
        print(f"\n🎯 推荐字体:")
        for font in compatible_fonts:
            if font in ["Arial", "Helvetica", "San Francisco", "Times New Roman"]:
                print(f"  ⭐ {font} - 强烈推荐")
            else:
                print(f"  ✅ {font} - 可用")
                
    except ImportError:
        print("❌ Tkinter不可用，无法测试字体")
    
    # 测试PyQt6字体
    try:
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtGui import QFontDatabase
        
        app = QApplication([])
        font_db = QFontDatabase()
        available_fonts = font_db.families()
        
        print(f"\n✅ PyQt6可用字体:")
        pyqt_compatible_fonts = []
        for font in test_fonts:
            if font in available_fonts:
                print(f"  ✅ {font} - 可用")
                pyqt_compatible_fonts.append(font)
            else:
                print(f"  ❌ {font} - 不可用")
        
        print(f"\n📊 PyQt6兼容性统计:")
        print(f"  总测试字体: {len(test_fonts)}")
        print(f"  可用字体: {len(pyqt_compatible_fonts)}")
        print(f"  兼容率: {len(pyqt_compatible_fonts)/len(test_fonts)*100:.1f}%")
        
    except ImportError:
        print("❌ PyQt6不可用，无法测试字体")
    
    # 系统字体检查
    print(f"\n🔧 系统字体检查:")
    print(f"  macOS版本: {os.uname().release}")
    print(f"  Python版本: {sys.version}")
    
    # 推荐配置
    print(f"\n💡 推荐配置:")
    print(f"  export FLAG_RECOGNITION_FONT_FAMILY=\"Arial\"")
    print(f"  export FLAG_RECOGNITION_FONT_SIZE=14")
    print(f"  # 或者使用:")
    print(f"  export FLAG_RECOGNITION_FONT_FAMILY=\"Helvetica\"")
    print(f"  export FLAG_RECOGNITION_FONT_SIZE=14")

def main():
    """主函数"""
    test_fonts()
    
    print(f"\n🎉 字体测试完成！")
    print(f"💡 建议使用Arial或Helvetica字体以确保最佳兼容性")

if __name__ == "__main__":
    main()
