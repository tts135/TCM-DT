#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
测试TCMElementAnalyzer类的功能
"""

import json
import os
from tools.verify_json import TCMElementAnalyzer

def main():
    # 初始化TCMElementAnalyzer
    sd_diagram_path = os.path.join(os.path.dirname(__file__), 'data', 'SD_Diagram.json')
    analyzer = TCMElementAnalyzer(json_file=sd_diagram_path)
    
    # 测试症状代码"0303"
    test_symptom_code = "0303"
    
    # 检查症状是否在symptom_map中
    if test_symptom_code in analyzer.symptom_map:
        print(f"找到症状 {test_symptom_code}: {analyzer.symptom_map[test_symptom_code]['name']}")
        
        # 打印症状的相关证素
        related_syndromes = analyzer.symptom_map[test_symptom_code]['relatedSyndromes']
        print(f"相关证素: {related_syndromes}")
        
        # 测试parse_syndrome_string方法
        for syndrome in related_syndromes:
            parsed = analyzer.parse_syndrome_string(syndrome)
            print(f"解析证素 '{syndrome}': {parsed}")
    else:
        print(f"未找到症状 {test_symptom_code}")
    
    # 测试analyze_patient_symptoms方法
    print("\n测试analyze_patient_symptoms方法:")
    test_symptoms = ['0303', '0902', '1104', '1202', '0232', '0703', '0804', '0805']
    result = analyzer.analyze_patient_symptoms(test_symptoms)
    
    print(f"证素分数: {result['element_scores']}")
    print(f"证素分数数量: {len(result['element_scores'])}")
    
    # 测试构建症状映射
    print(f"\n症状映射数量: {len(analyzer.symptom_map)}")
    
    # 测试构建证素定义
    print(f"证素定义数量: {len(analyzer.element_definitions)}")

if __name__ == "__main__":
    main()