#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
将症候证素表数据.txt中的数据导入到patient_data.json中
"""

import json
import os
import sys

def load_symptom_mapping():
    """
    加载症状映射，从read.txt中读取症状代码和名称的映射关系
    """
    mapping = {}
    read_file = os.path.join(os.path.dirname(__file__), 'data', 'read.txt')
    
    try:
        with open(read_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and '.' in line:
                    # 分割行，格式如: "865.1507.发白易脱"
                    parts = line.split('.')
                    if len(parts) >= 3:
                        code = parts[1]
                        name = parts[2]
                        mapping[code] = name
    except Exception as e:
        print(f"读取症状映射文件失败: {str(e)}")
    
    return mapping

def convert_symptoms_data(symptoms_str, mapping):
    """
    将症状数据转换为症状名称列表
    """
    if not symptoms_str or symptoms_str == "-100":
        return []
    
    symptoms = []
    for symptom in symptoms_str.split(','):
        symptom = symptom.strip()
        if ':' in symptom:
            code = symptom.split(':')[1]
            if code in mapping:
                symptoms.append(mapping[code])
            else:
                # 如果找不到映射，保留原始格式
                symptoms.append(symptom)
    
    return symptoms

def import_data():
    """
    导入数据从症候证素表数据.txt到patient_data.json
    """
    # 加载症状映射
    symptom_mapping = load_symptom_mapping()
    
    # 读取源数据文件
    source_file = os.path.join(os.path.dirname(__file__), 'data', '症候证素表数据.txt')
    target_file = os.path.join(os.path.dirname(__file__), 'data', 'patient_data.json')
    
    if not os.path.exists(source_file):
        print(f"源文件不存在: {source_file}")
        return False
    
    # 读取现有目标数据
    existing_data = []
    if os.path.exists(target_file):
        try:
            with open(target_file, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
            if not isinstance(existing_data, list):
                existing_data = []
        except (json.JSONDecodeError, IOError):
            existing_data = []
    
    # 读取源数据
    new_records = []
    try:
        with open(source_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
            # 跳过标题行
            for line in lines[1:]:
                line = line.strip()
                if not line:
                    continue
                
                # 分割数据
                parts = line.split('\t')
                if len(parts) < 20:  # 确保有足够的数据列
                    continue
                
                # 解析基本数据
                record = {
                    'diagnosis_id': parts[0],
                    'age': parts[1],
                    'patient_name': parts[2],
                    'gender': '男' if parts[3] == '1' else '女',
                    'is_urate_lowering_drug': parts[4],
                    'urate_lowering_drug_type': parts[5],
                    'has_gout_attack': parts[6],
                    'is_gout_medication': parts[7],
                    'gout_medication_type': parts[8],
                    'comorbidity_none': parts[9],
                    'comorbidity_hyperlipidemia': parts[10],
                    'comorbidity_diabetes': parts[11],
                    'comorbidity_obesity': parts[12],
                    'comorbidity_hypertension': parts[13],
                    'comorbidity_hyperthyroidism': parts[14],
                    'comorbidity_hypothyroidism': parts[15],
                    'comorbidity_other': parts[16],
                    'symptoms_description': parts[17],
                    'organized_symptoms': parts[18],
                    'diagnosis_time': '',  # 添加空的时间字段
                    'address': '',  # 添加空的地址字段
                    'main_symptoms': [],  # 将在下面填充
                    'other_symptoms': parts[18],  # 使用整理后症状作为其他症状
                    'diagnosis': '',  # 添加空的诊断字段
                    'evidence': '',  # 添加空的证素字段
                    'doctor': '',  # 添加空的医生字段
                    'selected_categories': []  # 添加空的选中分类字段
                }
                
                # 解析症状数据（从第19列开始）
                symptoms_start_index = 19
                symptoms_parts = parts[symptoms_start_index:]
                
                # 将症状代码转换为症状名称
                main_symptoms = []
                for i, symptom_value in enumerate(symptoms_parts):
                    if symptom_value != '-100' and i < len(lines[0].split('\t')) - symptoms_start_index:
                        # 获取标题行中对应的症状名称
                        header_parts = lines[0].split('\t')
                        if i + symptoms_start_index < len(header_parts):
                            symptom_header = header_parts[i + symptoms_start_index]
                            if ':' in symptom_header:
                                code = symptom_header.split(':')[1]
                                if code in symptom_mapping:
                                    main_symptoms.append(symptom_mapping[code])
                
                record['main_symptoms'] = main_symptoms
                
                # 添加到新记录列表
                new_records.append(record)
    
    except Exception as e:
        print(f"读取源数据失败: {str(e)}")
        return False
    
    # 合并数据，新记录在前
    merged_data = new_records + existing_data
    
    # 保存合并后的数据
    try:
        with open(target_file, 'w', encoding='utf-8') as f:
            json.dump(merged_data, f, ensure_ascii=False, indent=2)
        
        print(f"成功导入 {len(new_records)} 条记录到 {target_file}")
        return True
    
    except Exception as e:
        print(f"保存数据失败: {str(e)}")
        return False

if __name__ == "__main__":
    if import_data():
        print("数据导入成功!")
    else:
        print("数据导入失败!")
        sys.exit(1)