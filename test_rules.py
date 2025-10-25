#!/usr/bin/env python3
"""
测试程序规则是否正确应用
"""

import os
import sys

def test_program_rules():
    """测试程序规则"""
    print("🧪 测试程序规则配置...")
    print("="*50)
    
    # 测试规则1: ESC键退出
    exit_on_esc = os.environ.get('FLAG_RECOGNITION_EXIT_ON_ESC', '0')
    print(f"规则1 - ESC键退出: {'✅ 启用' if exit_on_esc == '1' else '❌ 禁用'}")
    
    # 测试规则2: 字体设置
    font_family = os.environ.get('FLAG_RECOGNITION_FONT_FAMILY', '未设置')
    font_size = os.environ.get('FLAG_RECOGNITION_FONT_SIZE', '未设置')
    font_color = os.environ.get('FLAG_RECOGNITION_FONT_COLOR', '未设置')
    font_weight = os.environ.get('FLAG_RECOGNITION_FONT_WEIGHT', '未设置')
    print(f"规则2 - 字体设置: {'✅' if font_family != '未设置' and font_size != '未设置' else '❌'}")
    print(f"   字体: {font_family}")
    print(f"   大小: {font_size}号")
    print(f"   颜色: {font_color}")
    print(f"   粗细: {font_weight}")
    
    print("\n📋 所有环境变量:")
    flag_vars = {k: v for k, v in os.environ.items() if k.startswith('FLAG_RECOGNITION_')}
    for key, value in flag_vars.items():
        print(f"   {key} = {value}")
    
    if not flag_vars:
        print("   ❌ 未找到任何FLAG_RECOGNITION_环境变量")
        print("   💡 请运行: source rules.sh")
    
    print("\n" + "="*50)
    
    # 测试PyQt6导入
    try:
        from PyQt6.QtWidgets import QApplication
        from PyQt6.QtCore import Qt
        from PyQt6.QtGui import QFont, QKeySequence, QShortcut
        print("✅ PyQt6相关模块导入成功")
        return True
    except ImportError as e:
        print(f"❌ PyQt6导入失败: {e}")
        return False

if __name__ == "__main__":
    success = test_program_rules()
    if success:
        print("🎉 程序规则测试完成！")
    else:
        print("❌ 程序规则测试失败！")
        sys.exit(1)
