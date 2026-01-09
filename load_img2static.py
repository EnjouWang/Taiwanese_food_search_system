import json
import shutil
import os
from pathlib import Path
from tqdm import tqdm

# ================= 設定 =================
JSON_FILE = Path("labeling_data/dataset_vlm_sampled.json")
TARGET_DIR = Path("BIR_final_project/food_search/static/dataset_images")

# 確保目標資料夾存在
TARGET_DIR.mkdir(parents=True, exist_ok=True)

def process_images():
    if not JSON_FILE.exists():
        print(f"錯誤: 找不到 {JSON_FILE}")
        return

    with open(JSON_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"準備處理 {len(data)} 張圖片...")
    print(f"來源: raw_data -> 目標: {TARGET_DIR}")

    success_count = 0
    fail_count = 0

    for item in tqdm(data, desc="複製圖片中"):
        src_path = Path(item['original_path'])
        
        # 這裡要注意: item['image_path'] 可能是 "static/dataset_images/dish_00001.jpg"
        # 我們只需要最後的檔名 "dish_00001.jpg"
        filename = Path(item['image_path']).name 
        dst_path = TARGET_DIR / filename
        
        try:
            if src_path.exists():
                # 使用 copy2 保留檔案 metadata (如時間戳)
                shutil.copy2(src_path, dst_path)
                success_count += 1
            else:
                print(f"\n[Error] 原始圖片遺失: {src_path}")
                fail_count += 1
        except Exception as e:
            print(f"\n[Error] 複製失敗: {e}")
            fail_count += 1

    print(f"\n處理完成！")
    print(f"成功: {success_count} 張")
    print(f"失敗: {fail_count} 張")
    print(f"圖片已儲存至: {TARGET_DIR}")

if __name__ == "__main__":
    process_images()