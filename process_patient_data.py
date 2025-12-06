import json

# 读取SD_Diagram.json文件，建立code到name的映射
with open('data/SD_Diagram.json', 'r', encoding='utf-8') as f:
    sd_data = json.load(f)

# 创建code到name的映射字典
code_name_map = {}
for category in sd_data:
    for symptom in category['symptoms']:
        code_name_map[symptom['code']] = symptom['name']

# 用户提供的原始数据
original_data = {
    "diagnosis_id": "6764",
    "age": "55",
    "patient_name": "刘世琼",
    "gender": "女",
    "is_urate_lowering_drug": "2",
    "urate_lowering_drug_type": "-100",
    "has_gout_attack": "2",
    "is_gout_medication": "-100",
    "gout_medication_type": "-100",
    "comorbidity_none": "0",
    "comorbidity_hyperlipidemia": "1",
    "comorbidity_diabetes": "1",
    "comorbidity_obesity": "0",
    "comorbidity_hypertension": "0",
    "comorbidity_hyperthyroidism": "0",
    "comorbidity_hypothyroidism": "0",
    "comorbidity_other": "1",
    "symptoms_description": "易怒，入睡困难，醒后不易入睡，夜尿1-2次，颈部酸痛，纳可，油腻饮食易腹泻，喜热饮，头发油，口臭，咳嗽咳痰，痰色黑",
    "organized_symptoms": "急躁易怒，睡眠不实，夜尿多，项背拘急，经常腹泻，喜温恶凉，口臭，咳嗽，吐痰 ",
    "main_symptoms": [
        "0710:急躁易怒",
        "0704:睡眠不实",
        "1104:夜尿多",
        "0642:项背拘急",
        "1002:经常腹泻",
        "0232:喜温恶凉",
        "0921:口臭",
        "0801:咳嗽",
        "0804:吐痰"
    ],
    "other_symptoms": " ",
    "diagnosis": "",
    "evidence": "",
    "doctor": "",
    "certified_element_measurement": [
        "心神 = 4",
        "肝 =24",
        "热=12",
        "阳亢=32",
        "阴虚=14"
    ]
}

# 处理数据
processed_data = original_data.copy()

# 1. 删除diagnosis_time和address字段
if 'diagnosis_time' in processed_data:
    del processed_data['diagnosis_time']
if 'address' in processed_data:
    del processed_data['address']

# 2. 清空other_symptoms字段
processed_data['other_symptoms'] = ''

# 3. 将selected_categories中的code转换为名称，填充到main_symptoms
selected_codes = processed_data['selected_categories']
main_symptoms = []

for code in selected_codes:
    if code in code_name_map:
        main_symptoms.append(code_name_map[code])
    else:
        main_symptoms.append(f"未知症状({code})")

processed_data['main_symptoms'] = main_symptoms

# 4. 根据症状获取对应的症素内容
# 创建code到relatedSyndromes的映射
code_syndromes_map = {}
for category in sd_data:
    for symptom in category['symptoms']:
        code_syndromes_map[symptom['code']] = symptom['relatedSyndromes']

# 收集所有相关症素
all_syndromes = set()
for code in selected_codes:
    if code in code_syndromes_map:
        for syndrome in code_syndromes_map[code]:
            all_syndromes.add(syndrome)

# 转换为列表并赋值给selected_categories
processed_data['selected_categories'] = list(all_syndromes)

# 输出处理前后的数据对比
print("=== 原始数据 ===")
print(json.dumps(original_data, ensure_ascii=False, indent=2))
print("\n=== 处理后的数据 ===")
print(json.dumps(processed_data, ensure_ascii=False, indent=2))

# 保存处理后的数据到文件
with open('processed_patient_data.json', 'w', encoding='utf-8') as f:
    json.dump(processed_data, f, ensure_ascii=False, indent=2)

print("\n处理后的数据已保存到 processed_patient_data.json 文件")

# 输出main_symptoms_text和selected_categories的内容，便于用户查看
print("\n=== 主症内容 (main_symptoms_text) ===")
for i, symptom in enumerate(processed_data['main_symptoms']):
    print(f"{i+1}. {symptom}")

print("\n=== 症素内容 (selected_categories) ===")
for i, syndrome in enumerate(processed_data['selected_categories']):
    print(f"{i+1}. {syndrome}")