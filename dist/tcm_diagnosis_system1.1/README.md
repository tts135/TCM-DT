# 中医（辅助）诊疗系统

这是一个基于Python和tkinter开发的中医辅助诊疗系统，用于帮助医生记录患者症状、诊断信息等。

## 功能特点

1. **患者信息管理**：记录患者基本信息，包括姓名、性别、年龄等
2. **症状选择**：提供分类的症状列表，可选择主症
3. **诊断记录**：记录临床诊断结果和证素分析
4. **数据管理**：支持新建、保存诊断记录
5. **症状数据转换**：从文本文件转换症状数据为JSON格式
6. **患者数据更新**：自动更新患者数据中的症状名称
7. **证素分析**：基于中医理论分析患者症状对应的证素

## 系统要求

- Python 3.6+
- tkinter（Python标准库，通常已包含）

## 项目结构

```
TCM-DT/
├── .venv/                    # 虚拟环境目录
├── README.md                 # 项目说明文档
├── __pycache__/              # Python编译缓存
├── build/                    # PyInstaller打包构建目录
├── copy_files.bat            # 文件复制批处理脚本
├── data/                     # 数据文件目录
│   ├── SD_Diagram.json       # 症状数据文件（核心数据）
│   ├── extracted_tcm_elements.txt  # 提取的中医元素数据
│   ├── patient_data.json     # 患者诊断数据
│   ├── read.txt              # 症状数据原始文本文件
│   ├── symptom_list.csv      # CSV格式的症状列表
│   ├── 症候证素表后.xlsx     # Excel格式的症状数据表
│   └── 症候证素表数据.csv     # CSV格式的症状数据表
├── dist/                     # 发布目录
├── package_dist.bat          # 发布打包批处理脚本
├── tcm_diagnosis_system.py   # 中医诊断系统主程序
├── tcm_diagnosis_system.spec # PyInstaller打包配置文件
├── test_categories_result.json # 分类测试结果
├── tests/                    # 测试脚本目录
│   ├── test_categories.py           # 分类测试
│   ├── test_categories_result.json  # 分类测试结果
│   ├── test_categories_selection.py # 分类选择测试
│   └── test_symptom_config.py       # 症状配置测试
├── tools/                    # 工具脚本目录
│   ├── check_patient_symptoms.py    # 检查患者症状
│   ├── check_read_txt_format.py     # 检查read.txt格式
│   ├── check_stats.py               # 检查症状数据统计信息
│   ├── convert_read_to_json.py      # 将read.txt转换为SD_Diagram.json并更新患者数据
│   ├── convert_to_csv.py            # 转换为CSV格式
│   ├── extract_symptoms_csv.py      # 提取CSV症状
│   ├── extract_tcm_elements.py      # 提取中医元素
│   ├── remove_brackets_from_names.py  # 移除症状名称中的括号内容
│   ├── tcm_element_analysis.py      # 中医元素分析模块
│   └── verify_json.py               # JSON数据验证工具
├── ui/                       # UI界面资源目录
├── update_patient_data_with_analysis.py  # 更新患者数据并进行分析
├── update_selected_categories.py     # 更新选中分类
├── view_patient.py            # 查看患者数据
└── 使用说明.md               # 系统使用说明文档
```

## 使用方法

### 启动诊疗系统

```bash
python tcm_diagnosis_system.py
```

### 更新症状数据

从read.txt更新SD_Diagram.json并同步更新patient_data.json中的症状名称：

```bash
python tools/convert_read_to_json.py
```

### 处理患者数据

处理和分析患者数据：

```bash
python update_patient_data_with_analysis.py
```

### 查看患者数据

```bash
python view_patient.py
```

### 更新选中分类

```bash
python update_selected_categories.py
```

## 打包流程

### 环境准备

确保已安装PyInstaller：

```bash
pip install pyinstaller
```

### 执行打包

使用PyInstaller进行打包：

```bash
pyinstaller tcm_diagnosis_system.spec
```

### 复制数据文件

打包完成后，使用以下批处理脚本复制数据文件到发布目录：

```bash
copy_files.bat
```

或者使用另一个打包脚本：

```bash
package_dist.bat
```

### 最终发布

打包完成后的可执行文件位于：

```
dist/tcm_diagnosis_system/tcm_diagnosis_system.exe
```

所有数据文件和工具脚本也会被复制到该目录下，确保系统可以正常运行。

### 检查read.txt格式

```bash
python tools/check_read_txt_format.py
```

## 操作指南

### 基本操作
- **新建**：创建新的诊断记录
- **保存**：保存当前诊断信息
- **关闭**：关闭当前诊断记录
- **退出**：退出系统

### 症状选择
1. 在右侧选择症状分类
2. 在症状列表中勾选相应症状作为主症
3. 在主症文本框中可查看已选择的主症
4. 可在症状列表中选择或取消选择症状

### 诊断信息
1. 填写患者基本信息
2. 选择或输入症状
3. 填写临床诊断和证素信息
4. 输入医生姓名
5. 保存诊断记录

## 注意事项

1. 本系统仅作为辅助工具，不能替代专业医生的诊断
2. 数据文件存储在data目录下，请勿随意修改
3. 运行convert_read_to_json.py会同时更新SD_Diagram.json和patient_data.json
4. 使用前建议备份patient_data.json文件

## 开发说明

本系统使用tkinter构建GUI界面，采用面向对象设计。主要模块包括：

- `TCMDiagnosisSystem`：主类，负责整体界面和功能管理
- `TCMElementAnalyzer`：中医元素分析类，负责症状分析和证素计算
- 界面布局：左侧患者信息区，右侧症状选择区
- 数据管理：当前诊断数据的存储和更新

## 扩展方向

1. 添加数据库支持，实现数据持久化
2. 增加诊断辅助算法，根据症状推荐可能的诊断结果
3. 完善打印功能和报表生成
4. 增加用户权限管理
5. 扩展症状数据库，增加更多分类和症状选项
6. 优化界面设计，提升用户体验
7. 添加数据统计和可视化功能
