# 临时脚本用于查看txt文件的前10行
with open('data/症候证素表数据.txt', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        print(line.strip())
        if i >= 9:  # 显示前10行（索引从0开始）
            break
