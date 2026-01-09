"""
將 dataset_vlm_sampled.json 依照 models.py 定義的結構匯入到 Django 的資料庫中。
"""
import os
import json
import django
from pathlib import Path

# ================= 設定區 =================
# 設定 Django 環境，讓腳本可以操作 Database
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'BIR_final_project.settings')
django.setup()

from food_search.models import Dish

METADATA_FILE = Path("labeling_data/dataset_vlm_sampled.json")

def import_metadata():
    if not METADATA_FILE.exists():
        print("找不到 metadata 檔案！")
        return

    with open(METADATA_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    print(f"開始匯入 {len(data)} 筆資料...")
    
    # 使用 bulk_create 一次性寫入，效率較高
    dishes_to_create = []
    
    # 先清空舊資料 (避免重複匯入 ID 衝突)
    Dish.objects.all().delete()
    print("舊資料已清空。")

    for item in data:
        dish = Dish(
            id=item['id'],
            # 寫入雙語欄位
            title_en=item['title_en'],
            title_zh=item['title_zh'],
            description_en=item['description_en'],
            description_zh=item['description_zh'],
            # 路徑
            image_path=item['image_path'],
            original_path=item['original_path']
        )
        dishes_to_create.append(dish)

    Dish.objects.bulk_create(dishes_to_create, batch_size=1000)
    print(f"成功匯入 {len(dishes_to_create)} 筆資料到資料庫！")

if __name__ == "__main__":
    import_metadata()