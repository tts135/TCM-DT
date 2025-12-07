#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
查看特定患者的main_symptoms字段
"""

import json

# 读取patient_data.json
with open('data/patient_data.json', 'r', encoding='utf-8') as f:
    patient_data = json.load(f)

# 查找诊断ID为6764的患者
for patient in patient_data:
    if patient.get('diagnosis_id') == '6764':
        print(f"患者诊断ID: {patient['diagnosis_id']}")
        print(f"患者姓名: {patient.get('patient_name', '未知')}")
        print(f"患者年龄: {patient.get('age', '未知')}")
        print(f"患者性别: {patient.get('gender', '未知')}")
        print("\n主要症状(main_symptoms):")
        for symptom in patient.get('main_symptoms', []):
            print(f"  - {symptom}")
        print("\n选中的症状分类(selected_categories):")
        for category in patient.get('selected_categories', []):
            print(f"  - {category}")
        break
else:
    print("未找到诊断ID为6764的患者")
