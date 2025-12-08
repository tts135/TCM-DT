import sys
import os


# 处理PyInstaller打包后的路径
base_dir = ''
data_dir = ''
if hasattr(sys, '_MEIPASS'):
    # 打包后的临时目录
    base_dir = sys._MEIPASS
    # 检查数据文件是否在_internal子目录下
    if os.path.exists(os.path.join(base_dir, '_internal', 'data')):
        data_dir = os.path.join(base_dir, '_internal', 'data')
    else:
        data_dir = os.path.join(base_dir, 'data')
else:
    # 开发环境目录
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = os.path.join(base_dir, 'data')

# Add current directory to Python path
sys.path.append(base_dir)

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import datetime
import json
# 导入证素分析模块
from tools.tcm_element_analysis import get_analyzer

class TCMDiagnosisSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("中医（辅助）诊疗系统")
        self.root.geometry("1500x800")  # 增加宽度以容纳患者列表
        self.root.resizable(True, True)
        
        # 设置窗口图标，避免libpng警告
        try:
            # 尝试设置一个简单的图标，如果失败则忽略
            self.root.iconbitmap(default='')
        except:
            pass
        
        # 设置中文字体支持
        self.setup_fonts()
        
        # 预加载SD_Diagram.json数据到内存
        self.sd_diagram_data = None
        self.symptom_name_to_code = {}
        self.load_sd_diagram_data()
        
        # 当前诊断数据
        self.current_diagnosis = {
            'diagnosis_id': self.generate_diagnosis_id(),
            'diagnosis_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'patient_name': '',
            'gender': '男',
            'age': '',
            'address': '',
            'main_symptoms': [],
            'diagnosis': '',
            'evidence': '',
            'doctor': '',
            'certified_element_measurement': [],  # 存储证素计量数据
            # 'selected_categories': [],  # 存储已选择的症状分类 - 移到类属性中
            # 新增的基本资料字段
            'is_urate_lowering_drug': '',
            'urate_lowering_drug_type': '',
            'has_gout_attack': '',
            'is_gout_medication': '',
            'gout_medication_type': '',
            'comorbidity_none': '',
            'comorbidity_hyperlipidemia': '',
            'comorbidity_diabetes': '',
            'comorbidity_obesity': '',
            'comorbidity_hypertension': '',
            'comorbidity_hyperthyroidism': '',
            'comorbidity_hypothyroidism': '',
            'comorbidity_other': '',
            'symptoms_description': '',
            'organized_symptoms': ''
        }
        
        # 加载症状数据
        self.symptom_data = self.load_symptom_config()
        
        # 初始化证素分析器
        self.element_analyzer = get_analyzer()
        
        # 初始化证素分析器
        self.element_analyzer = get_analyzer()
        
        # 初始化已选择的症状分类集合
        self.selected_categories = set()
        
        # 创建界面
        self.create_menu()
        self.create_toolbar()
        self.create_main_frame()
        # 创建状态栏
        self.create_status_bar()
        
    def setup_fonts(self):
        # 设置字体配置
        self.font_family = ('SimHei', 'WenQuanYi Micro Hei', 'Heiti TC')
        
    def generate_diagnosis_id(self):
        # 生成序列号格式的诊断编号（001, 002, 003...）
        patient_data_file = os.path.join(data_dir, 'patient_data.json')
        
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
        
        # 证素辨证计算表格菜单 - 作为主菜单项
        menubar.add_command(label="证素辨证计算表格", command=self.show_syndrome_analysis_table)
        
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
        
        btn_delete = ttk.Button(toolbar, text="Delete", command=self.delete_diagnosis)
        btn_delete.pack(side=tk.LEFT, padx=2)
        
        btn_export = ttk.Button(toolbar, text="Export", command=self.export_patient_data)
        btn_export.pack(side=tk.LEFT, padx=2)
        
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
        
        # 最左侧患者列表区域
        self.patients_list_frame = ttk.LabelFrame(main_frame, text="患者列表", padding="5 5 5 5")
        self.patients_list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=5, pady=5, ipadx=5, ipady=5)
        
        # 创建患者列表和滚动条
        # 创建垂直滚动条
        self.patients_scrollbar = ttk.Scrollbar(self.patients_list_frame, orient="vertical")
        self.patients_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 创建患者列表并关联滚动条
        self.patients_listbox = tk.Listbox(self.patients_list_frame, width=20, height=30, font=(self.font_family[0], 10),
                                         yscrollcommand=self.patients_scrollbar.set)
        self.patients_listbox.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        self.patients_scrollbar.config(command=self.patients_listbox.yview)
        self.patients_listbox.bind('<<ListboxSelect>>', self.on_patient_select)
        
        # 加载患者列表
        self.load_patients_list()
        
        # 中间患者信息区域
        center_frame = ttk.LabelFrame(main_frame, text="患者信息", padding="5 5 5 5")
        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 诊断信息 - 简化为一行，去掉诊断时间和地址
        ttk.Label(center_frame, text="诊断号").grid(row=0, column=0, sticky=tk.W, padx=5, pady=2)
        self.diagnosis_id_var = tk.StringVar(value=self.current_diagnosis['diagnosis_id'])
        ttk.Entry(center_frame, textvariable=self.diagnosis_id_var, width=15).grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="姓名").grid(row=0, column=2, sticky=tk.W, padx=5, pady=2)
        self.patient_name_var = tk.StringVar()
        ttk.Entry(center_frame, textvariable=self.patient_name_var, width=15).grid(row=0, column=3, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="性别").grid(row=0, column=4, sticky=tk.W, padx=5, pady=2)
        self.gender_var = tk.StringVar(value="男")
        gender_combo = ttk.Combobox(center_frame, textvariable=self.gender_var, values=["男", "女"], width=5)
        gender_combo.grid(row=0, column=5, sticky=tk.W, padx=5, pady=2)
        gender_combo.current(0)
        
        ttk.Label(center_frame, text="年龄").grid(row=0, column=6, sticky=tk.W, padx=5, pady=2)
        self.age_var = tk.StringVar()
        ttk.Entry(center_frame, textvariable=self.age_var, width=5).grid(row=0, column=7, sticky=tk.W, padx=5, pady=2)
        
        # 就诊时间
        ttk.Label(center_frame, text="就诊时间").grid(row=1, column=0, sticky=tk.W, padx=5, pady=2)
        self.diagnosis_time_var = tk.StringVar()
        # 默认显示当前时间
        from datetime import datetime
        current_time = datetime.now().strftime("%Y.%m.%d.%H")
        self.diagnosis_time_var.set(current_time)
        ttk.Entry(center_frame, textvariable=self.diagnosis_time_var, width=15).grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
        
        # 新增的基本资料字段
        ttk.Label(center_frame, text="是否服用降尿酸药物").grid(row=3, column=0, sticky=tk.W, padx=5, pady=2)
        self.is_urate_lowering_drug_var = tk.StringVar()
        ttk.Combobox(center_frame, textvariable=self.is_urate_lowering_drug_var, values=["0", "1", "2", "-100"], width=5).grid(row=3, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="服用哪种降尿酸药物").grid(row=3, column=2, sticky=tk.W, padx=5, pady=2)
        self.urate_lowering_drug_type_var = tk.StringVar()
        ttk.Entry(center_frame, textvariable=self.urate_lowering_drug_type_var, width=15).grid(row=3, column=3, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="是否发作痛风").grid(row=3, column=4, sticky=tk.W, padx=5, pady=2)
        self.has_gout_attack_var = tk.StringVar()
        ttk.Combobox(center_frame, textvariable=self.has_gout_attack_var, values=["0", "1", "2", "-100"], width=5).grid(row=3, column=5, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="是否服用药物").grid(row=4, column=0, sticky=tk.W, padx=5, pady=2)
        self.is_gout_medication_var = tk.StringVar()
        ttk.Combobox(center_frame, textvariable=self.is_gout_medication_var, values=["0", "1", "2", "-100"], width=5).grid(row=4, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="服用哪种治疗痛风药物").grid(row=4, column=2, sticky=tk.W, padx=5, pady=2)
        self.gout_medication_type_var = tk.StringVar()
        ttk.Entry(center_frame, textvariable=self.gout_medication_type_var, width=15).grid(row=4, column=3, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="合并疾病(无)").grid(row=4, column=4, sticky=tk.W, padx=5, pady=2)
        self.comorbidity_none_var = tk.StringVar()
        ttk.Combobox(center_frame, textvariable=self.comorbidity_none_var, values=["0", "1", "-100"], width=5).grid(row=4, column=5, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="合并疾病(高脂血症)").grid(row=5, column=0, sticky=tk.W, padx=5, pady=2)
        self.comorbidity_hyperlipidemia_var = tk.StringVar()
        ttk.Combobox(center_frame, textvariable=self.comorbidity_hyperlipidemia_var, values=["0", "1", "-100"], width=5).grid(row=5, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="合并疾病(糖尿病)").grid(row=5, column=2, sticky=tk.W, padx=5, pady=2)
        self.comorbidity_diabetes_var = tk.StringVar()
        ttk.Combobox(center_frame, textvariable=self.comorbidity_diabetes_var, values=["0", "1", "-100"], width=5).grid(row=5, column=3, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="合并疾病(肥胖)").grid(row=5, column=4, sticky=tk.W, padx=5, pady=2)
        self.comorbidity_obesity_var = tk.StringVar()
        ttk.Combobox(center_frame, textvariable=self.comorbidity_obesity_var, values=["0", "1", "-100"], width=5).grid(row=5, column=5, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="合并疾病(高血压)").grid(row=6, column=0, sticky=tk.W, padx=5, pady=2)
        self.comorbidity_hypertension_var = tk.StringVar()
        ttk.Combobox(center_frame, textvariable=self.comorbidity_hypertension_var, values=["0", "1", "-100"], width=5).grid(row=6, column=1, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="合并疾病(甲亢)").grid(row=6, column=2, sticky=tk.W, padx=5, pady=2)
        self.comorbidity_hyperthyroidism_var = tk.StringVar()
        ttk.Combobox(center_frame, textvariable=self.comorbidity_hyperthyroidism_var, values=["0", "1", "-100"], width=5).grid(row=6, column=3, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="合并疾病(甲减)").grid(row=6, column=4, sticky=tk.W, padx=5, pady=2)
        self.comorbidity_hypothyroidism_var = tk.StringVar()
        ttk.Combobox(center_frame, textvariable=self.comorbidity_hypothyroidism_var, values=["0", "1", "-100"], width=5).grid(row=6, column=5, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="其他疾病").grid(row=7, column=0, sticky=tk.W, padx=5, pady=2)
        self.comorbidity_other_var = tk.StringVar()
        ttk.Entry(center_frame, textvariable=self.comorbidity_other_var, width=20).grid(row=7, column=1, columnspan=2, sticky=tk.W, padx=5, pady=2)
        
        ttk.Label(center_frame, text="症状描述").grid(row=8, column=0, sticky=tk.NW, padx=5, pady=2)
        self.symptoms_description_var = tk.StringVar()
        self.symptoms_description_text = scrolledtext.ScrolledText(center_frame, width=60, height=4, wrap=tk.WORD)
        self.symptoms_description_text.grid(row=8, column=1, columnspan=5, sticky=tk.W+tk.E+tk.N+tk.S, padx=5, pady=2)
        
        ttk.Label(center_frame, text="整理后症状").grid(row=9, column=0, sticky=tk.W, padx=5, pady=2)
        self.organized_symptoms_var = tk.StringVar()
        self.organized_symptoms_entry = ttk.Entry(center_frame, textvariable=self.organized_symptoms_var, width=60)
        self.organized_symptoms_entry.grid(row=9, column=1, columnspan=5, sticky=tk.W+tk.E, padx=5, pady=2)
        
        # 症状显示
        ttk.Label(center_frame, text="症状显示").grid(row=10, column=0, sticky=tk.W, padx=5, pady=5)
        self.symptom_type_var = tk.StringVar(value="main")
        ttk.Radiobutton(center_frame, text="主症", variable=self.symptom_type_var, value="main", command=self.update_symptom_display).grid(row=10, column=1, sticky=tk.W, padx=5, pady=2)
        
        # 主症显示 - 扩大显示区域，改为可滚动文本框
        ttk.Label(center_frame, text="主症").grid(row=11, column=0, sticky=tk.NW, padx=5, pady=2)
        self.main_symptoms_text = scrolledtext.ScrolledText(center_frame, width=60, height=8, wrap=tk.WORD)
        self.main_symptoms_text.grid(row=11, column=1, columnspan=5, sticky=tk.W+tk.E+tk.N+tk.S, padx=5, pady=2)
        

        
        # 临床诊断
        ttk.Label(center_frame, text="临床诊断").grid(row=13, column=0, sticky=tk.W, padx=5, pady=2)
        self.diagnosis_var = tk.StringVar()
        ttk.Entry(center_frame, textvariable=self.diagnosis_var, width=60).grid(row=13, column=1, columnspan=5, sticky=tk.W+tk.E, padx=5, pady=2)
        
        # 诊断证素
        ttk.Label(center_frame, text="诊断证素").grid(row=14, column=0, sticky=tk.W, padx=5, pady=2)
        self.evidence_var = tk.StringVar()
        ttk.Entry(center_frame, textvariable=self.evidence_var, width=60).grid(row=14, column=1, columnspan=5, sticky=tk.W+tk.E, padx=5, pady=2)
        
        # 证素计量提示
        ttk.Label(center_frame, text="证素计量提示").grid(row=15, column=0, sticky=tk.NW, padx=5, pady=2)
        self.evidence_metric_text = scrolledtext.ScrolledText(center_frame, width=60, height=5, wrap=tk.WORD)
        self.evidence_metric_text.grid(row=15, column=1, columnspan=5, sticky=tk.W+tk.E+tk.N+tk.S, padx=5, pady=2)
        
        # 医生信息
        ttk.Label(center_frame, text="医生").grid(row=16, column=0, sticky=tk.W, padx=5, pady=2)
        self.doctor_var = tk.StringVar()
        ttk.Entry(center_frame, textvariable=self.doctor_var, width=20).grid(row=16, column=1, sticky=tk.W, padx=5, pady=2)
        
        # 设置列权重，使输入框可以随窗口大小调整
        for i in range(6):
            center_frame.columnconfigure(i, weight=1)
        for i in range(17):
            center_frame.rowconfigure(i, weight=1)
        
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
        
        # 证素信息面板（红色框区域）
        self.elements_container = ttk.Frame(self.paned_window)
        self.paned_window.add(self.elements_container, weight=2)  # 证素列权重稍小
        
        ttk.Label(self.elements_container, text="证素信息", font=(self.font_family[0], 10, 'bold')).pack(anchor=tk.W, padx=5, pady=2)
        self.elements_text = scrolledtext.ScrolledText(self.elements_container, width=30, height=20, wrap=tk.WORD)
        self.elements_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=2)
        
        # 填充症状分类和症状
        self.populate_symptom_categories()
        self.populate_symptoms()
    
    def load_symptom_config(self):
        # 直接从SD_Diagram.json加载症状数据，不再使用symptom_config.json
        diagram_path = os.path.join(data_dir, 'SD_Diagram.json')
        try:
            with open(diagram_path, 'r', encoding='utf-8') as f:
                diagram_data = json.load(f)
                
                # 构建症状分类数据结构
                symptom_config = {"症状分类": {}}
                
                # 遍历每个category
                for category in diagram_data:
                    category_name = category["category_name"]
                    # 构建带编号的症状列表: 编号+空格+症状名称
                    symptoms_list = [f"{symptom['code']} {symptom['name']}" for symptom in category["symptoms"]]
                    symptom_config["症状分类"][category_name] = symptoms_list
                
                return symptom_config
        except Exception as e:
            messagebox.showerror("错误", f"加载症状数据失败: {str(e)}")
            # 返回完整的默认配置作为备用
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
        
        # 创建全选复选框
        self.category_select_all_var = tk.BooleanVar()
        self.category_select_all_chk = ttk.Checkbutton(self.symptom_categories_frame, text="全选分类", 
                                                      variable=self.category_select_all_var,
                                                      command=self.on_category_select_all)
        self.category_select_all_chk.pack(anchor=tk.W, padx=5, pady=5)
        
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
    
    def on_category_select_all(self):
        # 根据复选框的状态执行全选或取消全选操作
        select_all = self.category_select_all_var.get()
        
        if select_all:
            # 全选所有分类
            self.category_listbox.select_set(0, tk.END)
        else:
            # 取消选择所有分类
            self.category_listbox.select_clear(0, tk.END)
        
        # 更新症状列表
        self.update_symptoms_list()
    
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
        
        # 获取选中的分类（用于显示，而不是直接保存到selected_categories）
        # selected_categories现在由on_symptom_select方法动态更新，基于实际选择的症状
        selected_indices = self.category_listbox.curselection()
        display_categories = [self.category_listbox.get(i) for i in selected_indices]
        
        # 从symptom_data中获取症状分类配置
        symptom_config = self.symptom_data.get("症状分类", {})
        
        # 收集当前要显示的所有症状
        current_symptoms = []
        if not display_categories:
            # 如果没有选择分类，显示所有症状
            ttk.Label(self.symptoms_checkbox_frame, text="所有症状", font=(self.font_family[0], 10, 'bold')).pack(anchor=tk.W, padx=5, pady=5)
            

            
            # 按分类组织显示所有症状
            for category in sorted(symptom_config.keys()):
                symptoms = symptom_config[category]
                current_symptoms.extend(symptoms)
                
                # 显示分类名称
                ttk.Label(self.symptoms_checkbox_frame, text=f"{category}:", font=(self.font_family[0], 9, 'italic')).pack(anchor=tk.W, padx=10, pady=3)
                
                if symptoms:
                    for symptom in symptoms:
                        # 动态创建或获取症状变量
                        if symptom not in self.symptom_vars:
                            self.symptom_vars[symptom] = tk.BooleanVar()
                            # 检查症状是否应该被选中
                            symptom_parts = symptom.split(' ', 1)
                            symptom_code = symptom_parts[0] if len(symptom_parts) > 1 else ''
                            if symptom_code and symptom_code in self.current_diagnosis['main_symptoms']:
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
            ttk.Label(self.symptoms_checkbox_frame, text=f"当前选中分类: {', '.join(display_categories)}", font=(self.font_family[0], 10, 'bold')).pack(anchor=tk.W, padx=5, pady=5)
            

            
            # 为每个选中的分类创建症状复选框
            for category in display_categories:
                if category in symptom_config:
                    symptoms = symptom_config[category]
                    current_symptoms.extend(symptoms)
                    
                    # 显示分类名称
                    ttk.Label(self.symptoms_checkbox_frame, text=f"{category}:", font=(self.font_family[0], 9, 'italic')).pack(anchor=tk.W, padx=10, pady=3)
                    
                    if symptoms:
                        for symptom in symptoms:
                            # 动态创建或获取症状变量
                            if symptom not in self.symptom_vars:
                                self.symptom_vars[symptom] = tk.BooleanVar()
                                # 检查症状是否应该被选中
                                symptom_parts = symptom.split(' ', 1)
                                symptom_code = symptom_parts[0] if len(symptom_parts) > 1 else ''
                                if symptom_code and symptom_code in self.current_diagnosis['main_symptoms']:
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
    

    
    def _update_selected_categories(self):
        """更新选中的症状分类"""
        # 清空当前选中的分类
        self.selected_categories.clear()
        
        symptom_config = self.symptom_data.get("症状分类", {})
        
        # 遍历所有主症，查找它们所属的分类
        for symptom_code in self.current_diagnosis['main_symptoms']:
            # 遍历所有症状查找对应的分类
            for category, symptoms in symptom_config.items():
                for symptom in symptoms:
                    symptom_parts = symptom.split(' ', 1)
                    if len(symptom_parts) > 1 and symptom_parts[0] == symptom_code:
                        if category not in self.selected_categories:
                            self.selected_categories.add(category)
                        break
                else:
                    continue  # 未找到症状，继续下一个分类
                break  # 已找到症状和分类，跳出循环
    
    def update_symptom_checkboxes(self):
        """更新右侧UI中症状复选框的勾选状态，使其与当前主症匹配"""
        if hasattr(self, 'symptom_vars') and self.symptom_vars:
            main_symptom_codes = set(self.current_diagnosis.get('main_symptoms', []))
            
            for symptom, var in self.symptom_vars.items():
                symptom_parts = symptom.split(' ', 1)
                symptom_code = symptom_parts[0] if len(symptom_parts) > 1 else ''
                
                if symptom_code and symptom_code in main_symptom_codes:
                    var.set(True)
                else:
                    # 只在症状代码不在主症列表中时才取消勾选
                    # 这样可以避免意外取消用户手动勾选的症状
                    if var.get() and symptom_code:
                        var.set(False)
        
        print(f"已更新症状复选框状态，主症数量: {len(self.current_diagnosis.get('main_symptoms', []))}")
    
    def on_symptom_select(self, symptom, var):
        # 当选择症状时更新主症显示
        # 从带编号的症状文本中提取实际症状名称（去掉code编号）
        symptom_parts = symptom.split(' ', 1)  # 只分割第一个空格
        symptom_code = symptom_parts[0] if len(symptom_parts) > 1 else ''
        actual_symptom = symptom_parts[1] if len(symptom_parts) > 1 else symptom
        
        # 确保symptom_code是四位数字
        if not symptom_code or not symptom_code.isdigit() or len(symptom_code) != 4:
            print(f"警告: 症状 '{symptom}' 没有有效的四位编号")
            return
        
        if var.get():
            # 添加到主症 - 使用四位编号而不是症状名称
            if symptom_code not in self.current_diagnosis['main_symptoms']:
                self.current_diagnosis['main_symptoms'].append(symptom_code)
            
            # 查找并添加该症状所属的分类到selected_categories
            self._update_selected_categories_for_symptom(symptom)
            
            # 显示该症状的原始relatedSyndromes数据
            self.display_related_syndromes(symptom_code, actual_symptom)
        else:
            # 从主症中移除 - 使用四位编号
            if symptom_code in self.current_diagnosis['main_symptoms']:
                self.current_diagnosis['main_symptoms'].remove(symptom_code)
            
            # 检查是否需要从selected_categories中移除相应的分类
            self._cleanup_unused_categories()
            
            # 只在没有任何主症时才清空证素信息显示
            if not self.current_diagnosis['main_symptoms']:
                self.elements_text.delete(1.0, tk.END)
                self.elements_text.insert(tk.END, "请选择症状以查看原始证素数据")
            else:
                # 如果还有其他主症，保持证素信息显示
                pass
        
        # 更新症状显示
        self.update_symptom_display()
        
        # 当用户修改主症时，重新计算证素
        self.analyze_elements()
    
    def _update_selected_categories_for_symptom(self, symptom):
        """查找症状所属的分类并添加到selected_categories"""
        symptom_config = self.symptom_data.get("症状分类", {})
        
        # 从症状文本中提取四位数字代码
        symptom_parts = symptom.split(' ', 1)
        symptom_code = symptom_parts[0] if len(symptom_parts) > 1 else ''
        
        # 确保symptom_code是四位数字
        if not symptom_code or not symptom_code.isdigit() or len(symptom_code) != 4:
            print(f"警告: 症状 '{symptom}' 没有有效的四位编号")
            return
        
        # 查找该症状所属的分类
        for category_name, symptoms in symptom_config.items():
            if symptom in symptoms:
                # 将症状代码添加到selected_categories中，而不是分类名称
                if symptom_code not in self.current_diagnosis['selected_categories']:
                    self.current_diagnosis['selected_categories'].append(symptom_code)
                break
    
    def _cleanup_unused_categories(self):
        """清理不再使用的症状代码（即没有选中的症状代码）"""
        symptom_config = self.symptom_data.get("症状分类", {})
        used_symptom_codes = set()
        
        # 找出所有被选中症状的代码
        for symptom_text in self.symptom_vars:
            if self.symptom_vars[symptom_text].get():
                # 从症状文本中提取四位数字代码
                symptom_parts = symptom_text.split(' ', 1)
                symptom_code = symptom_parts[0] if len(symptom_parts) > 1 else ''
                
                # 确保symptom_code是四位数字
                if symptom_code and symptom_code.isdigit() and len(symptom_code) == 4:
                    used_symptom_codes.add(symptom_code)
        
        # 更新selected_categories只保留有选中症状的代码
        self.current_diagnosis['selected_categories'] = list(used_symptom_codes)
        
        # 更新显示
        self.update_symptom_display()
    
    # new_diagnosis方法已在前面定义，这里省略
    
    def load_sd_diagram_data(self):
        """预加载SD_Diagram.json数据到内存"""
        try:
            diagram_path = os.path.join(os.path.dirname(__file__), 'data', 'SD_Diagram.json')
            with open(diagram_path, 'r', encoding='utf-8') as f:
                self.sd_diagram_data = json.load(f)
            
            # 创建症状名称到代码和代码到症状名称的映射字典
            for category_data in self.sd_diagram_data:
                symptoms = category_data.get('symptoms', [])
                for symptom_data in symptoms:
                    symptom_name = symptom_data.get('name', '')
                    symptom_code = symptom_data.get('code', '')
                    if symptom_name and symptom_code:
                        self.symptom_name_to_code[symptom_name] = symptom_code
                        if not hasattr(self, 'symptom_code_to_name'):
                            self.symptom_code_to_name = {}
                        self.symptom_code_to_name[symptom_code] = symptom_name
            
            print(f"SD_Diagram.json数据预加载完成，共{len(self.symptom_name_to_code)}个症状名称映射和{len(self.symptom_code_to_name)}个症状代码映射")
        except Exception as e:
            print(f"预加载SD_Diagram.json数据出错: {str(e)}")
    
    def update_symptom_display(self):
        # 获取整理后症状（不再合并到主症中）
        organized_symptoms = self.organized_symptoms_var.get().strip()
        
        # 主症只显示选中的症状（基于四位编号的症状）
        # 将四位编号转换为对应的症状名称
        symptom_names = []
        
        # 先检查患者记录中是否已经包含带名称的症状
        main_symptoms = self.current_diagnosis.get('main_symptoms', [])
        
        for symptom in main_symptoms:
            if isinstance(symptom, str):
                # 如果症状已经是带名称的格式（如"1907:脉细"），直接使用
                if ':' in symptom:
                    symptom_names.append(symptom)
                else:
                    # 否则查找症状名称
                    symptom_name = self.symptom_code_to_name.get(symptom, symptom) if hasattr(self, 'symptom_code_to_name') else symptom
                    symptom_names.append(f"{symptom}:{symptom_name}")
        
        main_symptoms_text = ", ".join(symptom_names)
        
        # 更新症状显示 - 使用新的文本框
        self.main_symptoms_text.delete(1.0, tk.END)
        self.main_symptoms_text.insert(tk.END, main_symptoms_text)
        
    
    def display_related_syndromes(self, symptom_code, symptom_name):
        # 清空之前的证素信息显示
        self.elements_text.delete(1.0, tk.END)
        
        try:
            # 使用预加载的SD_Diagram数据
            if not self.sd_diagram_data:
                self.load_sd_diagram_data()
            
            diagram_data = self.sd_diagram_data
            
            # 在症状数据中查找指定症状的relatedSyndromes
            related_syndromes = []
            
            # 遍历所有分类
            for category_data in diagram_data:
                symptoms = category_data.get('symptoms', [])
                
                # 遍历该分类下的所有症状
                for symptom_data in symptoms:
                    # 匹配症状名称或代码
                    if symptom_data.get('name') == symptom_name or symptom_data.get('code') == symptom_code:
                        related_syndromes = symptom_data.get('relatedSyndromes', [])
                        break
                
                if related_syndromes:
                    break
            
            # 显示症状信息和证素数据
            self.elements_text.insert(tk.END, f"症状：{symptom_name}\n\n")
            self.elements_text.insert(tk.END, "原始证素数据：\n")
            
            if related_syndromes:
                for syndrome in related_syndromes:
                    self.elements_text.insert(tk.END, f"{syndrome}\n")
            else:
                self.elements_text.insert(tk.END, "未找到相关证素数据")
                
        except Exception as e:
            self.elements_text.insert(tk.END, f"加载证素数据出错：{str(e)}")
            
    def analyze_elements(self):
        """分析当前选中的症状对应的证素"""
        # 优先使用current_diagnosis中存储的main_symptoms（四位代码列表）
        main_symptoms = self.current_diagnosis.get('main_symptoms', [])
        
        # 确保所有症状代码都是字符串格式
        main_symptoms = [str(code) for code in main_symptoms]
        
        # 如果current_diagnosis中没有症状，则尝试从界面获取
        if not main_symptoms:
            # 获取整理后症状
            organized_symptoms = self.organized_symptoms_var.get().strip()
            
            # 如果没有整理后症状，则尝试从主症文本框获取
            if not organized_symptoms:
                # 从主症文本框获取四位编号
                main_symptoms_text = self.main_symptoms_text.get(1.0, tk.END).strip()
                if not main_symptoms_text:
                    print("没有主症，无法进行分析")
                    self.evidence_var.set("")
                    self.evidence_metric_text.delete(1.0, tk.END)
                    return
                
                # 解析主症文本，提取症状代码
                main_symptoms = []
                print(f"主症文本内容: '{main_symptoms_text}'")
                
                # 处理逗号分隔的症状列表
                symptom_items = main_symptoms_text.split(', ')
                for symptom_item in symptom_items:
                    symptom_item = symptom_item.strip()
                    print(f"处理症状项: '{symptom_item}'")
                    if symptom_item:
                        # 从"症状名称:代码"格式中提取代码
                        if ':' in symptom_item:
                            parts = symptom_item.rsplit(':', 1)  # 从右边分割，避免症状名称中的冒号干扰
                            print(f"分割结果: {parts}")
                            if len(parts) >= 2:
                                symptom_code = parts[1].strip()
                                if symptom_code.isdigit() and len(symptom_code) == 4:
                                    main_symptoms.append(symptom_code)
                                    print(f"添加主症代码: {symptom_code}")
                                else:
                                    print(f"警告: 症状 '{symptom_item}' 没有有效的四位编号")
                        else:
                            # 如果没有冒号，尝试直接使用四位数字代码
                            if symptom_item.isdigit() and len(symptom_item) == 4:
                                main_symptoms.append(symptom_item)
                                print(f"添加主症代码: {symptom_item}")
                            else:
                                print(f"警告: 症状 '{symptom_item}' 没有有效的四位编号")
            else:
                # 从整理后症状中提取四位编号
                import re
                # 查找所有四位数字编号
                code_pattern = r'(\d{4})'
                codes = re.findall(code_pattern, organized_symptoms)
                
                # 使用四位编号作为症状标识
                if codes:
                    main_symptoms = codes
                else:
                    # 如果没有找到四位编号，尝试从症状名称映射到代码
                    print("警告: 整理后症状中没有找到四位编号，尝试从症状名称映射到代码")
                    # 这里可以添加从症状名称映射到代码的逻辑
                    # 目前暂时返回空，因为没有有效的代码
                    main_symptoms = []
        

        
        # 如果没有症状，则返回
        if not main_symptoms:
            print("没有症状，无法进行分析")
            self.evidence_var.set("")
            self.evidence_metric_text.delete(1.0, tk.END)
            return
        
        # 检查是否有缓存的分析结果
        cache_key = ",".join(sorted(main_symptoms))
        if hasattr(self, 'analysis_cache') and cache_key in self.analysis_cache:
            print(f"使用缓存的证素分析结果: {main_symptoms}")
            analysis_result = self.analysis_cache[cache_key]
            # 直接更新UI
            self._update_elements_display(analysis_result)
        else:
            print(f"开始分析症状: {main_symptoms}")
            # 显示加载状态
            self.evidence_var.set("正在分析证素，请稍候...")
            self.evidence_metric_text.delete(1.0, tk.END)
            self.evidence_metric_text.insert(tk.END, "正在分析证素...")
            
            # 使用后台线程进行证素分析
            import threading
            def analyze_in_thread():
                try:
                    # 使用证素分析器进行分析
                    analysis_result = self.element_analyzer.analyze_patient_symptoms(main_symptoms)
                    
                    # 缓存分析结果
                    if not hasattr(self, 'analysis_cache'):
                        self.analysis_cache = {}
                    self.analysis_cache[cache_key] = analysis_result
                    
                    # 在主线程中更新UI
                    self.root.after(0, lambda: self._update_elements_display(analysis_result))
                except Exception as e:
                    error_msg = f"分析症状时出错: {str(e)}"
                    print(error_msg)
                    # 在主线程中显示错误
                    self.root.after(0, lambda: self.evidence_var.set(f"分析错误: {str(e)}"))
                    self.root.after(0, lambda: self.evidence_metric_text.delete(1.0, tk.END))
            
            # 启动线程
            analysis_thread = threading.Thread(target=analyze_in_thread)
            analysis_thread.daemon = True  # 设置为守护线程
            analysis_thread.start()
    
    def _update_elements_display(self, analysis_result):
        """在主线程中更新证素分析结果的显示"""
        # 提取分析结果中的数据
        element_scores = analysis_result.get('element_scores', {})
        symptom_details = analysis_result.get('symptom_details', {})
        
        print(f"显示分析结果，证素数量: {len(element_scores)}, 症状详情数量: {len(symptom_details)}")
        
        # 获取诊断证素
        diagnosis_elements = self.element_analyzer.get_diagnosis_elements(analysis_result)
        print(f"诊断证素: {diagnosis_elements}")
        
        # 即使没有找到足够的证素信息，也要显示可用的证素
        if not diagnosis_elements:
            # 获取所有证素名称（按权值降序）
            all_elements = []
            for code, info in analysis_result['element_scores'].items():
                all_elements.append(info['name'])
            if all_elements:
                diagnosis_elements = all_elements[0]  # 至少显示权值最高的证素
        
        self.evidence_var.set(diagnosis_elements)
        
        # 获取证素计量提示文本
        metric_text = self.element_analyzer.get_evidence_metric_text(analysis_result)
        
        # 即使没有足够的证素信息，也要显示所有可用的证素
        if metric_text == "未找到足够的证素信息进行诊断分析。" and analysis_result['element_scores']:
            # 生成自定义的证素计量文本
            elements_list = []
            for code, info in analysis_result['element_scores'].items():
                elements_list.append(f"{info['name']} = {info['total_weight']}")
            metric_text = "，".join(elements_list)
        
        self.evidence_metric_text.delete(1.0, tk.END)
        self.evidence_metric_text.insert(tk.END, metric_text)
        
        print(f"分析完成，诊断证素: {diagnosis_elements}")
    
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
        info_window.geometry("1200x600")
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
        
        # 创建表格 - 增加新字段
        columns = (
            "诊断号", "诊断时间", "姓名", "性别", "年龄", "地址",
            "是否服用降尿酸药物", "服用哪种降尿酸药物", "是否发作痛风", "是否服用药物", 
            "服用哪种治疗痛风药物", "合并疾病(无)", "合并疾病(高脂血症)", "合并疾病(糖尿病)", 
            "合并疾病(肥胖)", "合并疾病(高血压)", "合并疾病(甲亢)", "合并疾病(甲减)", 
            "合并疾病(其他)", "症状描述", "整理症状"
        )
        
        tree = ttk.Treeview(frame, columns=columns,
                           show="headings", yscrollcommand=v_scrollbar.set,
                           xscrollcommand=h_scrollbar.set)
        
        # 设置列宽和标题
        tree.column("诊断号", width=100, anchor="center")
        tree.column("诊断时间", width=150, anchor="center")
        tree.column("姓名", width=100, anchor="center")
        tree.column("性别", width=50, anchor="center")
        tree.column("年龄", width=50, anchor="center")
        tree.column("地址", width=200, anchor="center")
        tree.column("是否服用降尿酸药物", width=80, anchor="center")
        tree.column("服用哪种降尿酸药物", width=120, anchor="center")
        tree.column("是否发作痛风", width=80, anchor="center")
        tree.column("是否服用药物", width=80, anchor="center")
        tree.column("服用哪种治疗痛风药物", width=120, anchor="center")
        tree.column("合并疾病(无)", width=80, anchor="center")
        tree.column("合并疾病(高脂血症)", width=80, anchor="center")
        tree.column("合并疾病(糖尿病)", width=80, anchor="center")
        tree.column("合并疾病(肥胖)", width=80, anchor="center")
        tree.column("合并疾病(高血压)", width=80, anchor="center")
        tree.column("合并疾病(甲亢)", width=80, anchor="center")
        tree.column("合并疾病(甲减)", width=80, anchor="center")
        tree.column("合并疾病(其他)", width=120, anchor="center")
        tree.column("症状描述", width=150, anchor="center")
        tree.column("整理症状", width=150, anchor="center")
        
        # 设置列标题
        for col in columns:
            tree.heading(col, text=col)
        
        # 绑定滚动条
        v_scrollbar.config(command=tree.yview)
        h_scrollbar.config(command=tree.xview)
        
        # 读取患者数据
        patient_data_file = os.path.join(data_dir, 'patient_data.json')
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
            # 提取所有字段，如果不存在则使用空字符串
            values = (
                record.get('diagnosis_id', ''),
                record.get('diagnosis_time', ''),
                record.get('patient_name', ''),
                record.get('gender', ''),
                record.get('age', ''),
                record.get('address', ''),
                record.get('is_urate_lowering_drug', ''),
                record.get('urate_lowering_drug_type', ''),
                record.get('has_gout_attack', ''),
                record.get('is_gout_medication', ''),
                record.get('gout_medication_type', ''),
                record.get('comorbidity_none', ''),
                record.get('comorbidity_hyperlipidemia', ''),
                record.get('comorbidity_diabetes', ''),
                record.get('comorbidity_obesity', ''),
                record.get('comorbidity_hypertension', ''),
                record.get('comorbidity_hyperthyroidism', ''),
                record.get('comorbidity_hypothyroidism', ''),
                record.get('comorbidity_other', ''),
                record.get('symptoms_description', ''),
                record.get('organized_symptoms', '')
            )
            # 插入行
            tree.insert('', tk.END, values=values)
        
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
    
    def create_status_bar(self):
        # 创建底部状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        
        status_frame = ttk.Frame(self.root, relief=tk.SUNKEN, padding=(5, 2))
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        status_label = ttk.Label(status_frame, textvariable=self.status_var, anchor=tk.W)
        status_label.pack(fill=tk.X)
    
    def update_status(self, message, timeout=3000):
        # 更新状态栏消息，并在指定时间后恢复
        self.status_var.set(message)
        self.root.after(timeout, lambda: self.status_var.set("就绪"))
    
    def load_patients_list(self):
        # 加载患者列表到左侧列表框
        self.patients_listbox.delete(0, tk.END)
        
        patient_data_file = os.path.join(os.path.dirname(__file__), 'data', 'patient_data.json')
        if os.path.exists(patient_data_file):
            try:
                with open(patient_data_file, 'r', encoding='utf-8') as f:
                    patient_data = json.load(f)
                if not isinstance(patient_data, list):
                    patient_data = []
                
                # 按诊断时间倒序排序（最新的在前）
                patient_data.sort(key=lambda x: x.get('diagnosis_time', ''), reverse=True)
                
                # 存储完整的患者数据，方便后续加载
                self.patient_records = {}
                
                for record in patient_data:
                    diagnosis_id = record.get('diagnosis_id', '')
                    patient_name = record.get('patient_name', '未知')
                    display_text = f"[{diagnosis_id}]{patient_name}"
                    self.patients_listbox.insert(tk.END, display_text)
                    self.patient_records[display_text] = record
                
                # 更新患者列表框架标题，显示总数
                total_count = len(patient_data)
                self.patients_list_frame.config(text=f"患者列表 ({total_count})")
            except Exception as e:
                self.update_status(f"加载患者列表失败: {str(e)}")
                # 发生错误时，显示默认标题
                self.patients_list_frame.config(text="患者列表 (加载失败)")
    
    def on_patient_select(self, event):
        # 当用户从列表中选择患者时加载对应数据
        selected_indices = self.patients_listbox.curselection()
        if not selected_indices:
            return
        
        selected_index = selected_indices[0]
        selected_text = self.patients_listbox.get(selected_index)
        
        # 获取对应的患者记录
        if selected_text in self.patient_records:
            record = self.patient_records[selected_text]
            
            # 加载患者数据到界面
            self.current_diagnosis = record.copy()
            
            # 更新界面显示
            self.diagnosis_id_var.set(record.get('diagnosis_id', ''))
            self.patient_name_var.set(record.get('patient_name', ''))
            self.gender_var.set(record.get('gender', '男'))
            self.age_var.set(record.get('age', ''))
            self.diagnosis_time_var.set(record.get('diagnosis_time', ''))  # 加载就诊时间
            
            # 加载新增的基本资料字段
            self.is_urate_lowering_drug_var.set(record.get('is_urate_lowering_drug', ''))
            self.urate_lowering_drug_type_var.set(record.get('urate_lowering_drug_type', ''))
            self.has_gout_attack_var.set(record.get('has_gout_attack', ''))
            self.is_gout_medication_var.set(record.get('is_gout_medication', ''))
            self.gout_medication_type_var.set(record.get('gout_medication_type', ''))
            self.comorbidity_none_var.set(record.get('comorbidity_none', ''))
            self.comorbidity_hyperlipidemia_var.set(record.get('comorbidity_hyperlipidemia', ''))
            self.comorbidity_diabetes_var.set(record.get('comorbidity_diabetes', ''))
            self.comorbidity_obesity_var.set(record.get('comorbidity_obesity', ''))
            self.comorbidity_hypertension_var.set(record.get('comorbidity_hypertension', ''))
            self.comorbidity_hyperthyroidism_var.set(record.get('comorbidity_hyperthyroidism', ''))
            self.comorbidity_hypothyroidism_var.set(record.get('comorbidity_hypothyroidism', ''))
            self.comorbidity_other_var.set(record.get('comorbidity_other', ''))
            
            # 更新症状描述文本框
            self.symptoms_description_text.delete(1.0, tk.END)
            self.symptoms_description_text.insert(tk.END, record.get('symptoms_description', ''))
            
            self.organized_symptoms_var.set(record.get('organized_symptoms', ''))
            
            # 更新主症文本框
            self.main_symptoms_text.delete(1.0, tk.END)
            self.main_symptoms_text.insert(tk.END, ', '.join(record.get('main_symptoms', [])))
            
            self.diagnosis_var.set(record.get('diagnosis', ''))
            self.evidence_var.set(record.get('evidence', ''))
            
            # 加载证素计量提示
            self.evidence_metric_text.delete(1.0, tk.END)
            
            # 检查是否存在certified_element_measurement字段
            certified_measurements = record.get('certified_element_measurement', [])
            if certified_measurements:
                # 直接使用certified_element_measurement中的数据
                metric_text = ""
                for measurement in certified_measurements:
                    metric_text += f"{measurement},"
                self.evidence_metric_text.insert(tk.END, metric_text)
                
                # 只在真正加载患者记录时显示预计算数据提示
                print(f"加载患者 {self.current_diagnosis['patient_name']} 完成，使用预计算的证素数据")
            elif 'evidence_metric' in record and record['evidence_metric']:
                self.evidence_metric_text.insert(tk.END, record['evidence_metric'])
            
            # 保存当前患者的证素数据，避免重新计算
            self.current_diagnosis['certified_element_measurement'] = certified_measurements
            self.current_diagnosis['evidence'] = record.get('evidence', '')
            
            self.doctor_var.set(record.get('doctor', ''))
            
            # 构建主症代码映射，用于快速匹配
            main_symptoms = record.get('main_symptoms', [])
            main_symptom_codes = set()
            for ms in main_symptoms:
                # 提取主症代码（支持"代码:症状"格式）
                if ':' in ms:
                    code = ms.split(':', 1)[0].strip()
                    main_symptom_codes.add(code)
                else:
                    # 处理可能的其他格式
                    main_symptom_codes.add(ms)
            
            # 初始化current_diagnosis['main_symptoms']为提取的四位代码列表
            self.current_diagnosis['main_symptoms'] = list(main_symptom_codes)
            
            # 初始化症状选择状态
            if not hasattr(self, 'symptom_vars'):
                self.symptom_vars = {}
            
            # 更新UI中已有的症状复选框状态
            self.update_symptom_checkboxes()
            
            # 如果还没有加载症状列表，等待一下再更新
            if not hasattr(self, 'current_category_symptoms') or not self.current_category_symptoms:
                # 延迟更新，确保症状列表已经加载完成
                self.root.after(100, self.update_symptom_checkboxes)
            
            # 只更新当前显示的症状状态，不遍历所有1200多个症状
            # 直接调用update_symptoms_list，在其中处理症状状态的初始化和更新
            self.update_symptoms_list()
            
            # 如果有certified_element_measurement数据，直接使用其中的证素
            if certified_measurements:
                # 从certified_element_measurement中提取证素信息
                established_elements = []  # 合格的证素（带[成立]标记）
                all_elements = []  # 所有证素及其权重
                
                for measurement in certified_measurements:
                    if '=' in measurement:
                        parts = measurement.split('=')
                        element_name = parts[0].strip()
                        weight_part = parts[1].strip()
                        
                        # 检查是否带有[成立]标记
                        has_established = False
                        if '[' in weight_part:
                            has_established = '成立' in weight_part
                            # 提取纯权重值
                            weight = int(weight_part.split('[')[0].strip())
                        else:
                            weight = int(weight_part)
                        
                        # 提取纯证素名称（去除[成立]标记）
                        if '[' in element_name:
                            pure_name = element_name.split('[')[0].strip()
                        else:
                            pure_name = element_name
                        
                        if has_established:
                            established_elements.append(pure_name)
                        all_elements.append((pure_name, weight))
                
                # 选择要显示的证素
                element_names = []
                if established_elements:
                    # 如果有合格的证素，只显示这些
                    element_names = established_elements
                elif all_elements:
                    # 如果没有合格的证素，选择权重最高的
                    # 按权重降序排序
                    all_elements.sort(key=lambda x: x[1], reverse=True)
                    # 选择权重最高的证素
                    element_names = [all_elements[0][0]]
                
                # 设置诊断证素
                if element_names:
                    self.evidence_var.set(",".join(element_names))
                
                self.update_status(f"已加载患者: {record.get('patient_name', '未知')}")
            else:
                # 没有certified_element_measurement数据，触发证素分析
                self.analyze_elements()
                self.update_status(f"已加载患者: {record.get('patient_name', '未知')}")
    
    def save_diagnosis(self):
        # 保存诊断记录
        # 直接使用current_diagnosis中的主症列表，确保与UI选择一致
        main_symptoms = self.current_diagnosis.get('main_symptoms', [])
        
        # 直接使用主症作为selected_categories
        selected_categories = main_symptoms.copy()
        
        # 更新当前诊断数据
        self.current_diagnosis.update({
            'patient_name': self.patient_name_var.get(),
            'gender': self.gender_var.get(),
            'age': self.age_var.get(),
            'diagnosis_time': self.diagnosis_time_var.get(),  # 添加就诊时间保存
            'main_symptoms': main_symptoms,  # 使用从文本框获取的症状列表
            'selected_categories': selected_categories,  # 更新selected_categories
            'diagnosis': self.diagnosis_var.get(),
            'evidence': self.evidence_var.get(),
            'evidence_metric': self.evidence_metric_text.get(1.0, tk.END).strip(),  # 添加证素计量提示的保存
            'doctor': self.doctor_var.get(),
            # 新增的基本资料字段
            'is_urate_lowering_drug': self.is_urate_lowering_drug_var.get(),
            'urate_lowering_drug_type': self.urate_lowering_drug_type_var.get(),
            'has_gout_attack': self.has_gout_attack_var.get(),
            'is_gout_medication': self.is_gout_medication_var.get(),
            'gout_medication_type': self.gout_medication_type_var.get(),
            'comorbidity_none': self.comorbidity_none_var.get(),
            'comorbidity_hyperlipidemia': self.comorbidity_hyperlipidemia_var.get(),
            'comorbidity_diabetes': self.comorbidity_diabetes_var.get(),
            'comorbidity_obesity': self.comorbidity_obesity_var.get(),
            'comorbidity_hypertension': self.comorbidity_hypertension_var.get(),
            'comorbidity_hyperthyroidism': self.comorbidity_hyperthyroidism_var.get(),
            'comorbidity_hypothyroidism': self.comorbidity_hypothyroidism_var.get(),
            'comorbidity_other': self.comorbidity_other_var.get(),
            'symptoms_description': self.symptoms_description_text.get(1.0, tk.END).strip(),
            'organized_symptoms': self.organized_symptoms_var.get()
        })
        
        # 保存到患者数据JSON文件
        patient_data_file = os.path.join(os.path.dirname(__file__), 'data', 'patient_data.json')
        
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
            
            # 更新状态栏提示，而不是使用消息框
            self.update_status(f"保存成功")
            
            # 重新加载患者列表
            self.load_patients_list()
            
        except Exception as e:
            # 错误信息仍显示在状态栏
            self.update_status(f"保存失败: {str(e)}", timeout=5000)
    
    def export_patient_data(self):
        # 导出患者数据为CSV格式
        # 创建一个对话框让用户选择导出哪个时间的数据
        export_window = tk.Toplevel(self.root)
        export_window.title("导出患者数据")
        export_window.geometry("350x350")
        export_window.resizable(False, False)
        
        # 居中显示
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - 175
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - 150
        export_window.geometry(f"350x350+{x}+{y}")
        
        # 读取患者数据
        patient_data_file = os.path.join(os.path.dirname(__file__), 'data', 'patient_data.json')
        try:
            with open(patient_data_file, 'r', encoding='utf-8') as f:
                patient_data = json.load(f)
        except Exception as e:
            self.update_status(f"读取患者数据失败: {str(e)}")
            export_window.destroy()
            return
        
        # 提取所有唯一的诊断时间
        all_times = set()
        for record in patient_data:
            diagnosis_time = record.get('diagnosis_time')
            if diagnosis_time:
                all_times.add(diagnosis_time)
        
        # 按小时分组
        hour_groups = sorted(list(all_times))
        
        # 按天分组
        day_groups = set()
        for time in all_times:
            if '.' in time:  # 格式为YYYY.MM.DD.HH
                day = time.rsplit('.', 1)[0]  # 获取YYYY.MM.DD部分
                day_groups.add(day)
        day_groups = sorted(list(day_groups))
        
        # 创建选项
        tk.Label(export_window, text="请选择导出的数据时间:", pady=10).pack()
        
        time_var = tk.StringVar(value="all")
        
        tk.Radiobutton(export_window, text="所有数据", variable=time_var, value="all").pack(anchor=tk.W, padx=20)
        
        if hour_groups:
            tk.Label(export_window, text="按小时选择:", padx=20, pady=5).pack(anchor=tk.W)
            for hour in hour_groups:
                tk.Radiobutton(export_window, text=f"{hour}时导入的数据", variable=time_var, value=hour).pack(anchor=tk.W, padx=40)
        
        if day_groups:
            tk.Label(export_window, text="按天选择:", padx=20, pady=5).pack(anchor=tk.W)
            for day in day_groups:
                tk.Radiobutton(export_window, text=f"{day}日导入的数据", variable=time_var, value=day).pack(anchor=tk.W, padx=40)
        
        def on_export():
            selected_time = time_var.get()
            export_window.destroy()
            
            try:
                # 使用已读取的患者数据
                if not isinstance(patient_data, list):
                    self.update_status("患者数据格式错误")
                    return
                
                # 根据选择过滤数据
                if selected_time in hour_groups:
                    # 使用diagnosis_time字段过滤（按小时）
                    filtered_data = [record for record in patient_data if record.get('diagnosis_time') == selected_time]
                elif selected_time in day_groups:
                    # 使用diagnosis_time字段过滤（按天）
                    filtered_data = [record for record in patient_data if record.get('diagnosis_time', '').startswith(selected_time)]
                else:
                    # 导出所有数据
                    filtered_data = patient_data
                
                # 创建CSV文件
                import csv
                
                # 让用户选择保存位置
                from tkinter import filedialog
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".csv",
                    filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                    title="导出患者数据"
                )
                
                if not file_path:
                    self.update_status("导出已取消")
                    return
                
                # 解析证素数据，获取所有证素名称
                all_elements = set()
                for record in filtered_data:
                    certified_elements = record.get('certified_element_measurement', [])
                    for element in certified_elements:
                        # 解析证素名称，格式如"阳虚=190 [成立]"
                        if "=" in element:
                            element_name = element.split("=")[0]
                            all_elements.add(element_name)
                
                # 转换为列表并排序
                elements_list = sorted(list(all_elements))
                
                # 写入CSV文件
                with open(file_path, 'w', newline='', encoding='utf-8-sig') as csvfile:
                    # 表头：id + 所有证素名称
                    fieldnames = ['id'] + elements_list
                    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                    
                    writer.writeheader()
                    
                    # 写入数据行
                    for idx, record in enumerate(filtered_data, 1):
                        # 创建数据字典，使用真实的diagnosis_id
                        row_data = {'id': record.get('diagnosis_id', '')}
                        
                        # 解析当前记录的证素数据
                        certified_elements = record.get('certified_element_measurement', [])
                        element_values = {}
                        
                        for element in certified_elements:
                            if "=" in element:
                                parts = element.split("=")
                                element_name = parts[0]
                                # 提取数值部分，格式如"190 [成立]"
                                value_part = parts[1]
                                if " " in value_part:
                                    value = value_part.split()[0]
                                    element_values[element_name] = value
                                else:
                                    element_values[element_name] = value_part
                        
                        # 填充所有证素的值
                        for element_name in elements_list:
                            row_data[element_name] = element_values.get(element_name, "")
                        
                        writer.writerow(row_data)
                
                self.update_status(f"成功导出{len(filtered_data)}条患者数据")
            except Exception as e:
                self.update_status(f"导出失败: {str(e)}")
        
        # 导出按钮
        tk.Button(export_window, text="导出", command=on_export, pady=5).pack(pady=20)
    
    def delete_diagnosis(self):
        # 删除患者记录
        # 检查是否有选中的患者
        selected_index = self.patients_listbox.curselection()
        if not selected_index:
            self.update_status("请先选择要删除的患者")
            return
        
        # 获取选中的患者记录
        selected_text = self.patients_listbox.get(selected_index)
        selected_record = self.patient_records.get(selected_text)
        
        if not selected_record:
            self.update_status("未找到选中的患者记录")
            return
        
        # 弹出确认对话框
        diagnosis_id = selected_record.get('diagnosis_id')
        patient_name = selected_record.get('patient_name', '未知')
        if messagebox.askyesno("确认删除", f"确定要删除患者 [{diagnosis_id}]{patient_name} 的诊断记录吗？"):
            # 读取现有患者数据
            patient_data_file = os.path.join(os.path.dirname(__file__), 'data', 'patient_data.json')
            patient_data = []
            if os.path.exists(patient_data_file):
                try:
                    with open(patient_data_file, 'r', encoding='utf-8') as f:
                        patient_data = json.load(f)
                    if not isinstance(patient_data, list):
                        patient_data = []
                except (json.JSONDecodeError, IOError):
                    patient_data = []
            
            # 删除对应的患者记录
            new_patient_data = [record for record in patient_data if record.get('diagnosis_id') != diagnosis_id]
            
            # 保存更新后的数据
            try:
                with open(patient_data_file, 'w', encoding='utf-8') as f:
                    json.dump(new_patient_data, f, ensure_ascii=False, indent=2)
                
                # 关闭当前诊断
                self.new_diagnosis()
                
                # 重新加载患者列表
                self.load_patients_list()
                
                # 更新状态栏提示
                self.update_status(f"删除患者 [{diagnosis_id}]{patient_name} 成功")
                
            except Exception as e:
                self.update_status(f"删除失败: {str(e)}", timeout=5000)
    
    def new_diagnosis(self):
        # 新建诊断
        # 不再显示确认对话框，直接创建新诊断
        
        # 提示用户是否要使用新的诊断ID或使用现有ID（用于更新）
        # 这里也不再显示对话框，直接使用新ID
        new_id = self.generate_diagnosis_id()
            
        self.current_diagnosis = {
            'diagnosis_id': new_id,
            'diagnosis_time': datetime.datetime.now().strftime("%Y.%m.%d.%H"),
            'patient_name': '',
            'gender': '男',
            'age': '',
            'address': '',
            'main_symptoms': [],
            'diagnosis': '',
            'evidence': '',
            'evidence_metric': '',  # 添加证素计量提示字段
            'doctor': '',
            'selected_categories': [],
            # 新增的基本资料字段
            'is_urate_lowering_drug': '',
            'urate_lowering_drug_type': '',
            'has_gout_attack': '',
            'is_gout_medication': '',
            'gout_medication_type': '',
            'comorbidity_none': '',
            'comorbidity_hyperlipidemia': '',
            'comorbidity_diabetes': '',
            'comorbidity_obesity': '',
            'comorbidity_hypertension': '',
            'comorbidity_hyperthyroidism': '',
            'comorbidity_hypothyroidism': '',
            'comorbidity_other': '',
            'symptoms_description': '',
            'organized_symptoms': ''
        }
        
        # 重置界面
        self.diagnosis_id_var.set(self.current_diagnosis['diagnosis_id'])
        self.patient_name_var.set('')
        self.gender_var.set('男')
        self.age_var.set('')
        self.diagnosis_time_var.set(self.current_diagnosis['diagnosis_time'])
        
        # 重置新增的基本资料字段
        self.is_urate_lowering_drug_var.set('')
        self.urate_lowering_drug_type_var.set('')
        self.has_gout_attack_var.set('')
        self.is_gout_medication_var.set('')
        self.gout_medication_type_var.set('')
        self.comorbidity_none_var.set('')
        self.comorbidity_hyperlipidemia_var.set('')
        self.comorbidity_diabetes_var.set('')
        self.comorbidity_obesity_var.set('')
        self.comorbidity_hypertension_var.set('')
        self.comorbidity_hyperthyroidism_var.set('')
        self.comorbidity_hypothyroidism_var.set('')
        self.comorbidity_other_var.set('')
        
        # 重置症状描述文本框
        self.symptoms_description_text.delete(1.0, tk.END)
        self.organized_symptoms_var.set('')
        
        self.main_symptoms_text.delete(1.0, tk.END)  # 清空主症文本框
        self.diagnosis_var.set('')
        self.evidence_var.set('')
        self.evidence_metric_text.delete(1.0, tk.END)  # 清空证素计量提示文本框
        self.doctor_var.set('')
        
        # 重置症状选择
        self.symptom_vars = {}
        if hasattr(self, 'category_listbox'):
            self.category_listbox.selection_clear(0, tk.END)
            self.update_symptoms_list()
            
        # 更新状态栏提示
        self.update_status("已创建新诊断")
    
    def close_diagnosis(self):
        # 关闭当前诊断，直接调用new_diagnosis
        self.new_diagnosis()
    
    def close_diagnosis(self):
        # 关闭当前诊断
        if messagebox.askyesno("确认", "是否关闭当前诊断？未保存的数据将丢失。"):
            self.new_diagnosis()
    
    def print_diagnosis(self):
        # 打印诊断记录
        messagebox.showinfo("提示", "此功能待实现")
    
    def create_tooltip(self, widget, text):
        """为控件创建工具提示"""
        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            label = tk.Label(tooltip, text=text, background="lightyellow", 
                            relief=tk.SOLID, borderwidth=1, font=("Arial", 9))
            label.pack()
            widget.tooltip = tooltip

        def on_leave(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
                del widget.tooltip

        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
    
    def show_syndrome_analysis_table(self):
        # 显示证素辨证计算表格
        # 创建新窗口
        analysis_window = tk.Toplevel(self.root)
        analysis_window.title("证素辨证计算表格")
        analysis_window.geometry("1600x900")  # 增大窗口宽度以容纳更多内容
        analysis_window.minsize(1200, 700)  # 设置最小窗口大小
        analysis_window.resizable(True, True)
        
        # 创建主框架
        main_frame = ttk.Frame(analysis_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 标题
        title_label = ttk.Label(main_frame, text="证素辨证计算表格", font=(self.font_family[0], 16, 'bold'))
        title_label.pack(pady=10)
        
        # 创建表格框架 - 使用Canvas实现横向和纵向滚动
        table_frame = ttk.Frame(main_frame)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建Canvas和滚动条
        canvas = tk.Canvas(table_frame)
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=canvas.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=canvas.xview)
        
        canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # 创建可滚动的框架
        scrollable_frame = ttk.Frame(canvas)
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        
        # 布局Canvas和滚动条
        canvas.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")
        
        # 创建表格
        table = ttk.Frame(scrollable_frame)
        table.pack(fill=tk.BOTH, expand=True)
        
        # 表格标题
        headers = ["症状", "证素1", "证素2", "证素3", "证素4", "证素5", "证素6", "证素7", "证素8", "证素9", "证素10"]
        
        # 配置表格列宽
        table.columnconfigure(0, weight=0, minsize=80)  # 症状列固定宽度
        for i in range(1, len(headers)):
            table.columnconfigure(i, weight=1, minsize=100)  # 证素列可扩展
        
        # 添加表头
        for col, header in enumerate(headers):
            header_cell = ttk.Label(table, text=header, font=(self.font_family[0], 10, 'bold'), relief=tk.RIDGE, padding=5)
            header_cell.grid(row=0, column=col, sticky="nsew")
        
        # 获取当前患者症状
        current_symptoms = []
        if self.current_diagnosis['main_symptoms']:
            current_symptoms.extend(self.current_diagnosis['main_symptoms'])
        
        # 如果没有症状，显示模拟数据（使用症状代码）
        if not current_symptoms:
            current_symptoms = ["0640", "0631", "0919", "1013", "1821", "0116", "0211", "0326", "0419", "0512"]
        
        # 使用证素分析器分析症状
        try:
            analysis_result = self.element_analyzer.analyze_patient_symptoms(current_symptoms)
            element_scores = analysis_result.get('element_scores', {})
            
            # 获取前10个证素
            top_elements = sorted(element_scores.items(), key=lambda x: x[1].get('total_weight', 0), reverse=True)[:10]
            
            # 更新表头中的证素名称
            for i, (code, data) in enumerate(top_elements):
                element_name = data.get('name', code)
                if i < len(headers) - 1:  # 减去"症状"列
                    header_cell = ttk.Label(table, text=element_name, font=(self.font_family[0], 10, 'bold'), relief=tk.RIDGE, padding=5)
                    header_cell.grid(row=0, column=i+1, sticky="nsew")
        except Exception as e:
            print(f"分析症状失败: {str(e)}")
            top_elements = []
        
        # 添加症状行
        row_index = 1
        element_totals = {}  # 存储每个证素的总权值
        
        for symptom in current_symptoms[:20]:  # 限制显示前20个症状
            # 获取症状名称（如果是代码，则从symptom_map中获取名称）
            symptom_name = symptom
            symptom_full_name = symptom  # 用于工具提示的完整名称
            try:
                if hasattr(self.element_analyzer, 'symptom_map') and symptom in self.element_analyzer.symptom_map:
                    symptom_data = self.element_analyzer.symptom_map[symptom]
                    # 只显示症状代码，避免名称过长
                    symptom_name = f"{symptom}"
                    symptom_full_name = f"{symptom} - {symptom_data['name']}"
            except:
                # 如果获取失败，使用原始值
                pass
            
            # 添加症状名称，设置固定宽度，并添加工具提示
            symptom_cell = ttk.Label(table, text=symptom_name, relief=tk.RIDGE, padding=5, width=10)
            symptom_cell.grid(row=row_index, column=0, sticky="nsew")
            
            # 添加工具提示
            self.create_tooltip(symptom_cell, symptom_full_name)
            
            # 添加每个证素的权值
            for col_index in range(1, len(headers)):
                if col_index-1 < len(top_elements):
                    element_code, element_data = top_elements[col_index-1]
                    # 检查症状是否对当前证素有贡献
                    symptom_contributions = element_data.get('symptoms', [])
                    contribution = 0
                    
                    # 在症状贡献列表中查找当前症状
                    for item in symptom_contributions:
                        if isinstance(item, dict) and item.get('name') == symptom:
                            contribution = item.get('weight', 0)
                            break
                        elif isinstance(item, dict) and item.get('code') == symptom:
                            contribution = item.get('weight', 0)
                            break
                    
                    # 根据贡献值设置单元格样式
                    if contribution > 0:
                        cell = ttk.Label(table, text=str(contribution), relief=tk.RIDGE, padding=5, background="#ffcccc")  # 浅红色背景
                        # 累加证素总权值
                        if element_code not in element_totals:
                            element_totals[element_code] = 0
                        element_totals[element_code] += contribution
                    else:
                        cell = ttk.Label(table, text="0", relief=tk.RIDGE, padding=5)
                    
                    cell.grid(row=row_index, column=col_index, sticky="nsew")
                else:
                    # 如果没有足够的证素，添加空单元格
                    cell = ttk.Label(table, text="", relief=tk.RIDGE, padding=5)
                    cell.grid(row=row_index, column=col_index, sticky="nsew")
            
            row_index += 1
        
        # 添加总计行
        total_label = ttk.Label(table, text="总计", font=(self.font_family[0], 10, 'bold'), relief=tk.RIDGE, padding=5)
        total_label.grid(row=row_index, column=0, sticky="nsew")
        
        for col_index in range(1, len(headers)):
            if col_index-1 < len(top_elements):
                element_code, _ = top_elements[col_index-1]
                total = element_totals.get(element_code, 0)
                total_cell = ttk.Label(table, text=str(total), font=(self.font_family[0], 10, 'bold'), relief=tk.RIDGE, padding=5)
                total_cell.grid(row=row_index, column=col_index, sticky="nsew")
            else:
                cell = ttk.Label(table, text="", relief=tk.RIDGE, padding=5)
                cell.grid(row=row_index, column=col_index, sticky="nsew")
        
        # 添加判别行
        row_index += 1
        judgment_label = ttk.Label(table, text="判别", font=(self.font_family[0], 10, 'bold'), relief=tk.RIDGE, padding=5)
        judgment_label.grid(row=row_index, column=0, sticky="nsew")
        
        for col_index in range(1, len(headers)):
            if col_index-1 < len(top_elements):
                element_code, _ = top_elements[col_index-1]
                total = element_totals.get(element_code, 0)
                
                # 根据总权值判断证素等级
                if total < 14:
                    judgment = "不成立"
                elif 14 <= total < 20:
                    judgment = "Ⅰ级较轻"
                elif 20 <= total < 30:
                    judgment = "Ⅱ级明显"
                else:  # total >= 30
                    judgment = "Ⅲ级严重"
                
                judgment_cell = ttk.Label(table, text=judgment, font=(self.font_family[0], 10, 'bold'), relief=tk.RIDGE, padding=5)
                judgment_cell.grid(row=row_index, column=col_index, sticky="nsew")
            else:
                cell = ttk.Label(table, text="", relief=tk.RIDGE, padding=5)
                cell.grid(row=row_index, column=col_index, sticky="nsew")
        
        # 添加说明
        explanation_frame = ttk.Frame(main_frame)
        explanation_frame.pack(fill=tk.X, pady=10)
        
        explanation_text = """诊断标准说明：
        证素积分 < 14：不成立
        证素积分 14-20：Ⅰ级较轻
        证素积分 20-30：Ⅱ级明显
        证素积分 ≥ 30：Ⅲ级严重"""
        
        explanation_label = ttk.Label(explanation_frame, text=explanation_text, font=(self.font_family[0], 9))
        explanation_label.pack(anchor=tk.W)
        
        # 关闭按钮
        close_button = ttk.Button(main_frame, text="关闭", command=analysis_window.destroy)
        close_button.pack(pady=10)
        
        # 窗口居中
        analysis_window.transient(self.root)
        analysis_window.grab_set()

if __name__ == "__main__":
    root = tk.Tk()
    app = TCMDiagnosisSystem(root)
    root.mainloop()