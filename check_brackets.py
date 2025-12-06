import json
import unicodedata

# 打开并读取SD_Diagram.json文件
with open('data/SD_Diagram.json', 'r', encoding='utf-8') as file:
    data = json.load(file)

# 查找特定的条目
for item in data:
    if isinstance(item, dict) and 'symptoms' in item:
        for symptom in item['symptoms']:
            if symptom.get('code') == '0316':
                name = symptom.get('name', '')
                print(f"原始名称: {name}")
                print("\n字符分析:")
                for i, char in enumerate(name):
                    print(f"位置 {i}: '{char}' - Unicode: {ord(char)} - 名称: {unicodedata.name(char, 'Unknown')}")
                break
        break

# 比较不同类型的括号
print("\n\n括号类型比较:")
chinese_open = '（'
chinese_close = '）'
english_open = '('
english_close = ')'

print(f"中文左括号 '（': Unicode {ord(chinese_open)} - 名称: {unicodedata.name(chinese_open)}")
print(f"中文右括号 '）': Unicode {ord(chinese_close)} - 名称: {unicodedata.name(chinese_close)}")
print(f"英文左括号 '(': Unicode {ord(english_open)} - 名称: {unicodedata.name(english_open)}")
print(f"英文右括号 ')': Unicode {ord(english_close)} - 名称: {unicodedata.name(english_close)}")