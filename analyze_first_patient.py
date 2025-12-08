import json
from tools.tcm_element_analysis import get_analyzer

# 初始化证素分析器
analyzer = get_analyzer()

# 读取患者数据
with open('data/patient_data.json', 'r', encoding='utf-8') as f:
    patient_data = json.load(f)

# 获取第一个患者
first_patient = patient_data[0]
print("第一个患者信息:")
print(f"患者姓名: {first_patient['patient_name']}")
print(f"性别: {first_patient['gender']}")
print(f"年龄: {first_patient['age']}")
print(f"诊断ID: {first_patient['diagnosis_id']}")

# 获取主症列表
main_symptoms = first_patient['main_symptoms']
print("\n主症列表:")
for symptom in main_symptoms:
    print(f"  - {symptom}")

# 提取症状代码
main_symptom_codes = [s.split(':')[0] for s in main_symptoms]

# 执行证素分析
print("\n执行证素分析...")
analysis_result = analyzer.analyze_patient_symptoms(main_symptom_codes)

# 显示证素分析结果
print("\n证素分析结果:")
element_scores = analysis_result['element_scores']
for code, info in element_scores.items():
    print(f"  - {info['name']}: {info['total_weight']}")

# 显示证素计量提示
print("\n证素计量提示:")
evidence_metric = analyzer.get_evidence_metric_text(analysis_result)
print(f"  {evidence_metric}")

# 显示证素成立情况
print("\n证素成立情况:")
for code, info in element_scores.items():
    status = "成立" if info['total_weight'] >= 100 else "不成立"
    print(f"  - {info['name']}: {info['total_weight']} ({status})")

# 显示诊断证素
print("\n诊断证素:")
diagnosis_elements = analyzer.get_diagnosis_elements(analysis_result)
print(f"  {diagnosis_elements}")
