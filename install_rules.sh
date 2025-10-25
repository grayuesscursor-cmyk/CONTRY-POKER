#!/bin/bash

# 国旗识别系统 - 规则安装脚本

echo "🏳️ 安装国旗识别系统快捷规则..."
echo "================================"

# 规则文件路径
RULES_FILE="/Users/black.huang/文档/POKER/TOOL/CONTRY-POKER/rules.sh"
SHELL_CONFIG=""

# 检测用户的shell类型
if [ -n "$ZSH_VERSION" ]; then
    SHELL_CONFIG="$HOME/.zshrc"
    echo "✅ 检测到Zsh shell"
elif [ -n "$BASH_VERSION" ]; then
    SHELL_CONFIG="$HOME/.bashrc"
    echo "✅ 检测到Bash shell"
else
    SHELL_CONFIG="$HOME/.profile"
    echo "⚠️ 未检测到特定shell，使用.profile"
fi

echo "📝 Shell配置文件: $SHELL_CONFIG"

# 检查规则是否已存在
if grep -q "国旗识别系统" "$SHELL_CONFIG" 2>/dev/null; then
    echo "⚠️ 规则已存在，正在更新..."
    # 删除旧的规则
    sed -i.bak '/# 国旗识别系统/,/^$/d' "$SHELL_CONFIG"
fi

# 添加规则到shell配置文件
echo "" >> "$SHELL_CONFIG"
echo "# 国旗识别系统快捷规则" >> "$SHELL_CONFIG"
echo "source $RULES_FILE" >> "$SHELL_CONFIG"
echo "" >> "$SHELL_CONFIG"

echo "✅ 规则已添加到 $SHELL_CONFIG"

# 使规则立即生效
source "$RULES_FILE"

echo ""
echo "🎉 安装完成！"
echo ""
echo "💡 使用方法:"
echo "  输入 'goo' 启动图形界面"
echo "  输入 'flag-help' 查看所有快捷命令"
echo ""
echo "🔄 请重新启动终端或运行以下命令使规则生效:"
echo "  source $SHELL_CONFIG"
echo ""
echo "📋 快捷命令列表:"
echo "  goo        - 启动图形界面"
echo "  flag-gui   - 启动图形界面"
echo "  flag-cli   - 启动命令行版本"
echo "  flag-test  - 运行测试"
echo "  flag-help  - 显示帮助"

