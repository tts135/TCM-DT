#!/usr/bin/env python
# -*- coding: utf-8 -*-

import pandas as pd
import os

def excel_to_txt(excel_path, txt_path):
    """
    将Excel文件中的数据读取并保存到txt文件中，实现数据对齐
    
    参数:
        excel_path: Excel文件路径
        txt_path: 输出txt文件路径
    """
    try:
        # 读取Excel文件
        print(f"正在读取Excel文件: {excel_path}")
        df = pd.read_excel(excel_path)
        
        # 获取数据信息
        print(f"总行数: {len(df)}")
        print(f"列数: {len(df.columns)}")
        print(f"列名: {list(df.columns)}")
        
        # 1. 删除前6列（序号、提交答卷时间、所用时间、来源、来源详情、来自IP）
        columns_to_drop = ['序号', '提交答卷时间', '所用时间', '来源', '来源详情', '来自IP']
        # 检查这些列是否存在
        existing_columns_to_drop = [col for col in columns_to_drop if col in df.columns]
        df = df.drop(columns=existing_columns_to_drop)
        print(f"删除了 {len(existing_columns_to_drop)} 列，剩余列数: {len(df.columns)}")
        
        # 2. 将所有NaN值填充为-100
        df = df.fillna(-100)
        
        # 3. 将所有数值列转换为整数类型
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                df[col] = df[col].astype(int)
        
        # 将所有数据转换为字符串格式，包括列名
        data = [df.columns.tolist()]  # 第一行为列名
        for index, row in df.iterrows():
            data.append([str(val) if val != -100 else "-100" for val in row])
        
        # 计算每一列的最大宽度（包括列名）
        col_widths = []
        for col_idx in range(len(data[0])):
            max_width = max(len(row[col_idx]) for row in data)
            col_widths.append(max_width)
        
        # 将数据写入txt文件，实现左对齐
        with open(txt_path, 'w', encoding='utf-8') as f:
            for row in data:
                # 使用格式化字符串实现左对齐，每列宽度为该列的最大宽度+2（增加一些间距）
                formatted_row = "".join(f"{cell:<{width+2}}" for cell, width in zip(row, col_widths))
                f.write(formatted_row + "\n")
        
        print(f"数据已成功保存到: {txt_path}")
        return True
    
    except Exception as e:
        print(f"处理过程中出错: {e}")
        return False

if __name__ == "__main__":
    # 设置文件路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    excel_file = os.path.join(current_dir, "data", "症候证素表后.xlsx")
    txt_file = os.path.join(current_dir, "data", "症候证素表数据.txt")
    
    # 执行转换
    excel_to_txt(excel_file, txt_file)