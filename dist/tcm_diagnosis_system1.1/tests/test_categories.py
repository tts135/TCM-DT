import tkinter as tk
from tkinter import ttk
import json
import os

# 创建一个简单的测试窗口来模拟分类选择功能
root = tk.Tk()
root.title("分类选择测试")
root.geometry("400x300")

# 模拟诊断数据
current_diagnosis = {
    'selected_categories': []
}

# 模拟症状分类数据
symptom_categories = [
    "始因相关",
    "寒热相关症状",
    "汗出相关症状",
    "疼痛部位相关症状",
    "经带精液相关症状"
]

# 创建多选列表框
categories_frame = ttk.Frame(root)
categories_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

category_listbox = tk.Listbox(categories_frame, selectmode=tk.EXTENDED, width=40, height=10)
category_listbox.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

# 添加滚动条
scrollbar = ttk.Scrollbar(categories_frame, orient="vertical", command=category_listbox.yview)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
category_listbox.config(yscrollcommand=scrollbar.set)

# 添加分类项
for category in symptom_categories:
    category_listbox.insert(tk.END, category)

# 显示选中分类的标签
result_var = tk.StringVar(value="已选择的分类: []")
result_label = ttk.Label(root, textvariable=result_var, wraplength=350)
result_label.pack(pady=10)

# 更新选中分类的函数
def update_selected_categories():
    selected_indices = category_listbox.curselection()
    print(f"选中的索引: {selected_indices}")
    selected_categories = [category_listbox.get(i) for i in selected_indices]
    print(f"选中的分类列表: {selected_categories}")
    current_diagnosis['selected_categories'] = selected_categories
    result_var.set(f"已选择的分类: {selected_categories}")

# 保存到文件的函数
def save_to_file():
    test_file = "test_categories_result.json"
    with open(test_file, 'w', encoding='utf-8') as f:
        json.dump(current_diagnosis, f, ensure_ascii=False, indent=2)
    result_var.set(f"已保存到 {test_file}: {current_diagnosis['selected_categories']}")
    print(f"保存到文件: {current_diagnosis}")

# 绑定事件
category_listbox.bind('<<ListboxSelect>>', lambda event: update_selected_categories())

# 添加保存按钮
save_button = ttk.Button(root, text="保存选中分类", command=save_to_file)
save_button.pack(pady=10)

print("测试窗口已启动，请选择多个分类并点击保存按钮")
print("控制台将显示选中的索引和分类列表")

root.mainloop()