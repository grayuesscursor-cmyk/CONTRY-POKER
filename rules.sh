# 国旗识别系统 - 快捷启动规则

# 当输入 "goo" 时，启动国旗识别系统PyQt6图形界面（集成数据集版本）
alias goo='cd /Users/black.huang/文档/POKER/TOOL/CONTRY-POKER && python3 pyqt6_dataset_integrated.py'

# 其他快捷命令
alias flag-gui='cd /Users/black.huang/文档/POKER/TOOL/CONTRY-POKER && python3 pyqt6_gui.py'
alias flag-rules='cd /Users/black.huang/文档/POKER/TOOL/CONTRY-POKER && python3 rule_manager.py'
alias flag-dataset='cd /Users/black.huang/文档/POKER/TOOL/CONTRY-POKER && python3 create_dataset.py'
alias flag-detect='cd /Users/black.huang/文档/POKER/TOOL/CONTRY-POKER && python3 dataset_detector.py'
alias flag-fonts='cd /Users/black.huang/文档/POKER/TOOL/CONTRY-POKER && python3 test_fonts_cli.py'

# 显示帮助信息
alias flag-help='echo "🏳️ 国旗识别系统快捷命令:" && echo "  goo        - 启动PyQt6图形界面（集成数据集版本）" && echo "  flag-gui   - 启动PyQt6图形界面（原版）" && echo "  flag-rules - 规则管理工具" && echo "  flag-dataset - 生成国旗数据集" && echo "  flag-detect - 基于数据集检测" && echo "  flag-fonts - 测试字体兼容性" && echo "  flag-help  - 显示此帮助" && echo "" && echo "📋 程序规则:" && echo "  ESC键     - 完整退出程序" && echo "  字体设置  - Arial 22号黑色粗体" && echo "  国旗尺寸  - 检测区域固定53×74像素" && echo "" && echo "🔧 规则管理:" && echo "  flag-rules - 查看和管理规则" && echo "  source rules.sh - 重新加载规则" && echo "  python3 test_rules.py - 测试规则配置" && echo "" && echo "📊 数据集管理:" && echo "  flag-dataset - 生成100个国旗样本" && echo "  flag-detect - 使用真实数据集检测" && echo "  ls flag_dataset/ - 查看数据集结构" && echo "" && echo "🎨 字体管理:" && echo "  flag-fonts - 测试字体兼容性" && echo "  推荐字体: Arial, Helvetica, Times New Roman"'

# 程序规则配置
# 规则1: ESC键完整退出程序
export FLAG_RECOGNITION_EXIT_ON_ESC=1

# 规则2: 界面所有字体使用Arial 22号黑色粗体（另有说明的除外）
# macOS兼容字体选择：Arial, Helvetica, San Francisco, Times New Roman
export FLAG_RECOGNITION_FONT_FAMILY="Arial"
export FLAG_RECOGNITION_FONT_SIZE=22
export FLAG_RECOGNITION_FONT_COLOR="black"
export FLAG_RECOGNITION_FONT_WEIGHT="bold"

# 规则3: 国旗检测尺寸约束 - 被检测的国旗部分在原始图像中永远在53*74像素的方框内
export FLAG_RECOGNITION_FLAG_WIDTH=53
export FLAG_RECOGNITION_FLAG_HEIGHT=74
export FLAG_RECOGNITION_FLAG_SIZE_CONSTRAINT=1
