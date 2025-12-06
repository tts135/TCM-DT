#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
更新patient_data.json文件，为每个患者添加证素分析结果
"""

import json
import os
import sys
from tools.tcm_element_analysis import TCMElementAnalyzer

def main():
    # 初始化TCMElementAnalyzer
    sd_diagram_path = os.path.join(os.path.dirname(__file__), 'data', 'SD_Diagram.json')
    analyzer = TCMElementAnalyzer(json_file=sd_diagram_path)
    
    # 读取patient_data.json文件
    patient_data_path = os.path.join(os.path.dirname(__file__), 'data', 'patient_data.json')
    
    if not os.path.exists(patient_data_path):
        print(f"患者数据文件不存在: {patient_data_path}")
        return False
    
    try:
        with open(patient_data_path, 'r', encoding='utf-8') as f:
            patient_data = json.load(f)
        
        if not isinstance(patient_data, list):
            print(f"患者数据文件格式不正确，应该是一个列表")
            return False
            
    except (json.JSONDecodeError, IOError) as e:
        print(f"读取患者数据文件失败: {str(e)}")
        return False
    
    # 处理每个患者数据
    for i, patient in enumerate(patient_data):
        print(f"处理患者 {i+1}/{len(patient_data)}: {patient.get('patient_name', '未知患者')}")
        
        # 1. 转换selected_categories为带代码的症状名称填充到main_symptoms
        selected_codes = patient.get('selected_categories', [])
        main_symptoms = []
        
        for code in selected_codes:
            if code in analyzer.symptom_map:
                symptom_name = analyzer.symptom_map[code]['name']
                main_symptoms.append(f"{code}:{symptom_name}")
            else:
                main_symptoms.append(f"{code}:未知症状")
        
        patient['main_symptoms'] = main_symptoms
        
        # 2. 清空other_symptoms字段
        patient['other_symptoms'] = " "
        
        # 3. 分析症状，计算证素的总权值
        if selected_codes:
            result = analyzer.analyze_patient_symptoms(selected_codes)
            
            # 4. 转换证素分析结果为指定格式，填充到certified_element_measurement字段
            # 根据get_evidence_metric_text方法的逻辑，添加[成立]标记给总权值≥100的证素
            certified_elements = []
            for element_code, element_info in result['element_scores'].items():
                element_name = element_info['name']
                total_weight = element_info['total_weight']
                # 添加[成立]标记给总权值≥100的证素，只有在有标记时才添加空格
                if total_weight >= 100:
                    certified_elements.append(f"{element_name}={total_weight} [成立]")
                else:
                    certified_elements.append(f"{element_name}={total_weight}")
            
            patient['certified_element_measurement'] = certified_elements
        else:
            patient['certified_element_measurement'] = []
        
        # 5. 删除不需要的字段
        if 'diagnosis_time' in patient:
            del patient['diagnosis_time']
        if 'address' in patient:
            del patient['address']
    
    # 保存修改后的数据
    try:
        with open(patient_data_path, 'w', encoding='utf-8') as f:
            json.dump(patient_data, f, ensure_ascii=False, indent=2)
        
        print(f"成功更新 {len(patient_data)} 条患者记录到 {patient_data_path}")
        return True
        
    except Exception as e:
        print(f"保存患者数据文件失败: {str(e)}")
        return False

if __name__ == "__main__":
    if main():
        print("患者数据更新成功!")
    else:
        print("患者数据更新失败!")
        sys.exit(1)