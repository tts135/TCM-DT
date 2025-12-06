import pandas as pd
import os

# 获取当前工作目录
current_dir = os.getcwd()

# Excel文件路径
excel_file = os.path.join(current_dir, 'data', '症候证素表后.xlsx')

# 读取Excel文件
df = pd.read_excel(excel_file)

# 打印所有列名
print("所有列名 (索引: 列名):")
for i, col in enumerate(df.columns):
    print(f"{i}: {col}")

# 打印前几行数据的前10列
print("\n前5行数据的前10列:")
print(df.head().iloc[:, :10])
