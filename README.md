# 🏳️ 国旗识别系统

这是一个基于深度学习的智能国旗识别系统，能够：
- **检测国旗位置和大小**：精确定位图片中的国旗区域
- **识别国旗对应的国家**：准确识别国旗所属的国家
- **提供详细信息**：包括国家基本信息、首都、人口等
- **可视化结果**：在图片上标注检测结果
- **多种使用方式**：支持命令行和Web界面

## 🚀 快速开始

### 简化版本（立即可用）
```bash
# 启动简化版本
./start.sh

# 或直接运行
python3 simple_main.py --image your_image.jpg --visualize --verbose
```

### 完整版本（需要安装依赖）
```bash
# 自动安装
./install.sh

# 手动安装
pip install -r requirements.txt

# 快速启动
./run.sh
```

## 📖 使用方法

### 1. PyQt6图形界面（推荐）
```bash
# 启动PyQt6图形界面
goo

# 或直接运行
python3 pyqt6_gui.py

# 或使用启动脚本
./start_pyqt6.sh
```

**功能特点：**
- ✅ 现代化PyQt6界面
- ✅ 多标签页显示（图片、结果、统计）
- ✅ 实时进度条显示
- ✅ 表格化结果展示
- ✅ 国家信息下拉选择
- ✅ 多线程检测处理
- ✅ 专业的布局管理
- ✅ 丰富的控件支持

### 2. Tkinter图形界面
```bash
# 启动Tkinter图形界面
flag-gui-tk

# 或直接运行
python3 gui_app_compatible.py
```

**功能特点：**
- ✅ 简洁的Tkinter界面
- ✅ 基础功能完整
- ✅ 兼容性良好

### 2. 简化版本（命令行）
```bash
# 交互式启动
./start.sh

# 直接检测图片
python3 simple_main.py --image your_image.jpg --visualize --verbose

# 创建测试图片并检测
python3 simple_test.py
```

**功能特点：**
- ✅ 无需安装复杂依赖
- ✅ 基于颜色和形状检测
- ✅ 支持42个国家识别
- ✅ 可视化结果展示
- ✅ 详细的国家信息
- ✅ JSON结果导出

### 2. Web界面（完整版本）
```bash
streamlit run app.py
```
然后在浏览器中打开 `http://localhost:8501`

**功能特点：**
- 拖拽上传图片
- 实时检测和识别
- 可视化结果展示
- 详细的国家信息
- 结果导出功能

### 3. 命令行模式（完整版本）
```bash
# 基本使用
python3 main.py --image your_image.jpg

# 带可视化结果
python3 main.py --image your_image.jpg --visualize

# 详细输出和结果保存
python3 main.py --image your_image.jpg --verbose --output results.json

# 调整检测阈值
python3 main.py --image your_image.jpg --confidence 0.7
```

**命令行参数：**
- `--image, -i`: 输入图片路径（必需）
- `--output, -o`: 输出结果文件路径（JSON格式）
- `--confidence, -c`: 检测置信度阈值（默认0.5）
- `--visualize, -v`: 生成可视化结果图片
- `--verbose, -V`: 显示详细信息

### 3. 系统测试
```bash
python3 test_system.py
```

## 🎯 功能特点

### 检测功能
- ✅ 支持多种图片格式（JPG, JPEG, PNG, BMP）
- ✅ 精确定位国旗位置和大小
- ✅ 可调节检测置信度阈值
- ✅ 支持批量检测

### 识别功能
- ✅ 识别42个主要国家的国旗
- ✅ 提供前5个最可能的预测结果
- ✅ 高精度分类算法
- ✅ 详细的国家信息

### 可视化功能
- ✅ 在图片上标注检测框
- ✅ 显示国家名称和置信度
- ✅ 支持结果图片保存
- ✅ 美观的界面设计

### 数据导出
- ✅ JSON格式结果导出
- ✅ 包含检测和分类信息
- ✅ 支持时间戳记录
- ✅ 便于后续分析

