# 创建HTML预览文件，展示对齐后的数据
with open('data/症候证素表数据.txt', 'r', encoding='utf-8') as f:
    lines = [line.strip() for i, line in enumerate(f) if i < 20]

# 创建HTML内容
html_content = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>对齐数据预览</title>
    <style>
        body {
            font-family: 'Microsoft YaHei', Arial, sans-serif;
            margin: 20px;
        }
        pre {
            background-color: #f5f5f5;
            padding: 10px;
            border: 1px solid #ddd;
            overflow-x: auto;
            font-family: 'Courier New', monospace;
            line-height: 1.5;
        }
    </style>
</head>
<body>
    <h1>对齐数据预览（前20行）</h1>
    <pre>
'''

# 添加数据行
html_content += '\n'.join(lines)
html_content += '''
    </pre>
    <p>注意：数据已实现左对齐，每列宽度根据该列最长内容自动调整。</p>
</body>
</html>
'''

# 保存HTML文件
with open('aligned_data_preview.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("HTML预览文件已生成：aligned_data_preview.html")
