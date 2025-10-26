#!/usr/bin/env python3
"""
程序规则管理工具
用于查看、修改和管理国旗识别系统的程序规则
"""

import os
import sys

def show_current_rules():
    """显示当前规则"""
    print("📋 当前程序规则:")
    print("="*50)
    
    rules = {
        'ESC键退出': os.environ.get('FLAG_RECOGNITION_EXIT_ON_ESC', '0') == '1',
        '字体': os.environ.get('FLAG_RECOGNITION_FONT_FAMILY', '未设置'),
        '字体大小': os.environ.get('FLAG_RECOGNITION_FONT_SIZE', '未设置'),
        '字体颜色': os.environ.get('FLAG_RECOGNITION_FONT_COLOR', '未设置'),
        '字体粗细': os.environ.get('FLAG_RECOGNITION_FONT_WEIGHT', '未设置'),
        '国旗宽度': os.environ.get('FLAG_RECOGNITION_FLAG_WIDTH', '未设置'),
        '国旗高度': os.environ.get('FLAG_RECOGNITION_FLAG_HEIGHT', '未设置'),
        '尺寸约束': os.environ.get('FLAG_RECOGNITION_FLAG_SIZE_CONSTRAINT', '0') == '1'
    }
    
    for rule, value in rules.items():
        status = "✅" if value else "❌"
        if isinstance(value, bool):
            print(f"{status} {rule}: {'启用' if value else '禁用'}")
        else:
            print(f"{status} {rule}: {value}")
    
    print("\n📁 规则文件位置: rules.sh")
    print("💡 修改规则后请运行: source rules.sh")

def show_rule_options():
    """显示规则选项"""
    print("\n🔧 可配置的规则:")
    print("="*50)
    
    print("1. ESC键退出程序")
    print("   环境变量: FLAG_RECOGNITION_EXIT_ON_ESC")
    print("   可选值: 0 (禁用) 或 1 (启用)")
    print("   默认值: 1")
    print()
    
    print("2. 界面字体设置")
    print("   字体环境变量: FLAG_RECOGNITION_FONT_FAMILY")
    print("   字体大小环境变量: FLAG_RECOGNITION_FONT_SIZE")
    print("   字体颜色环境变量: FLAG_RECOGNITION_FONT_COLOR")
    print("   字体粗细环境变量: FLAG_RECOGNITION_FONT_WEIGHT")
    print("   可选字体: Arial, Helvetica, Times New Roman")
    print("   可选大小: 12-48")
    print("   可选颜色: black, white, red, blue, green")
    print("   可选粗细: normal, bold")
    print("   默认值: Arial 22号黑色粗体")
    print()
    
    print("3. 国旗检测尺寸约束")
    print("   国旗宽度环境变量: FLAG_RECOGNITION_FLAG_WIDTH")
    print("   国旗高度环境变量: FLAG_RECOGNITION_FLAG_HEIGHT")
    print("   尺寸约束环境变量: FLAG_RECOGNITION_FLAG_SIZE_CONSTRAINT")
    print("   说明: 限制检测区域为固定尺寸，提高检测准确性")
    print("   默认值: 53, 74, 1 (启用)")
    print()
    
    print("4. 其他规则（可扩展）")
    print("   可以添加更多环境变量来配置程序行为")

def generate_rules_template():
    """生成规则模板"""
    print("\n📝 规则配置模板:")
    print("="*50)
    
    template = """# 国旗识别系统 - 程序规则配置

# 规则1: ESC键完整退出程序
# 设置为1启用，0禁用
export FLAG_RECOGNITION_EXIT_ON_ESC=1

# 规则2: 界面字体设置
# 字体名称（推荐：Arial, Helvetica, Times New Roman）
export FLAG_RECOGNITION_FONT_FAMILY="Arial"
# 字体大小（12-48）
export FLAG_RECOGNITION_FONT_SIZE=22
# 字体颜色（black, white, red, blue, green）
export FLAG_RECOGNITION_FONT_COLOR="black"
# 字体粗细（normal, bold）
export FLAG_RECOGNITION_FONT_WEIGHT="bold"

# 规则3: 其他配置（可扩展）
# export FLAG_RECOGNITION_THEME="dark"  # 主题设置
# export FLAG_RECOGNITION_LANGUAGE="zh"  # 语言设置
# export FLAG_RECOGNITION_AUTO_SAVE=1    # 自动保存
"""
    
    print(template)

def main():
    """主函数"""
    print("🏳️ 国旗识别系统 - 规则管理工具")
    print("="*50)
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "show":
            show_current_rules()
        elif command == "options":
            show_rule_options()
        elif command == "template":
            generate_rules_template()
        elif command == "test":
            print("🧪 运行规则测试...")
            os.system("python3 test_rules.py")
        else:
            print(f"❌ 未知命令: {command}")
            print("💡 可用命令: show, options, template, test")
    else:
        # 默认显示当前规则
        show_current_rules()
        show_rule_options()
        
        print("\n💡 使用方法:")
        print("  python3 rule_manager.py show      - 显示当前规则")
        print("  python3 rule_manager.py options  - 显示规则选项")
        print("  python3 rule_manager.py template - 生成规则模板")
        print("  python3 rule_manager.py test      - 测试规则配置")

if __name__ == "__main__":
    main()
