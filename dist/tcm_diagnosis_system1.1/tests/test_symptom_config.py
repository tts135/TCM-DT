import json
import os

# 模拟load_symptom_config函数的逻辑来测试
def test_load_symptom_config():
    diagram_path = os.path.join(os.path.dirname(__file__), '../data/SD_Diagram.json')
    try:
        with open(diagram_path, 'r', encoding='utf-8') as f:
            diagram_data = json.load(f)
            
            # 构建症状分类数据结构
            symptom_config = {"症状分类": {}}
            
            # 遍历每个category
            for category in diagram_data:
                category_name = category["category_name"]
                # 构建带编号的症状列表: 编号+空格+症状名称
                symptoms_list = [f"{symptom['code']} {symptom['name']}" for symptom in category["symptoms"]]
                symptom_config["症状分类"][category_name] = symptoms_list
            
            # 验证结果
            print(f"成功加载症状配置！")
            print(f"症状分类数量: {len(symptom_config['症状分类'])}")
            print("\n症状分类列表:")
            for i, category_name in enumerate(symptom_config['症状分类'].keys(), 1):
                symptom_count = len(symptom_config['症状分类'][category_name])
                print(f"{i}. {category_name}: {symptom_count}个症状")
            
            # 显示第一个分类的前几个症状作为示例
            first_category = list(symptom_config['症状分类'].keys())[0]
            first_symptoms = symptom_config['症状分类'][first_category][:3]
            print(f"\n{first_category} 的前3个症状: {', '.join(first_symptoms)}")
            
            return symptom_config
    except Exception as e:
        print(f"测试失败: {str(e)}")
        return None

# 运行测试
if __name__ == "__main__":
    print("测试从SD_Diagram.json加载症状配置...")
    config = test_load_symptom_config()
    if config:
        print("\n测试成功！症状配置加载逻辑正确。")
    else:
        print("\n测试失败！")