import json
import re

# 定义正则表达式模式：匹配中文和英文括号及其内容
pattern = r'\s*[\(（][^)）]*[\)）]\s*'

# 递归处理所有包含name字段的对象
def process_item(item):
    if isinstance(item, dict):
        # 处理name字段
        if 'name' in item and isinstance(item['name'], str):
            # 移除括号及其内容，并去除首尾空格
            item['name'] = re.sub(pattern, '', item['name']).strip()
        
        # 递归处理所有值
        for value in item.values():
            process_item(value)
    elif isinstance(item, list):
        # 递归处理列表中的每个元素
        for element in item:
            process_item(element)

# 主函数，处理指定的JSON文件
def remove_brackets_from_names(json_file_path):
    """
    移除JSON文件中所有name字段的括号及其内容
    
    参数:
    json_file_path: str - JSON文件的路径
    """
    # 打开并读取JSON文件
    with open(json_file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)
    
    # 处理整个数据结构
    process_item(data)
    
    # 将处理后的数据保存回文件
    with open(json_file_path, 'w', encoding='utf-8') as file:
        json.dump(data, file, ensure_ascii=False, indent=2)

# 如果直接运行此脚本，则处理默认文件
if __name__ == "__main__":
    remove_brackets_from_names('data/SD_Diagram.json')
    print("处理完成！已移除所有name字段中括号内的内容。")