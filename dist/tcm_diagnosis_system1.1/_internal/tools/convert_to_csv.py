import pandas as pd
import numpy as np
import csv

# 读取并解析症候证素表后.xlsx文件
def convert_to_csv(input_file, output_file):
    try:
        # 读取Excel文件
        df = pd.read_excel(input_file)
        
        if df.empty:
            print("输入文件为空")
            return
        
        # 定义基本信息字段映射（Excel列名 -> 输出CSV列名）
        basic_field_mapping = {
            '1、ID': 'ID',
            '2、年龄': '年龄',
            '3、姓名': '姓名',
            '4、性别': '性别',
            '5、是否服用降尿酸药物': '是否服用降尿酸药物',
            '6、服用哪种降尿酸药物': '服用哪种降尿酸药物',
            '7、是否发作痛风': '是否发作痛风',
            '8、是否服用药物': '是否服用药物',
            '9、服用哪种治疗痛风药物': '服用哪种治疗痛风药物',
            '10、合并疾病(无)': '合并疾病(无)',
            '10、合并疾病(高脂血症)': '合并疾病(高脂血症)',
            '10、合并疾病(糖尿病)': '合并疾病(糖尿病)',
            '10、合并疾病(肥胖)': '合并疾病(肥胖)',
            '10、合并疾病(高血压)': '合并疾病(高血压)',
            '10、合并疾病(甲亢)': '合并疾病(甲亢)',
            '10、合并疾病(甲减)': '合并疾病(甲减)',
            '10、合并疾病(其他疾病)': '合并疾病(其他疾病)',
            '症状描述': '症状描述',
            '整理后症状': '整理后症状'
        }
        
        # 定义基本信息字段顺序
        basic_fields = [
            "ID", "年龄", "姓名", "性别", "是否服用降尿酸药物", "服用哪种降尿酸药物", 
            "是否发作痛风", "是否服用药物", "服用哪种治疗痛风药物", "合并疾病(无)", 
            "合并疾病(高脂血症)", "合并疾病(糖尿病)", "合并疾病(肥胖)", "合并疾病(高血压)", 
            "合并疾病(甲亢)", "合并疾病(甲减)", "合并疾病(其他疾病)", "症状描述", "整理后症状"
        ]
        
        # 提取症状字段
        symptom_fields = []
        symptom_codes = set()  # 用于检查重复的症状代码
        
        # 遍历所有列名，找出症状字段
        for col in df.columns:
            if col in basic_field_mapping or col in ['序号', '提交答卷时间', '所用时间', '来源', '来源详情', '来自IP']:
                continue
            
            # 处理症状名称:代码格式
            if ":" in col:
                name_code = col.split(":")
                if len(name_code) == 2 and name_code[1].isdigit():
                    # 提取症状名称和代码
                    name = name_code[0].strip()
                    code = name_code[1].strip()
                    
                    # 检查是否已存在相同的代码
                    if code not in symptom_codes:
                        symptom_fields.append(col)
                        symptom_codes.add(code)
            elif col == "舌":
                symptom_fields.append("舌形态描述")
            elif col == "苔":
                symptom_fields.append("舌苔描述")
            elif col == "脉象":
                symptom_fields.append("脉象描述")
            elif col == "出虚汗或易出汗":
                symptom_fields.append("出虚汗或易出汗")
            elif col == "肢体拘急：1739":
                if "1739" not in symptom_codes:
                    symptom_fields.append("肢体拘急：1739")
                    symptom_codes.add("1739")
            elif col == "胀痛或窜痛:0501":
                if "0501" not in symptom_codes:
                    symptom_fields.append("胀痛或窜痛:0501")
                    symptom_codes.add("0501")
        
        # 合并所有字段
        all_fields = basic_fields + symptom_fields
        
        # 确保字段数量与数据行的元素数量一致
        print(f"基本信息字段数量: {len(basic_fields)}")
        print(f"症状字段数量: {len(symptom_fields)}")
        print(f"总字段数量: {len(all_fields)}")
        
        # 处理数据行
        data_rows = []
        
        for _, row in df.iterrows():
            # 跳过ID为空的行（可能是表头或空行）
            id_value = row.get('1、ID', np.nan)
            if pd.isna(id_value):
                continue
            
            # 处理基本信息字段
            basic_values = []
            for field in basic_fields:
                # 找到对应的Excel列名
                excel_col = None
                for k, v in basic_field_mapping.items():
                    if v == field:
                        excel_col = k
                        break
                
                if excel_col and excel_col in row:
                    value = row[excel_col]
                else:
                    value = np.nan
                
                # 转换为字符串，处理NaN值
                if pd.isna(value):
                    basic_values.append("-100")  # 使用-100表示缺失值
                else:
                    # 处理数字格式，去掉不必要的".0"
                    if isinstance(value, (int, float)) and value.is_integer():
                        basic_values.append(str(int(value)))
                    else:
                        basic_values.append(str(value))
            
            # 处理症状字段
            symptom_values = []
            for field in symptom_fields:
                # 处理特殊字段映射
                if field == "舌形态描述":
                    excel_col = "舌"
                elif field == "舌苔描述":
                    excel_col = "苔"
                elif field == "脉象描述":
                    excel_col = "脉象"
                else:
                    excel_col = field
                
                if excel_col in row:
                    value = row[excel_col]
                else:
                    value = np.nan
                
                # 转换为字符串，处理NaN值
                if pd.isna(value):
                    symptom_values.append("-100")  # 使用-100表示缺失值
                else:
                    # 处理数字格式，去掉不必要的".0"
                    if isinstance(value, (int, float)) and value.is_integer():
                        symptom_values.append(str(int(value)))
                    else:
                        symptom_values.append(str(value))
            
            # 合并基本信息和症状
            full_row = basic_values + symptom_values
            data_rows.append(full_row)
        
        # 写入CSV文件
        with open(output_file, 'w', newline='', encoding='utf-8-sig') as csvfile:
            writer = csv.writer(csvfile)
            
            # 写入表头
            writer.writerow(all_fields)
            
            # 写入数据行
            for row in data_rows:
                writer.writerow(row)
        
        print(f"CSV文件已成功保存到 {output_file}")
        print(f"共处理了 {len(data_rows)} 行数据")
        
        # 显示前5行数据作为预览
        print("\n前5行数据预览：")
        for i, row in enumerate(data_rows[:5], 1):
            print(f"行 {i}: {row[:10]}...")  # 只显示前10个字段
            
    except Exception as e:
        print(f"转换失败: {e}")
        import traceback
        traceback.print_exc()

# 主函数
def main():
    input_file = "data\症候证素表后.xlsx"
    output_file = "data\症候证素表数据.csv"
    
    print("正在将症候证素表后.xlsx转换为CSV格式...")
    convert_to_csv(input_file, output_file)
    print("转换完成！")

if __name__ == "__main__":
    main()
