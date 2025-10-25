#!/bin/bash

# 安装PyQt6依赖

echo "🔧 正在安装PyQt6..."
echo "================================"

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到Python3"
    exit 1
fi

echo "✅ Python3 已安装"

# 安装PyQt6
echo "📦 正在安装PyQt6..."
pip3 install PyQt6

if [ $? -eq 0 ]; then
    echo "✅ PyQt6 安装成功"
else
    echo "❌ PyQt6 安装失败"
    echo "💡 请尝试手动安装: pip3 install PyQt6"
    exit 1
fi

# 测试导入
echo "🧪 测试PyQt6导入..."
python3 -c "from PyQt6.QtWidgets import QApplication; print('✅ PyQt6导入成功')"

if [ $? -eq 0 ]; then
    echo "🎉 PyQt6安装完成！"
    echo ""
    echo "🚀 现在可以运行PyQt6版本的图形界面:"
    echo "   python3 pyqt6_gui.py"
    echo ""
    echo "💡 或者更新goo命令使用PyQt6版本"
else
    echo "❌ PyQt6导入测试失败"
    exit 1
fi
