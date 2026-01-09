import os
import json
import random
from ollama import Client
from pathlib import Path
from tqdm import tqdm
from collections import defaultdict
from generate_category_map import get_chinese_title

# ================= 設定區 =================
RAW_DATA_DIR = Path("raw_data") 
TEMP_FILE = Path("labeling_data/description_en.json")
OUTPUT_FILE = Path("labeling_data/dataset_vlm_sampled.json")

OLLAMA_HOST = "http://192.168.63.177:11434"

# 模型設定
VLM_MODEL = 'llava:13b'       # 負責看圖
TRANS_MODEL = 'qwen3:14b'   # 負責翻譯

# 初始化 Client
client = Client(host=OLLAMA_HOST)

# 採樣設定
SAMPLES_PER_CATEGORY = 10 # 每一類只取 50 張

def get_sampled_images(base_dir, limit=50):
    """
    遍歷資料夾，將圖片按類別分組，並對每組進行隨機抽樣
    """
    image_extensions = {'.jpg', '.jpeg', '.png'}
    category_images = defaultdict(list)
    
    print("正在掃描檔案並進行分組...")
    # 1. 先收集所有圖片路徑
    for file_path in base_dir.rglob('*'):
        if file_path.suffix.lower() in image_extensions:
            # 結構為 raw_data/分類名/圖片.jpg
            category_name = file_path.parent.name
            category_images[category_name].append(file_path)
            
    final_list = []
    print(f"共發現 {len(category_images)} 個類別。開始每類隨機抽取 {limit} 張...")

    # 2. 針對每一類進行隨機抽樣
    for cat, images in category_images.items():
        if len(images) > limit:
            selected = random.sample(images, limit)
        else:
            selected = images # 如果該類別圖片少於 50 張，就全拿
        final_list.extend(selected)
        
    random.shuffle(final_list) # 打亂順序，讓處理時比較隨機
    return final_list

def generate_english(image_list):
    """
    第一階段：生成英文敘述
    """
    results = []
    id_counter = 1
    
    print(f"\n=== 階段一：使用 {VLM_MODEL} 生成英文敘述 ===")
    
    for file_path in tqdm(image_list, desc="VLM Running"):
        try:
            # 1. 從路徑解析標題
            folder_name = file_path.parent.name
            title_en = folder_name.replace("_", " ").title()

            prompt_text = (
                f"Describe the {title_en} directly. Focus on its visible ingredients, texture, glaze, and color. "
                f"Start the sentence with the food name or a direct description of the food. "
                f"Do not start with 'This image shows' or 'This is a photo'. "
                f"Do not use words like 'image', 'photo', 'picture', 'scene', 'maybe', 'appears to', 'possibly', or 'looks like'. "
                f"Be purely descriptive."
            )
            
            # 2. 呼叫 VLM
            res_vlm = client.generate(
                model=VLM_MODEL, 
                prompt=prompt_text,
                images=[str(file_path)]
            )
            desc_en = res_vlm['response'].strip()
            
            # 3. 暫存資料
            # 預先生成 image_path 方便後續對應
            new_filename = f"dish_{id_counter:05d}.jpg"
            
            results.append({
                "id": id_counter,
                "folder_name": folder_name, # 暫存這個 key 用來之後查中文標題
                "title_en": title_en,
                "description_en": desc_en,
                "image_path": f"static/dataset_images/{new_filename}",
                "original_path": str(file_path)
            })
            
            id_counter += 1
            
        except Exception as e:
            print(f"\n[Error] 跳過圖片 {file_path}: {e}")
            
    return results

def generate_chinese(data_list):
    """
    第二階段：翻譯與補全中文資訊
    """
    print(f"\n=== 階段二：使用 {TRANS_MODEL} 進行翻譯與資料整合 ===")
    
    final_data = []
    
    for item in tqdm(data_list, desc="Translating"):
        try:
            # 1. 補上中文標題
            # 利用剛剛暫存的 folder_name 去查表
            folder_key = item['folder_name'].lower().replace(" ", "_")
            title_zh = get_chinese_title(folder_key)
            
            # 2. 呼叫 LLM 翻譯敘述
            trans_prompt = (
                f"Translate the following English food description of {title_zh} into Traditional Chinese (Taiwan style). "
                f"Only output the translation, do not explain.\n\n"
                f"English: {item['description_en']}"
            )

            res_trans = client.generate(
                model=TRANS_MODEL,
                prompt=trans_prompt
            )
            desc_zh = res_trans['response'].strip()
            
            # 清理引號
            desc_zh = desc_zh.replace('"', '').replace('「', '').replace('」', '')
            
            # 3. 組裝最終資料 (移除暫存用的欄位)
            item['title_zh'] = title_zh
            item['description_zh'] = desc_zh
            del item['folder_name'] # 這個欄位不需要存入最終 JSON
            
            final_data.append(item)
            
        except Exception as e:
            print(f"\n[Error] 翻譯失敗 ID {item['id']}: {e}")
            # 翻譯失敗還是保留英文資料，避免資料遺失
            item['title_zh'] = item['title_en']
            item['description_zh'] = "(翻譯失敗)"
            final_data.append(item)
            
    return final_data

def main():
    # 檢查是否有暫存檔，如果有就詢問是否跳過第一階段
    run_step1 = True
    if TEMP_FILE.exists():
        user_input = input(f"發現暫存檔 {TEMP_FILE}，是否跳過第一階段直接進行翻譯？(y/n): ")
        if user_input.lower() == 'y':
            run_step1 = False

    # --- 執行階段一 ---
    if run_step1:
        # 1. 抽樣與打亂
        target_files = get_sampled_images(RAW_DATA_DIR, SAMPLES_PER_CATEGORY)
        print(f"總共將處理 {len(target_files)} 張圖片。")
        
        # 2. 生成英文
        step1_data = generate_english(target_files)
        
        # 3. 儲存暫存檔 (Checkpoint)
        with open(TEMP_FILE, 'w', encoding='utf-8') as f:
            json.dump(step1_data, f, ensure_ascii=False, indent=4)
        print(f"階段一完成！英文資料已備份至 {TEMP_FILE}")
    else:
        # 讀取暫存檔
        with open(TEMP_FILE, 'r', encoding='utf-8') as f:
            step1_data = json.load(f)
        print(f"已讀取暫存檔，共 {len(step1_data)} 筆資料。")

    # --- 執行階段二 ---
    final_data = generate_chinese(step1_data)
    
    # --- 最終儲存 ---
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=4)
        
    print(f"\n全部完成！最終資料已儲存至 {OUTPUT_FILE}")
    print("請記得：")
    print("1. 檢查 JSON 內容是否正確。")
    print("2. 執行圖片搬運腳本 (將圖片複製到 static/dataset_images)。")
    print("3. 執行 Embedding 生成腳本。")

if __name__ == "__main__":
    main()