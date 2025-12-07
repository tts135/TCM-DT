#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从data/read.txt文件中提取证素编号并整理去重
"""

import os
import re

def extract_tcm_elements():
    """
    从read.txt文件中提取证素编号并去重
    
    Returns:
        list: 去重后的证素编号列表
    """
    # 构建文件路径 - 使用绝对路径确保从任何目录运行都能找到文件
    # 获取当前脚本所在目录的父目录（项目根目录）
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    file_path = os.path.join(project_root, 'data', 'read.txt')
    
    # 读取文件内容
    try:
        # 尝试使用UTF-8编码读取文件
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except UnicodeDecodeError:
        # 如果UTF-8失败，尝试使用GBK编码（中文Windows常用）
        try:
            with open(file_path, 'r', encoding='gbk') as f:
                content = f.read()
        except Exception as e:
            print(f"错误：使用GBK编码读取文件时发生错误 - {e}")
            return []
    except FileNotFoundError:
        print(f"错误：找不到文件 {file_path}")
        return []
    except Exception as e:
        print(f"错误：读取文件时发生错误 - {e}")
        return []
    
    # 使用正则表达式提取证素编号
    # 匹配模式：数字开头，后面跟着汉字，然后是等号（如"16表=["、"21外风=["）
    # 更精确的匹配：确保只匹配数字+汉字的证素格式
    pattern = r'([0-9]+[\u4e00-\u9fa5]+)=\['
    elements = re.findall(pattern, content)
    
    # 处理一些特殊情况，比如分号分隔的多个证素
    # 查找分号后接数字+汉字+等号的证素
    semicolon_pattern = r';\s*([0-9]+[\u4e00-\u9fa5]+)=\['
    semicolon_elements = re.findall(semicolon_pattern, content)
    
    # 合并两种方式找到的证素
    elements.extend(semicolon_elements)
    
    # 去除重复项
    unique_elements = list(set(elements))
    
    # 自定义排序函数：按证素编号的数字部分排序，然后按汉字部分排序
    def sort_key(element):
        # 提取数字部分和汉字部分
        import re
        match = re.match(r'([0-9]+)([\u4e00-\u9fa5]*)', element)
        if match:
            num_part = int(match.group(1))
            char_part = match.group(2)
            return (num_part, char_part)
        else:
            return (0, element)
    
    # 按数字部分排序，然后按汉字部分排序
    unique_elements.sort(key=sort_key)
    
    return unique_elements

def save_elements_to_file(elements, output_file='data/extracted_tcm_elements.txt'):
    """
    将提取的证素编号保存到文件
    
    Args:
        elements (list): 证素编号列表
        output_file (str): 输出文件路径
    """
    # 构建绝对路径
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    output_path = os.path.join(project_root, output_file)
    
    try:
        # 使用UTF-8编码保存文件，确保中文显示正常
        with open(output_path, 'w', encoding='utf-8-sig') as f:
            for element in elements:
                f.write(f"{element}\n")
        print(f"\n证素编号已保存到文件：{output_path}")
        return True
    except Exception as e:
        print(f"\n错误：保存文件时发生错误 - {e}")
        return False

def main():
    """
    主函数，执行提取和输出
    """
    print("正在从data/read.txt提取证素编号...")
    
    unique_elements = extract_tcm_elements()
    
    if not unique_elements:
        print("未提取到任何证素编号")
        return
    
    print(f"共提取到 {len(unique_elements)} 个不同的证素编号：")
    print("-" * 50)
    
    # 输出每个证素编号
    for element in unique_elements:
        print(element)
    
    print("-" * 50)
    
    # 保存结果到文件
    save_elements_to_file(unique_elements)
    
    print("提取完成！")

if __name__ == "__main__":
    main()
