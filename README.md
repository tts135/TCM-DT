# 中医（辅助）诊疗系统

这是一个基于Python和tkinter开发的中医辅助诊疗系统，用于帮助医生记录患者症状、诊断信息等。

## 功能特点

1. **患者信息管理**：记录患者基本信息，包括姓名、性别、年龄等
2. **症状选择**：提供分类的症状列表，可选择主症
3. **诊断记录**：记录临床诊断结果和证素分析
4. **数据管理**：支持新建、保存诊断记录
5. **症状数据转换**：从文本文件转换症状数据为JSON格式
6. **患者数据更新**：自动更新患者数据中的症状名称

## 系统要求

- Python 3.6+
- tkinter（Python标准库，通常已包含）

## 项目结构

```
TCM-DT/
├── data/                  # 数据文件目录
│   ├── SD_Diagram.json    # 症状数据文件（核心数据）
│   ├── patient_data.json  # 患者诊断数据
│   ├── patient_data_backup.json  # 患者数据备份
│   ├── read.txt           # 症状数据原始文本文件
│   ├── 症候证素表后.xlsx  # Excel格式的症状数据表
│   └── 症候证素表数据.txt  # 文本格式的症状数据表
├── tools/                 # 工具脚本目录
│   ├── check_stats.py               # 检查症状数据统计信息
│   ├── convert_read_to_json.py      # 将read.txt转换为SD_Diagram.json并更新患者数据
│   ├── remove_brackets_from_names.py  # 移除症状名称中的括号内容
│   ├── tcm_element_analysis.py      # 中医元素分析模块
│   ├── transform_json.py            # JSON数据转换工具
│   └── verify_json.py               # JSON数据验证工具
├── tests/                 # 测试脚本目录
│   ├── test_categories.py           # 分类测试
│   ├── test_categories_result.json  # 分类测试结果
│   ├── test_categories_selection.py # 分类选择测试
│   └── test_symptom_config.py       # 症状配置测试
├── tcm_diagnosis_system.py     # 中医诊断系统主程序
├── process_patient_data.py     # 处理患者数据的脚本
├── update_patient_data_with_analysis.py  # 更新患者数据并进行分析
└── README.md                  # 项目说明文档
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
python process_patient_data.py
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
4. 切换到"其他症"可输入其他症状描述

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