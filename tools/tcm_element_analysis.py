import json
import re
import os

class TCMElementAnalyzer:
    """
    中医证素分析器，用于根据患者症状计算各证素的总权值
    """
    def __init__(self, json_file='data/SD_Diagram.json'):
        # Get the absolute path to the data file
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.json_file = os.path.join(base_dir, json_file)
        self.data = self.load_data()
        self.symptom_map = self.build_symptom_map()
        self.element_definitions = self.build_element_definitions()
    
    def load_data(self):
        """加载SD_Diagram.json数据"""
        try:
            with open(self.json_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载JSON数据失败: {e}")
            return []
    
    def build_symptom_map(self):
        """构建症状代码到症状信息的映射"""
        symptom_map = {}
        for category in self.data:
            print(f"处理分类: {category.get('name', 'Unknown')}, 症状数量: {len(category.get('symptoms', []))}")
            for symptom in category['symptoms']:
                # 构建映射：症状代码 -> 症状信息
                symptom_map[symptom['code']] = symptom
                # 同时构建：症状名称 -> 症状信息（用于从患者数据中查找）
                symptom_map[symptom['name']] = symptom
                print(f"添加症状映射: {symptom['code']} -> {symptom['name']}")
        
        print(f"症状映射构建完成，共 {len(symptom_map)} 个条目")
        return symptom_map
    
    def build_element_definitions(self):
        """从数据中提取证素定义（编号和名称的映射）"""
        element_defs = {}
        pattern = r'(\d+)：([^=\[]+)\s*=\['

        for category in self.data:
            for symptom in category['symptoms']:
                if 'relatedSyndromes' in symptom:
                    for syndrome in symptom['relatedSyndromes']:
                        match = re.match(pattern, syndrome)
                        if match:
                            code = match.group(1)
                            name = match.group(2).strip()
                            element_defs[code] = name
                            # 同时存储反向映射
                            element_defs[name] = code
        return element_defs
    
    def parse_syndrome_string(self, syndrome_str):
        """解析证素字符串，提取证素编号、名称和权值
        
        格式示例："16：表=[3]16"
        其中：
        - 16：证素编号
        - 表：证素名称
        - [3]：关联强度等级
        - 16：权值（用于加权求和）
        """
        pattern = r'(\d+)：([^=\[]+)\s*=\[(\d+)\](\d+)'
        match = re.match(pattern, syndrome_str)
        if match:
            code = match.group(1)
            name = match.group(2).strip()
            # 提取权值（格式为[关联强度]权值，我们使用权值部分）
            weight = int(match.group(4))
            return code, name, weight
        return None
    
    def analyze_patient_symptoms(self, patient_symptoms):
        """
        分析患者症状，计算各证素的总权值
        
        参数:
            patient_symptoms: 患者症状列表，可以是症状代码或症状名称
        
        返回:
            包含证素分数和症状详情的字典
        """
        print(f"分析症状: {patient_symptoms}")
        element_scores = {}
        symptom_details = {}
        
        # 检查每个症状
        for symptom_identifier in patient_symptoms:
            print(f"处理症状标识: {symptom_identifier}")
            # 尝试通过代码或名称查找症状
            if symptom_identifier in self.symptom_map:
                symptom = self.symptom_map[symptom_identifier]
                symptom_details[symptom_identifier] = {
                    'name': symptom['name'],
                    'code': symptom['code'],
                    'elements': []
                }
                
                # 处理相关证素
                if 'relatedSyndromes' in symptom:
                    for syndrome in symptom['relatedSyndromes']:
                        parsed = self.parse_syndrome_string(syndrome)
                        if parsed:
                            element_code, element_name, weight = parsed
                            
                            # 存储症状-证素关系
                            symptom_details[symptom_identifier]['elements'].append({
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
                                'code': symptom['code'],
                                'name': symptom['name'],
                                'weight': weight
                            })
            else:
                print(f"警告: 未找到症状标识 '{symptom_identifier}'")
        
        # 按总权值排序证素
        sorted_elements = sorted(
            element_scores.items(),
            key=lambda x: x[1]['total_weight'],
            reverse=True
        )
        
        print(f"分析结果: {len(sorted_elements)} 个证素")
        return {
            'element_scores': dict(sorted_elements),
            'symptom_details': symptom_details
        }
    
    def generate_diagnosis_summary(self, analysis_result):
        """
        生成诊断摘要，用于显示在证素计量提示框中
        """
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
        
        # 找出次要证素（权值次高的，如果有的话）
        if len(element_scores) > 1:
            secondary_element = list(element_scores.items())[1]
            summary += f"\n次要证素：{secondary_element[1]['name']}（权值：{secondary_element[1]['total_weight']}）"
        
        return summary
    
    def get_diagnosis_elements(self, analysis_result):
        """
        获取诊断证素字符串，用于显示在诊断证素输入框中
        格式：证素1,证素2,证素3...
        
        根据用户要求：
        - 当证素总权值≥100时，认为该证素成立
        - 显示所有成立的证素，而不仅仅是前3个
        """
        element_scores = analysis_result['element_scores']
        
        if not element_scores:
            return ""
        
        # 获取总权值≥100的所有证素
        established_elements = []
        for code, info in element_scores.items():
            # 只包含总权值≥100的证素
            if info['total_weight'] >= 100:
                established_elements.append(info['name'])
        
        # 如果没有证素达到阈值，返回权值最高的证素
        if not established_elements:
            # 仍然返回权值最高的证素，保持系统可用性
            for code, info in element_scores.items():
                established_elements.append(info['name'])
                break  # 只取第一个（权值最高的）
        
        return ",".join(established_elements)
    
    def get_evidence_metric_text(self, analysis_result):
        """
        获取格式化的证素计量文本，用于显示在证素计量提示框中
        
        根据用户要求：
        - 显示每个证素的总权值
        - 标记出总权值≥100的证素（成立的证素）
        - 证素按总权值降序排列
        """
        element_scores = analysis_result['element_scores']
        
        if not element_scores:
            return "未找到足够的证素信息进行诊断分析。"
        
        # 显示所有证素的总权值，并标记成立的证素
        elements_list = []
        for code, info in element_scores.items():
            # 标记成立的证素（总权值≥100）
            marker = "[成立]" if info['total_weight'] >= 100 else ""
            elements_list.append(f"{info['name']} = {info['total_weight']} {marker}")
        
        return "，".join(elements_list)

# 单例模式，方便在GUI中使用
_tcm_analyzer_instance = None

def get_analyzer():
    """获取TCMElementAnalyzer的单例实例"""
    global _tcm_analyzer_instance
    if _tcm_analyzer_instance is None:
        _tcm_analyzer_instance = TCMElementAnalyzer()
    return _tcm_analyzer_instance

# 测试函数
def test_analyzer():
    analyzer = get_analyzer()
    
    # 示例症状代码（对应用户提到的高尿酸血症症状）
    sample_symptoms = ['0640', '0631', '0919', '1013', '1821']
    print(f'分析症状代码: {sample_symptoms}')
    
    # 执行分析
    result = analyzer.analyze_patient_symptoms(sample_symptoms)
    
    # 显示结果
    print("\n诊断证素:")
    print(analyzer.get_diagnosis_elements(result))
    
    print("\n证素计量提示:")
    print(analyzer.get_evidence_metric_text(result))

if __name__ == "__main__":
    test_analyzer()