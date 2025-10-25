#!/bin/bash

# 国旗识别系统安装和运行脚本

echo "🏳️ 国旗识别系统 - 安装脚本"
echo "================================"

# 检查Python版本
python_version=$(python3 --version 2>&1)
if [[ $? -ne 0 ]]; then
    echo "❌ 错误: 未找到Python3，请先安装Python3"
    exit 1
fi

echo "✅ 检测到Python版本: $python_version"

# 检查pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ 错误: 未找到pip3，请先安装pip"
    exit 1
fi

echo "✅ pip3 已安装"

# 创建虚拟环境（可选）
read -p "是否创建虚拟环境？(y/n): " create_venv
if [[ $create_venv == "y" || $create_venv == "Y" ]]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv flag_recognition_env
    source flag_recognition_env/bin/activate
    echo "✅ 虚拟环境已创建并激活"
fi

# 安装依赖
echo "📥 安装依赖包..."
pip3 install -r requirements.txt

if [[ $? -eq 0 ]]; then
    echo "✅ 依赖安装完成"
else
    echo "❌ 依赖安装失败"
    exit 1
fi

# 运行测试
echo "🧪 运行系统测试..."
python3 test_system.py

if [[ $? -eq 0 ]]; then
    echo "✅ 系统测试通过"
else
    echo "⚠️ 系统测试失败，但系统可能仍然可用"
fi

echo ""
echo "🎉 安装完成！"
echo ""
echo "使用方法:"
echo "1. 命令行版本:"
echo "   python3 main.py --image your_image.jpg"
echo ""
echo "2. Web界面版本:"
echo "   streamlit run app.py"
echo ""
echo "3. 运行测试:"
echo "   python3 test_system.py"
echo ""
echo "示例命令:"
echo "   python3 main.py --image test.jpg --visualize --verbose"
echo "   python3 main.py --image test.jpg --output results.json"
echo ""
echo "如需帮助，请运行:"
echo "   python3 main.py --help"

