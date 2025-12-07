import json

# 读取原始JSON文件
with open('data/SD_Diagram.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 创建新的结构 - 直接包含所有category对象的数组
new_structure = []

# 遍历所有symptom_*键
for key in data:
    # 将每个symptom数组中的category对象添加到新结构中
    new_structure.extend(data[key])

# 写入转换后的JSON
with open('SD_Diagram_transformed.json', 'w', encoding='utf-8') as f:
    json.dump(new_structure, f, ensure_ascii=False, indent=2)

print(f'转换完成！共提取了 {len(new_structure)} 个category对象。')
print('结果已保存到 SD_Diagram_transformed.json')