import json
import re

def convert_read_to_json():
    # 分类映射 - 更完整的分类识别
    category_map = {
        '一、始因等': {'id': 1, 'name': '始因相关'},
        '二、寒热': {'id': 2, 'name': '寒热相关'},
        '三、汗出': {'id': 3, 'name': '汗出相关'},
        '四、痞痛部位': {'id': 4, 'name': '痞痛部位相关'},
        '五、疼痛性质': {'id': 5, 'name': '疼痛性质相关'},
        '六、头身不适感': {'id': 6, 'name': '头身不适感相关'},
        '七、睡眠情志声音': {'id': 7, 'name': '睡眠情志声音相关'},
        '八、咳痰喘': {'id': 8, 'name': '咳痰喘相关'},
        '九、饮食口味': {'id': 9, 'name': '饮食口味相关'},
        '十、大便': {'id': 10, 'name': '大便相关'},
        '十二、经带精液等': {'id': 12, 'name': '经带精液等相关'},
        '十三、出血': {'id': 13, 'name': '出血相关'},
        '十四、神志面色': {'id': 14, 'name': '神志面色相关'},
        '十五、头面五官体征': {'id': 15, 'name': '头面五官体征相关'},
        '十六、颈胸腹部体征': {'id': 16, 'name': '颈胸腹部体征相关'},
        '十七、形体肌肤体征': {'id': 17, 'name': '形体肌肤体征相关'},
        '十八、舌象': {'id': 18, 'name': '舌象相关'},
        '十九、脉象等': {'id': 19, 'name': '脉象等相关'},
        '二十、血尿粪检测': {'id': 20, 'name': '血尿粪检测相关'}
    }
    
    # 初始化结果数据结构
    result = []
    
    # 读取read.txt文件
    with open('read.txt', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    # 提取所有分类标题
    categories_found = []
    for i, line in enumerate(lines):
        stripped_line = line.strip()
        if stripped_line and stripped_line in category_map:
            categories_found.append((i, stripped_line))
    
    print(f"找到 {len(categories_found)} 个分类")
    
    # 处理每个分类
    for idx, (line_num, category_title) in enumerate(categories_found):
        category_info = category_map[category_title]
        
        # 确定分类的结束位置
        end_line = categories_found[idx + 1][0] if idx + 1 < len(categories_found) else len(lines)
        
        # 处理分类内的症状
        category_symptoms = []
        i = line_num + 1
        
        while i < end_line:
            line = lines[i].strip()
            i += 1
            
            # 跳过空行
            if not line:
                continue
            
            # 检查是否是症状代码行
            symptom_match = re.match(r'(\d{4})\.\s*(.*)', line)
            if symptom_match:
                code = symptom_match.group(1)
                name = symptom_match.group(2).strip()
                
                # 收集相关证素
                related_syndromes = []
                
                # 继续读取下一行，直到没有更多相关证素或遇到新的症状或新的分类
                while i < end_line:
                    syndrome_line = lines[i].strip()
                    # 检查是否是新的症状条目或者新的分类
                    if not syndrome_line or re.match(r'\d{4}\.', syndrome_line) or syndrome_line in category_map:
                        break
                    
                    # 解析证素行，格式如："16表=[4]20；21外风=[4]20；22寒=[4]20"
                    # 先按中文分号分割
                    parts = syndrome_line.split('；')
                    for part in parts:
                        part = part.strip()
                        if not part:
                            continue
                            
                        # 匹配 "16表=[4]20" 这样的模式
                        match = re.match(r'(\d+)([^=]+)=(.+)', part)
                        if match:
                            syndrome_id = match.group(1)
                            syndrome_name = match.group(2).strip()
                            value = match.group(3)
                            # 标准化格式
                            related_syndromes.append(f"{syndrome_id}：{syndrome_name}={value}")
                    
                    i += 1
                
                # 创建症状对象
                symptom = {
                    'code': code,
                    'name': name,
                    'description': f"{name}的相关症状描述",
                    'relatedSyndromes': related_syndromes
                }
                
                category_symptoms.append(symptom)
        
        # 添加分类数据
        result.append({
            'category_id': category_info['id'],
            'category_name': category_info['name'],
            'symptoms': category_symptoms
        })
    
    # 写入到SD_Diagram.json文件
    with open('SD_Diagram.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    total_categories = len(result)
    total_symptoms = sum(len(cat['symptoms']) for cat in result)
    print(f"转换完成！共转换了{total_categories}个分类，{total_symptoms}个症状。")
    
    # 输出每个分类的症状数量
    for cat in result:
        print(f"- {cat['category_name']}: {len(cat['symptoms'])}个症状")

if __name__ == "__main__":
    convert_read_to_json()