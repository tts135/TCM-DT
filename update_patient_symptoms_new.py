# -*- coding: utf-8 -*-
import json
import os

# 读取SD_Diagram.json文件，建立code到name的映射
sd_diagram_path = 'data/SD_Diagram.json'
with open(sd_diagram_path, 'r', encoding='utf-8') as f:
    sd_data = json.load(f)

# 创建code到name的映射字典
code_name_map = {}
for category in sd_data:
    for symptom in category['symptoms']:
        code_name_map[symptom['code']] = symptom['name']

# 读取patient_data.json文件
patient_data_path = 'data/patient_data.json'
with open(patient_data_path, 'r', encoding='utf-8') as f:
    patient_data = json.load(f)

# 统计更新情况
updated_patients = 0
updated_symptoms = 0
missing_codes = set()

# 处理每个患者数据
for patient in patient_data:
    patient_updated = False
    
    # 检查并更新main_symptoms字段
    if 'main_symptoms' in patient:
        updated_symptoms_list = []
        for symptom in patient['main_symptoms']:
            # 解析症状代码和名称
            if ':' in symptom:
                code, _ = symptom.split(':', 1)
                code = code.strip()
            else:
                # 如果症状格式不正确，尝试作为完整代码处理
                code = symptom.strip()
            
            if code in code_name_map:
                # 使用最新的症状名称
                updated_symptom = f"{code}:{code_name_map[code]}"
                if updated_symptom != symptom:
                    updated_symptoms_list.append(updated_symptom)
                    updated_symptoms += 1
                    patient_updated = True
                else:
                    updated_symptoms_list.append(symptom)
            else:
                # 记录缺失的代码
                missing_codes.add(code)
                updated_symptoms_list.append(symptom)  # 保留原始症状
        
        patient['main_symptoms'] = updated_symptoms_list
    
    if patient_updated:
        updated_patients += 1

# 保存更新后的patient_data.json
with open(patient_data_path, 'w', encoding='utf-8') as f:
    json.dump(patient_data, f, ensure_ascii=False, indent=2)

# 输出更新报告
print("患者数据更新完成！")
print(f"更新了 {updated_patients} 个患者的数据")
print(f"更新了 {updated_symptoms} 个症状名称")

if missing_codes:
    print(f"\n警告：以下症状代码在SD_Diagram.json中不存在：")
    for code in sorted(missing_codes):
        print(f"- {code}")
else:
    print("\n所有症状代码都在SD_Diagram.json中找到了对应的记录")
