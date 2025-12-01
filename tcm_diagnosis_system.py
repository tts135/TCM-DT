import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import datetime
import os
import json

class TCMDiagnosisSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("中医（辅助）诊疗系统")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        # 设置中文字体支持
        self.setup_fonts()
        
        # 当前诊断数据
        self.current_diagnosis = {
            'diagnosis_id': self.generate_diagnosis_id(),
            'diagnosis_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'patient_name': '',
            'gender': '男',
            'age': '',
            'address': '',
            'main_symptoms': [],
            'other_symptoms': '',
            'diagnosis': '',
            'evidence': '',
            'doctor': '',
            'selected_categories': []  # 存储已选择的症状分类
        }
        
        # 从配置文件加载症状数据
        self.symptom_data = self.load_symptom_config()
        
        # 创建界面
        self.create_menu()
        self.create_toolbar()
        self.create_main_frame()
        
    def setup_fonts(self):
        # 设置字体配置
        self.font_family = ('SimHei', 'WenQuanYi Micro Hei', 'Heiti TC')
        
    def generate_diagnosis_id(self):
        # 生成序列号格式的诊断编号（001, 002, 003...）
        patient_data_file = os.path.join(os.path.dirname(__file__), 'patient_data.json')
        
        # 读取现有数据
        patient_data = []
        if os.path.exists(patient_data_file):
            try:
                with open(patient_data_file, 'r', encoding='utf-8') as f:
                    patient_data = json.load(f)
                if not isinstance(patient_data, list):
                    patient_data = []
            except (json.JSONDecodeError, IOError):
                patient_data = []
        
        # 找出最大的序号
        max_id = 0
        for record in patient_data:
            diagnosis_id = record.get('diagnosis_id', '')
            # 尝试提取数字部分
            try:
                # 支持纯数字或带有前缀的格式
                if diagnosis_id.isdigit():
                    num_id = int(diagnosis_id)
                elif diagnosis_id and diagnosis_id[0] in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' and diagnosis_id[1:].isdigit():
                    num_id = int(diagnosis_id[1:])
                else:
                    continue
                max_id = max(max_id, num_id)
            except ValueError:
                continue
        
        # 生成新的序号
        new_id = max_id + 1
        # 格式化为3位数字
        return f"{new_id:03d}"
    
    def create_menu(self):
        # 创建菜单栏
        menubar = tk.Menu(self.root)
        
        # 诊断菜单
        diag_menu = tk.Menu(menubar, tearoff=0)
        diag_menu.add_command(label="诊断", command=self.show_diagnosis)
        menubar.add_cascade(label="诊断(X)", menu=diag_menu)
        
        # 基本资料菜单
        data_menu = tk.Menu(menubar, tearoff=0)
        data_menu.add_command(label="基本资料", command=self.show_basic_info)
        menubar.add_cascade(label="基本资料(T)", menu=data_menu)
        
        # 退出菜单
        exit_menu = tk.Menu(menubar, tearoff=0)
        exit_menu.add_command(label="退出", command=self.root.quit)
        menubar.add_cascade(label="退出(Z)", menu=exit_menu)
        
        self.root.config(menu=menubar)
    
    def create_toolbar(self):
        # 创建工具栏
        toolbar = ttk.Frame(self.root, padding="5 5 5 5")
        toolbar.pack(side=tk.TOP, fill=tk.X)
        
        # 工具栏按钮
        btn_new = ttk.Button(toolbar, text="New", command=self.new_diagnosis)
        btn_new.pack(side=tk.LEFT, padx=2)
        
        btn_open = ttk.Button(toolbar, text="Open", command=self.open_diagnosis)
        btn_open.pack(side=tk.LEFT, padx=2)
        
        btn_save = ttk.Button(toolbar, text="Save", command=self.save_diagnosis)
        btn_save.pack(side=tk.LEFT, padx=2)
        
        btn_close = ttk.Button(toolbar, text="Close", command=self.close_diagnosis)
        btn_close.pack(side=tk.LEFT, padx=2)
        
        btn_print = ttk.Button(toolbar, text="Print", command=self.print_diagnosis)
        btn_print.pack(side=tk.LEFT, padx=2)
        
        btn_exit = ttk.Button(toolbar, text="Exit", command=self.root.quit)
        btn_exit.pack(side=tk.LEFT, padx=2)
    
    def create_main_frame(self):
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10 10 10 10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 左侧患者信息区域
        left_frame = ttk.LabelFrame(main_frame, text="患者信息", padding="5 5 5 5")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 诊断信息
        ttk.Label(left_frame, text="诊断号").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.diagnosis_id_var = tk.StringVar(value=self.current_diagnosis['diagnosis_id'])
        ttk.Entry(left_frame, textvariable=self.diagnosis_id_var, width=20).grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(left_frame, text="诊断时间").grid(row=0, column=2, sticky=tk.W, padx=5, pady=2)
        self.diagnosis_time_var = tk.StringVar(value=self.current_diagnosis['diagnosis_time'])
        ttk.Entry(left_frame, textvariable=self.diagnosis_time_var, width=20).grid(row=0, column=3, sticky=tk.W, padx=5, pady=2)
        
        # 患者基本信息
        ttk.Label(left_frame, text="姓名").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.patient_name_var = tk.StringVar()
        ttk.Entry(left_frame, textvariable=self.patient_name_var, width=15).grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(left_frame, text="性别").grid(row=1, column=2, sticky=tk.W, padx=5, pady=2)
        self.gender_var = tk.StringVar(value="男")
        gender_combo = ttk.Combobox(left_frame, textvariable=self.gender_var, values=["男", "女"], width=5)
        gender_combo.grid(row=1, column=3, sticky=tk.W, padx=5, pady=2)
        gender_combo.current(0)
        
        ttk.Label(left_frame, text="年龄").grid(row=1, column=4, sticky=tk.W, padx=5, pady=2)
        self.age_var = tk.StringVar()
        ttk.Entry(left_frame, textvariable=self.age_var, width=5).grid(row=1, column=5, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(left_frame, text="地址").grid(row=2, column=0, sticky=tk.W, padx=5, pady=2)
        self.address_var = tk.StringVar()
        ttk.Entry(left_frame, textvariable=self.address_var, width=40).grid(row=2, column=1, columnspan=5, sticky=tk.W, padx=5, pady=2)
        
        # 症状显示
        ttk.Label(left_frame, text="症状显示").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        self.symptom_type_var = tk.StringVar(value="main")
        ttk.Radiobutton(left_frame, text="主症", variable=self.symptom_type_var, value="main", command=self.update_symptom_display).grid(row=3, column=1, sticky=tk.W, padx=5, pady=2)
        ttk.Radiobutton(left_frame, text="其他症", variable=self.symptom_type_var, value="other", command=self.update_symptom_display).grid(row=3, column=2, sticky=tk.W, padx=5, pady=2)
        
        # 主症显示
        ttk.Label(left_frame, text="主症").grid(row=4, column=0, sticky=tk.NW, padx=5, pady=2)
        self.main_symptoms_var = tk.StringVar()
        ttk.Entry(left_frame, textvariable=self.main_symptoms_var, width=40).grid(row=4, column=1, columnspan=5, sticky=tk.W, padx=5, pady=2)
        
        # 其他症状显示
        ttk.Label(left_frame, text="其他症状").grid(row=5, column=0, sticky=tk.NW, padx=5, pady=2)
        self.other_symptoms_text = scrolledtext.ScrolledText(left_frame, width=40, height=5, wrap=tk.WORD)
        self.other_symptoms_text.grid(row=5, column=1, columnspan=5, sticky=tk.W+tk.E+tk.N+tk.S, padx=5, pady=2)
        
        # 临床诊断
        ttk.Label(left_frame, text="临床诊断").grid(row=6, column=0, sticky=tk.W, padx=5, pady=2)
        self.diagnosis_var = tk.StringVar()
        ttk.Entry(left_frame, textvariable=self.diagnosis_var, width=40).grid(row=6, column=1, columnspan=5, sticky=tk.W, padx=5, pady=2)
        
        # 诊断证素
        ttk.Label(left_frame, text="诊断证素").grid(row=7, column=0, sticky=tk.W, padx=5, pady=2)
        self.evidence_var = tk.StringVar()
        ttk.Entry(left_frame, textvariable=self.evidence_var, width=40).grid(row=7, column=1, columnspan=5, sticky=tk.W, padx=5, pady=2)
        
        # 证素计量提示
        ttk.Label(left_frame, text="证素计量提示").grid(row=8, column=0, sticky=tk.NW, padx=5, pady=2)
        self.evidence_metric_text = scrolledtext.ScrolledText(left_frame, width=40, height=5, wrap=tk.WORD)
        self.evidence_metric_text.grid(row=8, column=1, columnspan=5, sticky=tk.W+tk.E+tk.N+tk.S, padx=5, pady=2)
        
        # 医生信息
        ttk.Label(left_frame, text="医生").grid(row=9, column=0, sticky=tk.W, padx=5, pady=2)
        self.doctor_var = tk.StringVar()
        ttk.Entry(left_frame, textvariable=self.doctor_var, width=20).grid(row=9, column=1, sticky=tk.W, padx=5, pady=2)
        
        # 设置列权重，使输入框可以随窗口大小调整
        for i in range(6):
            left_frame.columnconfigure(i, weight=1)
        for i in range(10):
            left_frame.rowconfigure(i, weight=1)
        
        # 右侧症状选择区域 - 使用PanedWindow实现可调整宽度的两列布局
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建可调整宽度的分隔窗口
        self.paned_window = ttk.PanedWindow(right_frame, orient=tk.HORIZONTAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True)
        
        # 左侧症状分类 - 大幅增加默认宽度以确保病因分类列完全显示
        self.categories_container = ttk.Frame(self.paned_window, width=400)  # 进一步增加默认宽度
        self.paned_window.add(self.categories_container, weight=3)  # 进一步增加权重使默认分配更宽
        
        ttk.Label(self.categories_container, text="症状分类").pack(anchor=tk.W, padx=5, pady=2)
        self.symptom_categories_frame = ttk.Frame(self.categories_container)
        self.symptom_categories_frame.pack(fill=tk.BOTH, expand=True)
        
        # 右侧症状列表
        self.symptoms_container = ttk.Frame(self.paned_window)
        self.paned_window.add(self.symptoms_container, weight=3)  # 症状列权重更大
        
        ttk.Label(self.symptoms_container, text="症状").pack(anchor=tk.W, padx=5, pady=2)
        self.symptoms_frame = ttk.Frame(self.symptoms_container)
        self.symptoms_frame.pack(fill=tk.BOTH, expand=True)
        
        # 填充症状分类和症状
        self.populate_symptom_categories()
        self.populate_symptoms()
    
    def load_symptom_config(self):
        # 加载症状配置文件
        config_path = os.path.join(os.path.dirname(__file__), 'symptom_config.json')
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
                # 如果配置文件的格式不是{"症状分类": {...}}，则进行调整
                if "症状分类" not in config_data and isinstance(config_data, dict):
                    return {"症状分类": config_data}
                return config_data
        except Exception as e:
            messagebox.showerror("错误", f"加载症状配置文件失败: {str(e)}")
            # 返回完整的默认配置
            return {
                "症状分类": {
                    "始因": ["新起恶寒发热", "新起恶寒重", "新病无汗", "头痛", "喷嚏", "咳嗽", "项强", "舌淡红", "舌苔薄白", "脉浮", "脉紧", "发热恶寒", "寒热往来"],
                    "汗出": ["无汗", "有汗", "自汗", "盗汗", "战汗", "绝汗", "头汗", "半身汗出", "手足心汗"],
                    "疼痛部位": ["头痛", "胸痛", "胸背后痛", "心痛", "乳胀痛", "胁痛", "脘腹痛", "右上腹痛", "左上腹痛", "脐腹痛", "少腹痛", "小腹痛", "阴部痛/睾丸痛", "肛门痛", "身痛", "背痛", "腰痛", "腿痛", "腰脊痛", "经痛", "关节痛", "肌肉痛"],
                    "头身腰背": ["头晕", "目眩", "耳鸣", "耳聋", "鼻塞", "流涕", "咽痛", "声音嘶哑", "咳嗽", "气喘", "短气", "胸闷"],
                    "大便": ["便秘", "泄泻", "便溏", "痢疾", "便血", "肛门灼热", "里急后重", "大便色黑", "大便清稀", "完谷不化"],
                    "小便": ["尿频", "尿急", "尿痛", "尿闭", "尿失禁", "尿潴留", "尿血", "尿黄", "尿清长", "小便频数", "夜尿多"],
                    "饮食口味": ["口渴", "咽干", "口淡", "口苦", "口甜", "口咸", "口酸", "食欲减退", "多食易饥", "恶心", "呕吐", "吞酸", "呃逆", "嗳气", "嘈杂"],
                    "睡眠": ["失眠", "嗜睡", "多梦", "易醒", "早醒"],
                    "精神情志": ["烦躁", "易怒", "抑郁", "焦虑", "恐惧", "神疲乏力", "少气懒言", "心悸", "怔忡", "健忘", "谵语", "郑声"],
                    "妇女": ["月经不调", "痛经", "闭经", "崩漏", "带下异常", "妊娠反应", "产后症状", "月经量多", "月经量少", "月经先期", "月经后期"],
                    "舌象": ["舌质红", "舌质淡", "舌质暗", "舌有瘀斑", "舌苔白", "舌苔黄", "舌苔厚腻", "舌苔薄", "舌苔无", "舌体胖大", "舌体瘦", "舌边齿痕", "舌干少津", "舌苔灰黑"],
                    "脉象": ["浮脉", "沉脉", "迟脉", "数脉", "滑脉", "涩脉", "弦脉", "细脉", "洪脉", "弱脉", "结代脉", "促脉", "濡脉", "缓脉", "紧脉"],
                    "寒热": ["恶寒", "发热", "但寒不热", "但热不寒", "寒热往来", "身热不扬", "潮热", "五心烦热", "四肢厥冷", "手足心热"],
                    "皮肤": ["皮肤瘙痒", "皮疹", "斑疹", "丘疹", "水疱", "脓疱", "溃疡", "皮肤干燥", "皮肤湿润", "皮肤发黄", "皮下出血"],
                    "二阴": ["外阴瘙痒", "阴囊潮湿", "肛门瘙痒", "痔疮"],
                    "五官": ["目赤", "目涩", "目痛", "耳鸣", "耳聋", "鼻塞", "流涕", "咽痛", "牙痛", "口疮", "目黄", "牙龈出血"],
                    "气血津液": ["气促", "气短", "胸闷", "痰量", "痰色", "痰质", "出血", "水肿", "痰黄", "痰白", "痰稀", "痰稠", "痰中带血"],
                    "其他": ["体重变化", "乏力", "倦怠", "肢冷", "肢麻", "抽搐", "震颤", "昏迷", "水肿"]
                }
            }
    
    def populate_symptom_categories(self):
        # 从配置中获取症状分类数据
        categories = list(self.symptom_data.get("症状分类", {}).keys())
        
        # 创建多选列表框 - 大幅增加宽度以显示完整的病因分类名称
        self.category_listbox = tk.Listbox(self.symptom_categories_frame, width=40, height=25, selectmode=tk.EXTENDED)
        
        # 添加垂直滚动条
        v_scrollbar = ttk.Scrollbar(self.symptom_categories_frame, orient="vertical", command=self.category_listbox.yview)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.category_listbox.config(yscrollcommand=v_scrollbar.set)
        
        # 添加水平滚动条，确保长分类名称可以完全显示
        h_scrollbar = ttk.Scrollbar(self.symptom_categories_frame, orient="horizontal", command=self.category_listbox.xview)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.category_listbox.config(xscrollcommand=h_scrollbar.set)
        
        # 放置列表框
        self.category_listbox.pack(fill=tk.BOTH, expand=True)
        
        # 添加分类项
        for category in categories:
            self.category_listbox.insert(tk.END, category)
        
        # 设置默认选中状态为空
        # 绑定事件
        self.category_listbox.bind('<<ListboxSelect>>', self.on_category_select)
    
    def populate_symptoms(self):
        # 创建症状多选列表
        self.symptoms_scrollbar = ttk.Scrollbar(self.symptoms_frame, orient="vertical")
        self.symptoms_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.symptoms_canvas = tk.Canvas(self.symptoms_frame, yscrollcommand=self.symptoms_scrollbar.set)
        self.symptoms_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.symptoms_scrollbar.config(command=self.symptoms_canvas.yview)
        
        # 创建一个框架放置复选框
        self.symptoms_checkbox_frame = ttk.Frame(self.symptoms_canvas)
        self.symptoms_canvas_frame = self.symptoms_canvas.create_window((0, 0), window=self.symptoms_checkbox_frame, anchor="nw")
        
        # 初始化变量
        self.symptom_vars = {}  # 存储所有症状的选中状态
        self.current_category_symptoms = {}  # 存储当前显示的症状
        
        # 绑定事件处理滚动
        self.symptoms_checkbox_frame.bind("<Configure>", self.on_symptoms_configure)
        self.symptoms_canvas.bind("<Configure>", self.on_canvas_configure)
        
        # 初始化时直接显示所有症状
        self.update_symptoms_list()
    
    def update_symptoms_list(self):
        # 清空现有复选框
        for widget in self.symptoms_checkbox_frame.winfo_children():
            widget.destroy()
        
        # 重置当前分类症状字典
        self.current_category_symptoms = {}
        
        # 获取选中的分类
        selected_indices = self.category_listbox.curselection()
        selected_categories = [self.category_listbox.get(i) for i in selected_indices]
        
        # 更新当前诊断中的选中分类
        self.current_diagnosis['selected_categories'] = selected_categories
        
        # 从symptom_data中获取症状分类配置
        symptom_config = self.symptom_data.get("症状分类", {})
        
        if not selected_categories:
            # 如果没有选择分类，显示所有症状
            ttk.Label(self.symptoms_checkbox_frame, text="所有症状", font=(self.font_family[0], 10, 'bold')).pack(anchor=tk.W, padx=5, pady=5)
            
            # 按分类组织显示所有症状
            for category in sorted(symptom_config.keys()):
                symptoms = symptom_config[category]
                
                # 显示分类名称
                ttk.Label(self.symptoms_checkbox_frame, text=f"{category}:", font=(self.font_family[0], 9, 'italic')).pack(anchor=tk.W, padx=10, pady=3)
                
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
                        self.current_category_symptoms[symptom] = chk
                else:
                    # 如果该分类下没有症状，显示提示信息
                    ttk.Label(self.symptoms_checkbox_frame, text="该分类暂无症状数据").pack(anchor=tk.W, padx=20, pady=5)
        else:
            # 显示当前选中的分类名称
            ttk.Label(self.symptoms_checkbox_frame, text=f"当前选中分类: {', '.join(selected_categories)}", font=(self.font_family[0], 10, 'bold')).pack(anchor=tk.W, padx=5, pady=5)
            
            # 为每个选中的分类创建症状复选框
            for category in selected_categories:
                if category in symptom_config:
                    symptoms = symptom_config[category]
                    
                    # 显示分类名称
                    ttk.Label(self.symptoms_checkbox_frame, text=f"{category}:", font=(self.font_family[0], 9, 'italic')).pack(anchor=tk.W, padx=10, pady=3)
                    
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
                            self.current_category_symptoms[symptom] = chk
                    else:
                        # 如果该分类下没有症状，显示提示信息
                        ttk.Label(self.symptoms_checkbox_frame, text="该分类暂无症状数据").pack(anchor=tk.W, padx=20, pady=5)
        
        # 更新滚动区域
        self.on_symptoms_configure(None)
    
    def on_category_select(self, event):
        # 当选择症状分类时更新症状列表
        selected_indices = self.category_listbox.curselection()
        if selected_indices:
            # 更新症状列表，但不清除之前选中的症状
            self.update_symptoms_list()
    
    def on_symptom_select(self, symptom, var):
        # 当选择症状时更新主症显示
        if var.get():
            # 添加到主症
            if symptom not in self.current_diagnosis['main_symptoms']:
                self.current_diagnosis['main_symptoms'].append(symptom)
        else:
            # 从主症中移除
            if symptom in self.current_diagnosis['main_symptoms']:
                self.current_diagnosis['main_symptoms'].remove(symptom)
        
        # 更新显示
        self.update_symptom_display()
    
    # new_diagnosis方法已在前面定义，这里省略
    
    def update_symptom_display(self):
        # 更新症状显示
        self.main_symptoms_var.set(", ".join(self.current_diagnosis['main_symptoms']))
        
        # 如果当前选择的是其他症，则自动填充一些示例文本
        if self.symptom_type_var.get() == "other" and not self.other_symptoms_text.get(1.0, tk.END).strip():
            self.other_symptoms_text.insert(tk.END, "新起恶寒发热，新起恶寒重，新病无汗，头痛，喷嚏，\n咳嗽，项强，舌淡红，舌苔薄白，脉浮，脉紧")
    
    def on_symptoms_configure(self, event):
        # 更新画布滚动区域
        self.symptoms_canvas.configure(scrollregion=self.symptoms_canvas.bbox("all"))
    
    def on_canvas_configure(self, event):
        # 设置画布宽度
        self.symptoms_canvas.itemconfig(self.symptoms_canvas_frame, width=event.width)
    
    def show_diagnosis(self):
        # 显示诊断页面
        messagebox.showinfo("提示", "已在诊断页面")
    
    def show_basic_info(self):
        # 显示患者基本资料
        # 创建新窗口
        info_window = tk.Toplevel(self.root)
        info_window.title("患者基本资料")
        info_window.geometry("800x600")
        info_window.resizable(True, True)
        
        # 创建滚动条框架
        frame = ttk.Frame(info_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建水平滚动条
        h_scrollbar = ttk.Scrollbar(frame, orient="horizontal")
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 创建垂直滚动条
        v_scrollbar = ttk.Scrollbar(frame)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 创建表格
        tree = ttk.Treeview(frame, columns=("诊断号", "诊断时间", "姓名", "性别", "年龄", "地址"),
                           show="headings", yscrollcommand=v_scrollbar.set,
                           xscrollcommand=h_scrollbar.set)
        
        # 设置列宽和标题
        tree.column("诊断号", width=100, anchor="center")
        tree.column("诊断时间", width=150, anchor="center")
        tree.column("姓名", width=100, anchor="center")
        tree.column("性别", width=50, anchor="center")
        tree.column("年龄", width=50, anchor="center")
        tree.column("地址", width=200, anchor="center")
        
        # 设置列标题
        tree.heading("诊断号", text="诊断号")
        tree.heading("诊断时间", text="诊断时间")
        tree.heading("姓名", text="姓名")
        tree.heading("性别", text="性别")
        tree.heading("年龄", text="年龄")
        tree.heading("地址", text="地址")
        
        # 绑定滚动条
        v_scrollbar.config(command=tree.yview)
        h_scrollbar.config(command=tree.xview)
        
        # 读取患者数据
        patient_data_file = os.path.join(os.path.dirname(__file__), 'patient_data.json')
        patient_data = []
        
        if os.path.exists(patient_data_file):
            try:
                with open(patient_data_file, 'r', encoding='utf-8') as f:
                    patient_data = json.load(f)
                if not isinstance(patient_data, list):
                    patient_data = []
            except (json.JSONDecodeError, IOError):
                messagebox.showerror("错误", "读取患者数据失败")
        
        # 填充数据到表格
        for record in patient_data:
            # 提取所需字段，如果不存在则使用空字符串
            diagnosis_id = record.get('diagnosis_id', '')
            diagnosis_time = record.get('diagnosis_time', '')
            patient_name = record.get('patient_name', '')
            gender = record.get('gender', '')
            age = record.get('age', '')
            address = record.get('address', '')
            
            # 插入行
            tree.insert('', tk.END, values=(diagnosis_id, diagnosis_time, patient_name, gender, age, address))
        
        # 放置表格
        tree.pack(fill=tk.BOTH, expand=True)
        
        # 添加关闭按钮
        btn_frame = ttk.Frame(info_window)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="关闭", command=info_window.destroy).pack()
        
        # 窗口居中
        info_window.transient(self.root)
        info_window.grab_set()  # 模态窗口
        self.root.wait_window(info_window)
    
    def new_diagnosis(self):
        # 新建诊断
        if messagebox.askyesno("确认", "是否新建诊断？"):
            # 提示用户是否要使用新的诊断ID或使用现有ID（用于更新）
            if messagebox.askyesno("诊断ID", "是否使用新的诊断ID？选择'否'将保留当前ID（用于更新现有记录）。"):
                # 生成新ID
                new_id = self.generate_diagnosis_id()
            else:
                # 保留当前ID
                new_id = self.diagnosis_id_var.get()
                
            self.current_diagnosis = {
                'diagnosis_id': new_id,
                'diagnosis_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'patient_name': '',
                'gender': '男',
                'age': '',
                'address': '',
                'main_symptoms': [],
                'other_symptoms': '',
                'diagnosis': '',
                'evidence': '',
                'doctor': '',
                'selected_categories': []
            }
            
            # 重置界面
            self.diagnosis_id_var.set(self.current_diagnosis['diagnosis_id'])
            self.diagnosis_time_var.set(self.current_diagnosis['diagnosis_time'])
            self.patient_name_var.set('')
            self.gender_var.set('男')
            self.age_var.set('')
            self.address_var.set('')
            self.main_symptoms_var.set('')
            self.other_symptoms_text.delete(1.0, tk.END)
            self.diagnosis_var.set('')
            self.evidence_var.set('')
            self.doctor_var.set('')
            
            # 重置症状选择
            self.symptom_vars = {}
            if hasattr(self, 'category_listbox'):
                self.category_listbox.selection_clear(0, tk.END)
                self.update_symptoms_list()
    
    def open_diagnosis(self):
        # 打开诊断记录
        messagebox.showinfo("提示", "此功能待实现")
    
    def save_diagnosis(self):
        # 保存诊断记录
        # 更新当前诊断数据
        self.current_diagnosis.update({
            'patient_name': self.patient_name_var.get(),
            'gender': self.gender_var.get(),
            'age': self.age_var.get(),
            'address': self.address_var.get(),
            'other_symptoms': self.other_symptoms_text.get(1.0, tk.END).strip(),
            'diagnosis': self.diagnosis_var.get(),
            'evidence': self.evidence_var.get(),
            'doctor': self.doctor_var.get()
        })
        
        # 保存到患者数据JSON文件
        patient_data_file = os.path.join(os.path.dirname(__file__), 'patient_data.json')
        
        # 读取现有数据
        patient_data = []
        if os.path.exists(patient_data_file):
            try:
                with open(patient_data_file, 'r', encoding='utf-8') as f:
                    patient_data = json.load(f)
                if not isinstance(patient_data, list):
                    patient_data = []
            except (json.JSONDecodeError, IOError):
                patient_data = []
        
        # 检查是否存在相同ID的患者记录（用于更新）
        diagnosis_id = self.current_diagnosis['diagnosis_id']
        updated = False
        for i, record in enumerate(patient_data):
            if record.get('diagnosis_id') == diagnosis_id:
                # 更新现有记录
                patient_data[i] = self.current_diagnosis
                updated = True
                break
        
        # 如果没有找到相同ID的记录，则添加新记录
        if not updated:
            patient_data.append(self.current_diagnosis)
        
        # 保存数据
        try:
            with open(patient_data_file, 'w', encoding='utf-8') as f:
                json.dump(patient_data, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("成功", f"诊断记录已{'更新' if updated else '保存'}到患者数据表")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")
    
    def close_diagnosis(self):
        # 关闭当前诊断
        if messagebox.askyesno("确认", "是否关闭当前诊断？未保存的数据将丢失。"):
            self.new_diagnosis()
    
    def print_diagnosis(self):
        # 打印诊断记录
        messagebox.showinfo("提示", "此功能待实现")

if __name__ == "__main__":
    root = tk.Tk()
    app = TCMDiagnosisSystem(root)
    root.mainloop()