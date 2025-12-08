import re
import os

# 定义标准格式的正则表达式
heading_pattern = re.compile(r'^[一二三四五六七八九十]+、.+$')  # 一级标题格式

# 症状条目格式：四位数字.症状名称
symptom_pattern = re.compile(r'^\s*(\d{4})\.([^\n]+)$')

# 检查单个症素条目（支持负号"一"）
single_syndrome_pattern = re.compile(r'(\d+)([\u4e00-\u9fa5]+)(=一?\[(\d+)\](\d+))')

# 常见错别字映射
common_mistakes = {
    '牌': '脾',
    '察': '瘀',
    '淡': '淡',  # 可能的错别字
    '紫': '紫'   # 可能的错别字
}

def check_read_txt_format(file_path):
    """检查read.txt文件的格式是否符合标准"""
    if not os.path.exists(file_path):
        print(f"错误：文件 {file_path} 不存在")
        return False
    
    errors = []
    line_number = 0
    seen_symptoms = set()  # 用于检查重复的症状条目
    expected_syndrome = False  # 标记是否期望看到症素数据行
    current_symptom_code = None  # 当前处理的症状代码
    
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    for line in lines:
        line_number += 1
        stripped_line = line.strip()
        original_line = line.rstrip()
        
        # 跳过空行
        if not stripped_line:
            expected_syndrome = False
            current_symptom_code = None
            continue
        
        # 检查一级标题
        if heading_pattern.match(stripped_line):
            expected_syndrome = False
            current_symptom_code = None
            continue
        
        # 检查症状条目
        symptom_match = symptom_pattern.match(line)
        if symptom_match:
            symptom_code = symptom_match.group(1)
            symptom_name = symptom_match.group(2).strip()
            
            # 检查重复的症状条目
            if symptom_code in seen_symptoms:
                errors.append(f"第{line_number}行：症状条目 {symptom_code} 重复出现")
            else:
                seen_symptoms.add(symptom_code)
            
            expected_syndrome = True  # 下一行应该是症素数据
            current_symptom_code = symptom_code
            continue
        
        # 检查症素数据行
        if expected_syndrome:
            # 检查是否包含括号注释
            if '（' in line or '）' in line:
                errors.append(f"第{line_number}行：症素数据行包含括号注释，格式不正确")
                
            # 检查是否有空格问题
            if ' ' in line.strip():
                errors.append(f"第{line_number}行：症素数据行包含空格，格式不正确")
            
            # 检查是否包含错别字
            for wrong, correct in common_mistakes.items():
                if wrong in line:
                    errors.append(f"第{line_number}行：症素数据行包含错别字 '{wrong}'，应该是 '{correct}'")
            
            # 检查症素数据格式
            if line.strip():
                syndromes = line.split('；')
                for syndrome in syndromes:
                    syndrome = syndrome.strip()
                    if syndrome:
                        single_match = single_syndrome_pattern.match(syndrome)
                        if not single_match:
                            errors.append(f"第{line_number}行：症素条目 '{syndrome}' 格式不正确")
            
            # 如果下一行不是新的症状条目或标题，可能是症素数据被分割到多行
            if line_number < len(lines):
                next_line = lines[line_number].strip()
                if next_line and not heading_pattern.match(next_line) and not symptom_pattern.match(lines[line_number]):
                    errors.append(f"第{line_number+1}行：症素数据被分割到多行，应该与第{line_number}行合并")
            
            continue
        
        # 检查是否是症素数据被分割到多行的情况
        if current_symptom_code and stripped_line and not heading_pattern.match(stripped_line) and not symptom_pattern.match(line):
            errors.append(f"第{line_number}行：症素数据被分割到多行，应该与第{current_symptom_code}行对应的症素数据行合并")
            continue
        
        # 如果以上格式都不匹配
        errors.append(f"第{line_number}行：未知格式 - '{original_line}'")
    
    # 输出检查结果
    if errors:
        print(f"发现 {len(errors)} 个格式错误：")
        # 只输出前50个错误，避免输出过多
        for i, error in enumerate(errors[:50]):
            print(f"  {error}")
        if len(errors) > 50:
            print(f"  ... 还有 {len(errors) - 50} 个错误未显示")
        return False
    else:
        print("所有行的格式都符合标准")
        return True

if __name__ == "__main__":
    file_path = "data/read.txt"
    check_read_txt_format(file_path)
