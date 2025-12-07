import json
import re

# 读取patient_data.json文件
with open('data/patient_data.json', 'r', encoding='utf-8') as f:
    patient_data = json.load(f)

# 遍历每个患者
for patient in patient_data:
    # 从main_symptoms中提取四位症状代码
    main_symptoms = patient.get('main_symptoms', [])
    extracted_codes = []
    seen_codes = set()
    
    for symptom in main_symptoms:
        # 使用正则表达式提取四位代码
        match = re.match(r'^([0-9]{4}):', symptom)
        if match:
            code = match.group(1)
            # 确保代码的唯一性并保持顺序
            if code not in seen_codes:
                extracted_codes.append(code)
                seen_codes.add(code)
    
    # 填充到selected_categories字段
    patient['selected_categories'] = extracted_codes

# 保存更新后的JSON数据
with open('data/patient_data.json', 'w', encoding='utf-8') as f:
    json.dump(patient_data, f, ensure_ascii=False, indent=2)

print("已成功将main_symptoms中的四位症状代码填充到selected_categories字段中")
print(f"共处理了 {len(patient_data)} 位患者的数据")
