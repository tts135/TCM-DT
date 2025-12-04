#!/usr/bin/env python
# -*- coding: utf-8 -*-

import pandas as pd
import os

def excel_to_txt(excel_path, txt_path):
    """
    将Excel文件中的数据读取并保存到txt文件中
    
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
        
        # 将数据写入txt文件
        with open(txt_path, 'w', encoding='utf-8') as f:
            # 写入列名
            f.write("\t".join(str(col) for col in df.columns) + "\n")
            
            # 写入数据
            for index, row in df.iterrows():
                f.write("\t".join(str(val) if pd.notna(val) else "" for val in row) + "\n")
        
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