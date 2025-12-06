with open('data/症候证素表数据.txt', 'r', encoding='utf-8') as f:
    lines = f.readlines()
    
    print("前5行数据:")
    for i, line in enumerate(lines[:5]):
        print(f"第 {i+1} 行:")
        print(line.strip())
        print("-" * 50)