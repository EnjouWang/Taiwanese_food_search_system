import os
import json
import shutil
from pathlib import Path
from PIL import Image
from tqdm import tqdm  # 進度條顯示，若無請 pip install tqdm

# ================= 設定區 =================
# 原始資料結構: raw_data/{標題}/0.jpg
RAW_IMAGE_DIR = Path("raw_data")         

# 處理後的圖片存放位置 (配合 Django static 結構)
OUTPUT_DIR = Path("static/dataset_images") 

# 描述檔: {"標題": "描述"}
DESC_FILE = Path("description.json")      

# 最終輸出的 metadata JSON
METADATA_FILE = Path("dataset_metadata.json") 

# 確保輸出資料夾存在
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def load_descriptions(desc_path):
    """
    讀取描述檔。
    格式預期為: {"牛肉麵": "這是一碗...", "臭豆腐": "炸得酥脆..."}
    """
    if not desc_path.exists():
        print(f"警告: 找不到描述檔 {desc_path}，將使用預設描述。")
        return {}
    
    with open(desc_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def process_images():
    # 1. 載入描述對照表
    descriptions = load_descriptions(DESC_FILE)
    metadata_list = []
    
    # 支援的圖片格式
    image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.bmp'}
    
    print(f"開始掃描 {RAW_IMAGE_DIR} 資料夾...")
    
    # 取得所有第一層子資料夾 (這些資料夾名稱即為「標題」)
    # 排序是為了讓處理順序固定
    category_dirs = sorted([d for d in RAW_IMAGE_DIR.iterdir() if d.is_dir()])
    
    image_id_counter = 0

    # 外層迴圈：遍歷每一個類別 (例如：raw_data/牛肉麵)
    for category_dir in tqdm(category_dirs, desc="classes"):
        category_title = category_dir.name  # 取得資料夾名稱作為標題 (例如 "牛肉麵")
        
        # 從 JSON 中查找對應描述，若找不到則給予預設值
        desc_text = descriptions.get(category_title, f"This is an image about {category_title}.")
        
        # 內層迴圈：遍歷該類別下的所有圖片 (0.jpg, 1.jpg...)
        images_in_category = [f for f in category_dir.glob('*') if f.suffix.lower() in image_extensions]
        
        if not images_in_category:
            continue # 如果該資料夾是空的，跳過

        for file_path in images_in_category:
            try:
                # --- 圖片處理 ---
                with Image.open(file_path) as img:
                    img = img.convert('RGB') # 轉為 RGB
                    
                    # 重新命名: dish_{id}.jpg
                    new_filename = f"dish_{image_id_counter:05d}.jpg"
                    save_path = OUTPUT_DIR / new_filename
                    
                    # 調整大小 (維持比例，長邊最大 800px，節省空間並統一格式)
                    img.thumbnail((800, 800)) 
                    img.save(save_path, "JPEG", quality=85)

                # --- 建立 Metadata ---
                metadata_list.append({
                    "id": image_id_counter,
                    "title": category_title,      # 資料夾名稱 (Key)
                    "description": desc_text,     # 來自 json 的描述 (Value)
                    "file_path": str(save_path),  # 新的圖片路徑
                    "original_path": str(file_path) # 紀錄原始路徑備查
                })

                image_id_counter += 1

            except Exception as e:
                print(f"處理圖片失敗: {file_path}, 錯誤: {e}")

    # 2. 儲存結果
    with open(METADATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(metadata_list, f, ensure_ascii=False, indent=4)

    print(f"\n處理完成！")
    print(f"共處理 {len(category_dirs)} 個類別，生成 {len(metadata_list)} 張圖片。")
    print(f"圖片儲存於: {OUTPUT_DIR}")
    print(f"Metadata 儲存於: {METADATA_FILE}")

if __name__ == "__main__":
    process_images()