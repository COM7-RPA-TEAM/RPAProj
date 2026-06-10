import os
import pandas as pd

class ExcelReader:
    """
    คลาสสำหรับสกัดและจัดเตรียมข้อมูลจากไฟล์ Excel สำหรับบอท RPA
    """
    @staticmethod
    def read_data(file_path, required_columns=None):
        """
        อ่านข้อมูลจากไฟล์ Excel และส่งคืนค่าเป็น List ของ Dictionary ที่พร้อมใช้งาน
        """
        print(f"📂 กำลังอ่านไฟล์ข้อมูล: {file_path}")
        
        if required_columns is None:
            required_columns = ['VendorAccount', 'ItemNumber', 'Quantity', 'UnitPrice']
            
        try:
            if not os.path.exists(file_path):
                print(f"❌ ไม่พบไฟล์: {file_path}")
                return []
                
            # โหลดข้อมูลและแปลงคอลัมน์ที่เป็นรหัสให้อ่านเป็น String (เพื่อรักษารูปแบบและป้องกันเลขศูนย์หาย)
            df = pd.read_excel(file_path, dtype={
                'VendorAccount': str,
                'ItemNumber': str
            })
            
            # ตรวจสอบคอลัมน์ที่จำเป็น
            missing_cols = [col for col in required_columns if col not in df.columns]
            if missing_cols:
                print(f"❌ โครงสร้างไฟล์ไม่ถูกต้อง ขาดคอลัมน์: {missing_cols}")
                return []
                
            # แปลงคอลัมน์ตัวเลขให้เป็นชนิดข้อมูลที่ถูกต้อง
            if 'Quantity' in df.columns:
                df['Quantity'] = pd.to_numeric(df['Quantity'], errors='coerce').fillna(0).astype(int)
            if 'UnitPrice' in df.columns:
                df['UnitPrice'] = pd.to_numeric(df['UnitPrice'], errors='coerce').fillna(0.0)

            # คลีนช่องว่างหัวท้ายข้อความ — เฉพาะคอลัมน์ string ที่มีอยู่จริงในไฟล์
            # (รองรับไฟล์หลายรูปแบบ เช่น PO, Invoice โดยไม่บังคับว่าต้องมีคอลัมน์ใดคอลัมน์หนึ่ง)
            for col in ['VendorAccount', 'ItemNumber']:
                if col in df.columns:
                    df[col] = df[col].astype(str).str.strip()

            records = df.to_dict('records')
            print(f"✅ อ่านข้อมูลสำเร็จ! พบข้อมูลทั้งหมด {len(records)} รายการ\n")
            return records
            
        except Exception as e:
            print(f"❌ พบปัญหาในการอ่านไฟล์ Excel: {e}")
            return []
