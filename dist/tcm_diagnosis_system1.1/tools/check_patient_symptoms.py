#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
查看症候证素表数据.csv中特定患者的特定症状索引位置的值
"""

import json
import re
import csv

# 要检查的患者ID和症状索引
patient_id = "6764"
symptom_indices = [46, 167, 177, 179, 185, 198, 201, 241, 260, 265, 294, 540, 564, 567, 572, 575]

# 读取症候证素表数据.csv
patient_row = None
with open('data/症候证素表数据.csv', 'r', encoding='utf-8-sig') as f:
    reader = csv.reader(f)
    headers = next(reader)  # 跳过表头
    for row in reader:
        # 查找包含患者ID的行
        if row and row[0] == patient_id:
            patient_row = row
            break

if patient_row:
    print(f"找到患者{patient_id}对应的行")
    print("行内容长度:", len(patient_row))
    
    # 拆分行为元素
    elements = patient_row
    print(f"行拆分为{len(elements)}个元素")
    
    # 检查症状索引位置的值
    print(f"\n检查症状索引位置的值 (1=存在, -100=不存在):")
    for idx in symptom_indices:
        if idx < len(elements):
            print(f"索引{idx}: {elements[idx]}")
        else:
            print(f"索引{idx}: 超出行长度")
            
    # 统计行中值为1的索引数量
    ones_count = sum(1 for elem in elements if elem == '1')
    print(f"\n行中值为1的索引总数: {ones_count}")
    
    # 显示所有值为1的索引
    ones_indices = [i for i, elem in enumerate(elements) if elem == '1']
    print(f"值为1的索引列表: {ones_indices}")
    
    # 显示值为1的索引对应的症状代码（需要SD_Diagram.json）
    print(f"\n值为1的索引对应的症状代码:")
    try:
        with open('data/SD_Diagram.json', 'r', encoding='utf-8') as f:
            sd_data = json.load(f)
        
        # 构建索引到症状代码的映射
        index_to_code = {}
        current_index = 0  # 症候证素表数据.txt的第一列是患者ID，从第二列开始是症状
        
        for category in sd_data:
            for symptom in category['symptoms']:
                current_index += 1
                index_to_code[current_index] = symptom['code']
        
        # 显示值为1的索引对应的症状代码
        for idx in ones_indices:
            if idx in index_to_code:
                print(f"索引{idx}: {index_to_code[idx]}")
    except Exception as e:
        print(f"加载SD_Diagram.json时出错: {e}")
else:
    print(f"未找到患者{patient_id}对应的行")
