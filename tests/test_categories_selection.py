import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# 模拟症状数据结构
sample_symptom_data = {
    "症状分类": {
        "疼痛部位相关": [
            "0401 头痛",
            "0417 胸背后痛",
            "0419 心痛",
            "0436 腹痛"
        ],
        "经常病相关症状": [
            "1201 月经提前",
            "1204 经量多",
            "1212 带下多而稀",
            "1220 遗精",
            "1222 滑精"
        ],
        "寒热相关症状": [
            "0101 怕冷",
            "0102 恶风",
            "0103 发热"
        ]
    }
}

class TestCategorySelection:
    def __init__(self, root):
        self.root = root
        self.root.title("症状分类选择测试")
        self.root.geometry("600x500")
        
        # 模拟诊断数据
        self.current_diagnosis = {
            "main_symptoms": [],
            "selected_categories": []
        }
        
        # 症状变量
        self.symptom_vars = {}
        self.symptom_data = sample_symptom_data
        
        # 创建界面
        self.create_ui()
    
    def create_ui(self):
        # 创建分割窗口
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 症状选择页面
        symptom_frame = ttk.Frame(notebook)
        notebook.add(symptom_frame, text="症状选择")
        
        # 左侧分类列表
        left_frame = ttk.Frame(symptom_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        ttk.Label(left_frame, text="症状分类", font=("SimHei", 12, "bold")).pack(pady=5)
        
        # 分类列表框（多选）
        self.category_listbox = tk.Listbox(left_frame, selectmode=tk.EXTENDED, font=("SimHei", 10))
        scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=self.category_listbox.yview)
        self.category_listbox.config(yscrollcommand=scrollbar.set)
        
        # 填充分类数据
        for category in sorted(self.symptom_data["症状分类"].keys()):
            self.category_listbox.insert(tk.END, category)
        
        self.category_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定选择事件
        self.category_listbox.bind("<<ListboxSelect>>", lambda e: self.update_symptoms_list())
        
        # 右侧症状复选框
        right_frame = ttk.Frame(symptom_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建症状复选框区域（带滚动条）
        symptoms_canvas = tk.Canvas(right_frame)
        scrollbar_y = ttk.Scrollbar(right_frame, orient="vertical", command=symptoms_canvas.yview)
        symptoms_canvas.configure(yscrollcommand=scrollbar_y.set)
        
        self.symptoms_checkbox_frame = ttk.Frame(symptoms_canvas)
        symptoms_canvas_window = symptoms_canvas.create_window((0, 0), window=self.symptoms_checkbox_frame, anchor="nw")
        
        symptoms_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 处理滚动条和窗口大小变化
        def on_symptoms_configure(event):
            symptoms_canvas.configure(scrollregion=symptoms_canvas.bbox("all"))
        
        def on_canvas_configure(event):
            symptoms_canvas.itemconfig(symptoms_canvas_window, width=event.width)
        
        self.symptoms_checkbox_frame.bind("<Configure>", on_symptoms_configure)
        symptoms_canvas.bind("<Configure>", on_canvas_configure)
        
        # 结果页面
        result_frame = ttk.Frame(notebook)
        notebook.add(result_frame, text="结果验证")
        
        ttk.Label(result_frame, text="诊断数据预览", font=("SimHei", 12, "bold")).pack(pady=10)
        
        # 创建文本框显示诊断数据
        self.result_text = tk.Text(result_frame, wrap=tk.WORD, font=("SimHei", 10))
        result_scrollbar = ttk.Scrollbar(result_frame, orient="vertical", command=self.result_text.yview)
        self.result_text.config(yscrollcommand=result_scrollbar.set)
        
        self.result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        result_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 保存按钮
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(button_frame, text="保存数据", command=self.save_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="更新预览", command=self.update_result_preview).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="重置", command=self.reset_data).pack(side=tk.LEFT, padx=5)
        
        # 初始更新症状列表
        self.update_symptoms_list()
    
    def update_symptoms_list(self):
        # 清空现有复选框
        for widget in self.symptoms_checkbox_frame.winfo_children():
            widget.destroy()
        
        # 获取选中的分类（用于显示）
        selected_indices = self.category_listbox.curselection()
        display_categories = [self.category_listbox.get(i) for i in selected_indices]
        
        # 从symptom_data中获取症状分类配置
        symptom_config = self.symptom_data.get("症状分类", {})
        
        if not display_categories:
            # 如果没有选择分类，显示所有症状
            ttk.Label(self.symptoms_checkbox_frame, text="所有症状", font=("SimHei", 10, "bold")).pack(anchor=tk.W, padx=5, pady=5)
            
            # 按分类组织显示所有症状
            for category in sorted(symptom_config.keys()):
                symptoms = symptom_config[category]
                
                # 显示分类名称
                ttk.Label(self.symptoms_checkbox_frame, text=f"{category}:", font=("SimHei", 9, "italic")).pack(anchor=tk.W, padx=10, pady=3)
                
                if symptoms:
                    for symptom in symptoms:
                        # 检查症状是否已经在symptom_vars中
                        if symptom not in self.symptom_vars:
                            self.symptom_vars[symptom] = tk.BooleanVar()
                            # 如果症状已经在main_symptoms中，设置为选中
                            if symptom in self.current_diagnosis['main_symptoms']:
                                self.symptom_vars[symptom].set(True)
                        
                        # 创建复选框
                        chk = ttk.Checkbutton(self.symptoms_checkbox_frame, text=symptom, variable=self.symptom_vars[symptom], 
                                              command=lambda s=symptom, v=self.symptom_vars[symptom]: self.on_symptom_select(s, v))
                        chk.pack(anchor=tk.W, padx=20, pady=1)
        else:
            # 显示当前选中的分类名称
            ttk.Label(self.symptoms_checkbox_frame, text=f"当前选中分类: {', '.join(display_categories)}", font=("SimHei", 10, "bold")).pack(anchor=tk.W, padx=5, pady=5)
            
            # 为每个选中的分类创建症状复选框
            for category in display_categories:
                if category in symptom_config:
                    symptoms = symptom_config[category]
                    
                    # 显示分类名称
                    ttk.Label(self.symptoms_checkbox_frame, text=f"{category}:", font=("SimHei", 9, "italic")).pack(anchor=tk.W, padx=10, pady=3)
                    
                    if symptoms:
                        for symptom in symptoms:
                            # 检查症状是否已经在symptom_vars中
                            if symptom not in self.symptom_vars:
                                self.symptom_vars[symptom] = tk.BooleanVar()
                                # 如果症状已经在main_symptoms中，设置为选中
                                if symptom in self.current_diagnosis['main_symptoms']:
                                    self.symptom_vars[symptom].set(True)
                            
                            # 创建复选框
                            chk = ttk.Checkbutton(self.symptoms_checkbox_frame, text=symptom, variable=self.symptom_vars[symptom], 
                                                  command=lambda s=symptom, v=self.symptom_vars[symptom]: self.on_symptom_select(s, v))
                            chk.pack(anchor=tk.W, padx=20, pady=1)
                    else:
                        # 如果该分类下没有症状，显示提示信息
                        ttk.Label(self.symptoms_checkbox_frame, text="该分类暂无症状数据").pack(anchor=tk.W, padx=20, pady=5)
    
    def on_symptom_select(self, symptom, var):
        # 模拟on_symptom_select方法的核心逻辑
        if var.get():
            # 症状被选中
            if symptom not in self.current_diagnosis['main_symptoms']:
                # 提取纯名称（去掉代码前缀）
                pure_name = symptom.split(' ', 1)[1] if ' ' in symptom else symptom
                self.current_diagnosis['main_symptoms'].append(pure_name)
                
                # 更新selected_categories
                self._update_selected_categories_for_symptom(symptom)
        else:
            # 症状被取消选中
            # 提取纯名称
            pure_name = symptom.split(' ', 1)[1] if ' ' in symptom else symptom
            if pure_name in self.current_diagnosis['main_symptoms']:
                self.current_diagnosis['main_symptoms'].remove(pure_name)
                
                # 清理不再使用的分类
                self._cleanup_unused_categories()
        
        # 更新结果预览
        self.update_result_preview()
    
    def _update_selected_categories_for_symptom(self, symptom):
        # 根据症状查找所属的分类
        for category, symptoms in self.symptom_data["症状分类"].items():
            if symptom in symptoms:
                # 如果该分类不在selected_categories中，则添加
                if category not in self.current_diagnosis['selected_categories']:
                    self.current_diagnosis['selected_categories'].append(category)
                break
    
    def _cleanup_unused_categories(self):
        # 确定当前所有选中症状所属的分类集合
        active_categories = set()
        
        # 反向查找：从main_symptoms中找到对应的完整症状名称，再找到所属分类
        # 构建症状名称到分类的映射
        symptom_to_category = {}
        for category, symptoms in self.symptom_data["症状分类"].items():
            for symptom in symptoms:
                pure_name = symptom.split(' ', 1)[1] if ' ' in symptom else symptom
                symptom_to_category[pure_name] = category
        
        # 找出当前main_symptoms中所有症状对应的分类
        for pure_name in self.current_diagnosis['main_symptoms']:
            if pure_name in symptom_to_category:
                active_categories.add(symptom_to_category[pure_name])
        
        # 更新selected_categories，只保留有症状被选中的分类
        self.current_diagnosis['selected_categories'] = list(active_categories)
    
    def update_result_preview(self):
        # 清空文本框
        self.result_text.delete(1.0, tk.END)
        
        # 格式化诊断数据为JSON
        formatted_data = json.dumps(self.current_diagnosis, ensure_ascii=False, indent=2)
        
        # 显示在文本框中
        self.result_text.insert(tk.END, formatted_data)
    
    def save_data(self):
        # 保存诊断数据到JSON文件
        file_path = "test_categories_result.json"
        
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.current_diagnosis, f, ensure_ascii=False, indent=2)
            
            # 显示成功消息
            messagebox.showinfo("成功", f"数据已成功保存到 {file_path}")
            
            # 打印到控制台供检查
            print(f"\n保存的诊断数据:")
            print(json.dumps(self.current_diagnosis, ensure_ascii=False, indent=2))
            
        except Exception as e:
            messagebox.showerror("错误", f"保存数据时出错: {str(e)}")
    
    def reset_data(self):
        # 重置诊断数据
        self.current_diagnosis = {
            "main_symptoms": [],
            "selected_categories": []
        }
        
        # 重置所有复选框状态
        for var in self.symptom_vars.values():
            var.set(False)
        
        # 清除分类列表的选择
        self.category_listbox.selection_clear(0, tk.END)
        
        # 更新症状列表和结果预览
        self.update_symptoms_list()
        self.update_result_preview()

if __name__ == "__main__":
    root = tk.Tk()
    app = TestCategorySelection(root)
    
    # 运行应用
    root.mainloop()