## 📊 支持的国家

系统支持识别以下42个主要国家的国旗：

**亚洲**: 中国、日本、韩国、印度、泰国、越南、菲律宾、印度尼西亚、马来西亚、新加坡、以色列、沙特阿拉伯、土耳其

**欧洲**: 英国、法国、德国、意大利、西班牙、荷兰、瑞士、瑞典、挪威、丹麦、芬兰、波兰、捷克、匈牙利、奥地利、比利时、葡萄牙、希腊、俄罗斯

**北美洲**: 美国、加拿大、墨西哥

**南美洲**: 巴西、阿根廷、智利

**大洋洲**: 澳大利亚、新西兰

**非洲**: 埃及、南非

## 🔧 技术架构

- **检测模型**: YOLOv8 (Ultralytics)
- **分类模型**: ResNet18 (PyTorch)
- **图像处理**: OpenCV, PIL
- **Web框架**: Streamlit
- **深度学习**: PyTorch, TorchVision

## 📁 项目结构

```
CONTRY-POKER/
├── pyqt6_gui.py           # PyQt6图形界面（推荐）
├── start_pyqt6.sh         # PyQt6启动脚本
├── install_pyqt6.sh       # PyQt6安装脚本
├── gui_app_compatible.py  # Tkinter图形界面
├── simple_main.py         # 命令行版本
├── simple_test.py         # 测试脚本
├── demo.py                # 演示脚本
├── interactive_cli.py     # 交互式命令行
├── app.py                 # Web界面（完整版）
├── main.py                # 命令行主程序（完整版）
├── flag_detector.py       # 国旗检测模块（完整版）
├── flag_classifier.py     # 国旗分类模块（完整版）
├── test_system.py         # 系统测试脚本（完整版）
├── requirements.txt       # 依赖包列表
├── rules.sh              # 快捷命令规则
├── install_rules.sh      # 规则安装脚本
└── README.md             # 项目说明文档
```

## 🛠️ 系统要求

- Python 3.7+
- 内存: 4GB+ (推荐8GB+)
- 存储: 2GB+ 可用空间
- GPU: 可选，支持CUDA加速

## 📝 使用示例

### 示例1: 图形界面使用（推荐）
```bash
# 启动图形界面
./start_gui.sh

# 在图形界面中：
# 1. 点击"选择图片"按钮选择图片
# 2. 调整置信度阈值滑块
# 3. 点击"开始检测"按钮
# 4. 查看检测结果和国家信息
# 5. 保存结果或图片
```

### 示例2: 命令行版本检测
```bash
# 交互式启动
./start.sh

# 直接检测图片
python3 simple_main.py --image flag_photo.jpg --visualize --verbose

# 创建测试图片
python3 simple_test.py
```

### 示例2: 完整版本检测
```bash
python3 main.py --image flag_photo.jpg --visualize --verbose
```

### 示例3: 批量处理并保存结果
```bash
python3 simple_main.py --image group_photo.jpg --output analysis.json --confidence 0.6
```

### 示例4: Web界面使用
1. 运行 `streamlit run app.py`
2. 在浏览器中打开界面
3. 上传包含国旗的图片
4. 点击"开始识别"
5. 查看检测结果和国家信息

## 🐛 故障排除

### 常见问题

**Q: 模型加载失败**
A: 确保网络连接正常，首次运行会自动下载预训练模型

**Q: 检测不到国旗**
A: 尝试降低置信度阈值（--confidence 0.3）

**Q: 识别结果不准确**
A: 确保图片清晰，国旗完整可见

**Q: Web界面无法访问**
A: 检查端口8501是否被占用，或尝试重启服务

## 📄 许可证

本项目仅供学习和研究使用。

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目！

## 📞 支持

如有问题，请通过以下方式联系：
- 提交GitHub Issue
- 发送邮件至项目维护者

---

**享受使用国旗识别系统！** 🎉
