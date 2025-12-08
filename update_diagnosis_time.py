import json
import os

# 读取患者数据文件
data_file = 'e:\\decompile\\TCM-DT\\data\\patient_data.json'

with open(data_file, 'r', encoding='utf-8') as f:
    patient_data = json.load(f)

# 为每个患者记录添加或更新就诊时间为2025.12.8.23
for record in patient_data:
    record['diagnosis_time'] = '2025.12.8.23'

# 保存更新后的数据
with open(data_file, 'w', encoding='utf-8') as f:
    json.dump(patient_data, f, ensure_ascii=False, indent=4)

print(f"已更新 {len(patient_data)} 条记录，就诊时间统一设置为 2025.12.8.23")