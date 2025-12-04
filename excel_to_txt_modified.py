import pandas as pd
import numpy as np

# 读取Excel文件
input_file = "data/症候证素表后.xlsx"
output_file = "data/症候证素表数据.txt"

# 读取Excel文件
df = pd.read_excel(input_file)

# 打印原始列名以便调试
print("原始列名:")
print(list(df.columns))

# 删除不需要的列
columns_to_remove = ['序号', '提交答卷时间', '所用时间', '来源', '来源详情', '来自IP']
# 检查哪些列实际存在
existing_columns_to_remove = [col for col in columns_to_remove if col in df.columns]
print(f"实际存在的待删除列: {existing_columns_to_remove}")

# 删除列
df = df.drop(columns=existing_columns_to_remove)

# 填充NaN值为-100
df = df.fillna(-100)

# 将所有数值列转换为整数（处理浮点数）
for col in df.columns:
    # 跳过文本列（如姓名、症状描述等）
    if df[col].dtype == 'float64' or df[col].dtype == 'int64':
        df[col] = df[col].astype(int)

# 将数据写入txt文件，使用制表符分隔
df.to_csv(output_file, sep='\t', index=False, encoding='utf-8')

print(f"\n已将Excel文件中的数据（不含前6列）保存到 {output_file}")
print(f"共处理 {len(df)} 行数据")
print(f"保留的列数: {len(df.columns)}")
print(f"修改后的列名: {list(df.columns)}")