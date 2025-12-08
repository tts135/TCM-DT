import json
import re

class TCMElementAnalyzer:
    def __init__(self, json_file='data/SD_Diagram.json'):
        self.json_file = json_file
        self.data = self.load_data()
        self.symptom_map = self.build_symptom_map()
        self.element_definitions = self.build_element_definitions()
    
    def load_data(self):
        """加载SD_Diagram.json数据"""
        with open(self.json_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def build_symptom_map(self):
        """构建症状代码到症状信息的映射"""
        symptom_map = {}
        for category in self.data:
            for symptom in category['symptoms']:
                symptom_map[symptom['code']] = symptom
        return symptom_map
    
    def build_element_definitions(self):
        """从数据中提取证素定义（编号和名称的映射）"""
        element_defs = {}
        pattern = r'(\d+)[：:]\s*([^=\[]+)\s*=\['
        
        for category in self.data:
            for symptom in category['symptoms']:
                if 'relatedSyndromes' in symptom:
                    for syndrome in symptom['relatedSyndromes']:
                        match = re.match(pattern, syndrome)
                        if match:
                            code = match.group(1)
                            name = match.group(2).strip()
                            element_defs[code] = name
        return element_defs
    
    def parse_syndrome_string(self, syndrome_str):
        """解析证素字符串，提取证素编号和权值"""
        # 匹配格式：28：湿=[8]40
        pattern = r'(\d+)[：:]\s*([^=\[]+)\s*=\[(\d+)\](\d+)'
        match = re.match(pattern, syndrome_str)
        if match:
            code = match.group(1)
            name = match.group(2).strip()
            # 提取第二个数字作为权值
            weight = int(match.group(4))
            return code, name, weight
        return None
    
    def analyze_patient_symptoms(self, symptom_codes):
        """分析患者症状，计算各证素的总权值"""
        element_scores = {}
        symptom_details = {}
        
        # 检查每个症状
        for code in symptom_codes:
            if code in self.symptom_map:
                symptom = self.symptom_map[code]
                symptom_details[code] = {
                    'name': symptom['name'],
                    'elements': []
                }
                
                # 处理相关证素
                if 'relatedSyndromes' in symptom:
                    for syndrome in symptom['relatedSyndromes']:
                        parsed = self.parse_syndrome_string(syndrome)
                        if parsed:
                            element_code, element_name, weight = parsed
                            
                            # 存储症状-证素关系
                            symptom_details[code]['elements'].append({
                                'element_code': element_code,
                                'element_name': element_name,
                                'weight': weight
                            })
                            
                            # 累加证素权值
                            if element_code not in element_scores:
                                element_scores[element_code] = {
                                    'name': element_name,
                                    'total_weight': 0,
                                    'symptoms': []
                                }
                            element_scores[element_code]['total_weight'] += weight
                            element_scores[element_code]['symptoms'].append({
                                'code': code,
                                'name': symptom['name'],
                                'weight': weight
                            })
        
        # 按总权值排序证素
        sorted_elements = sorted(
            element_scores.items(),
            key=lambda x: x[1]['total_weight'],
            reverse=True
        )
        
        return {
            'element_scores': dict(sorted_elements),
            'symptom_details': symptom_details
        }
    
    def generate_diagnosis_summary(self, analysis_result):
        """生成诊断摘要"""
        element_scores = analysis_result['element_scores']
        
        if not element_scores:
            return "未找到足够的证素信息进行诊断分析。"
        
        summary = "证素分析结果：\n"
        
        # 输出各证素的详细信息
        for code, info in element_scores.items():
            summary += f"\n{code}：{info['name']} = {info['total_weight']}\n"
            summary += "  相关症状：\n"
            for symptom in info['symptoms']:
                summary += f"    - {symptom['code']} {symptom['name']}: {symptom['weight']}\n"
        
        # 找出主要证素（权值最高的）
        primary_element = list(element_scores.items())[0]
        summary += f"\n主要证素：{primary_element[1]['name']}（权值：{primary_element[1]['total_weight']}）"
        
        return summary
    
    def verify_json_structure(self):
        """验证JSON文件结构"""
        print(f'JSON格式正确！')
        print(f'根节点类型: {type(self.data).__name__}')
        print(f'包含的category对象数量: {len(self.data)}')
        
        # 检查前几个category的信息
        print('\n前5个category信息:')
        for i, category in enumerate(self.data[:5]):
            print(f'Category {i+1}: ID={category["category_id"]}, Name={category["category_name"]}')
            print(f'  Symptoms count: {len(category["symptoms"])}')
        
        # 检查category_id是否唯一
        ids = [cat["category_id"] for cat in self.data]
        if len(ids) == len(set(ids)):
            print('\n所有category_id都是唯一的。')
        else:
            print('\n警告：存在重复的category_id！')
        
        # 显示提取的证素定义数量
        print(f'\n提取到的证素定义数量: {len(self.element_definitions)}')
        print('\n验证完成！')

# 示例用法
def main():
    analyzer = TCMElementAnalyzer()
    
    # 验证JSON结构
    analyzer.verify_json_structure()
    
    # 示例：分析患者症状
    print('\n' + '='*50)
    print('症状证素分析演示')
    print('='*50)
    
    # 示例症状代码（对应用户提到的高尿酸血症症状）
    sample_symptoms = ['0640', '0631', '0919', '1013', '1821']
    print(f'分析症状代码: {sample_symptoms}')
    
    # 执行分析
    result = analyzer.analyze_patient_symptoms(sample_symptoms)
    
    # 生成并显示诊断摘要
    summary = analyzer.generate_diagnosis_summary(result)
    print(summary)

if __name__ == "__main__":
    main()