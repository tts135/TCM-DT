import json
import csv

# 加载SD_Diagram.json文件
def load_sd_diagram():
    try:
        with open('data/SD_Diagram.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except Exception as e:
        print(f"加载SD_Diagram.json失败: {e}")
        return None

# 提取所有症状的代码和名称
def extract_symptoms(diagram_data):
    symptoms = []
    if isinstance(diagram_data, list):
        for item in diagram_data:
            if isinstance(item, dict):
                # 检查是否为分类对象，包含category_id和symptoms字段
                if 'category_id' in item and 'symptoms' in item:
                    # 提取该分类下的所有症状
                    for symptom in item['symptoms']:
                        if isinstance(symptom, dict) and 'code' in symptom and 'name' in symptom:
                            symptoms.append({
                                'category_id': item['category_id'],
                                'category_name': item['category_name'],
                                'code': symptom['code'],
                                'name': symptom['name']
                            })
                else:
                    # 递归处理其他字典结构
                    symptoms.extend(extract_symptoms(item))
    elif isinstance(diagram_data, dict):
        # 如果是字典格式，递归查找
        for key, value in diagram_data.items():
            symptoms.extend(extract_symptoms(value))
    return symptoms

# 保存为CSV文件
def save_to_csv(symptoms, filename='data/symptom_list.csv'):
    if not symptoms:
        print("没有找到症状数据")
        return
    
    # 定义CSV字段名
    fieldnames = ['序号', '分类ID', '分类名称', '症状代码', '症状名称']
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            # 写入表头
            writer.writeheader()
            
            # 写入数据
            for idx, symptom in enumerate(symptoms, 1):
                writer.writerow({
                    '序号': idx,
                    '分类ID': symptom['category_id'],
                    '分类名称': symptom['category_name'],
                    '症状代码': symptom['code'],
                    '症状名称': symptom['name']
                })
        
        print(f"CSV文件已保存到 {filename}")
        print(f"共提取了 {len(symptoms)} 个症状")
        
        # 显示前10条数据作为预览
        print("\n前10条症状数据预览：")
        print("序号 | 分类名称 | 症状代码 | 症状名称")
        print("-" * 60)
        for i, symptom in enumerate(symptoms[:10], 1):
            print(f"{i:3d} | {symptom['category_name']} | {symptom['code']} | {symptom['name']}")
            
    except Exception as e:
        print(f"保存CSV文件失败: {e}")

# 主函数
def main():
    print("正在加载SD_Diagram.json文件...")
    diagram_data = load_sd_diagram()
    
    if not diagram_data:
        return
    
    print("正在提取症状数据...")
    symptoms = extract_symptoms(diagram_data)
    
    if not symptoms:
        print("没有找到症状数据")
        return
    
    # 保存为CSV文件
    save_to_csv(symptoms)
    
    print("\n任务完成！")

if __name__ == "__main__":
    main()
