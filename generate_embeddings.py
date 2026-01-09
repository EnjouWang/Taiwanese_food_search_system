import json
import numpy as np
import torch
import math
from pathlib import Path
from sentence_transformers import SentenceTransformer
from PIL import Image
from tqdm import tqdm

# ================= 設定區 =================
METADATA_FILE = Path("labeling_data/dataset_vlm_sampled.json") # 上一步生成的資料
OUTPUT_DIR = Path("BIR_final_project/food_search/embeddings")  # 輸出資料夾
BATCH_SIZE = 64
LANGUAGE = "en"  # 資料語言: "en" 或 "zh"

# 模型設定清單
# 這裡選用 sentence-transformers 封裝好的 OpenAI CLIP 版本
MODELS_CONFIG = {
    # 1. 題目指定: 基礎版 (Base, patch 32)
    "vit_b32": "clip-ViT-B-32",
    
    # 2. 額外推薦: 細緻版 (Base, patch 16) - 用來比較 Patch 大小對食物細節的影響
    "vit_b16": "clip-ViT-B-16",
    
    # 3. 題目指定: 高精度版 (Large, patch 14) - 運算較重，效果通常最好
    "vit_l14": "clip-ViT-L-14"
}

# 檢查是否有 GPU，若有則加速
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print(f"目前使用運算裝置: {DEVICE}")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def load_metadata():
    if not METADATA_FILE.exists():
        raise FileNotFoundError(f"找不到 {METADATA_FILE}，請先執行前處理步驟。")
    with open(METADATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def image_batch_generator(image_paths, batch_size):
    for i in range(0, len(image_paths), batch_size):
        batch_paths = image_paths[i : i + batch_size]
        batch_images = []
        valid_indices = [] # 記錄這一批成功的 index (相對於 batch)
        
        for idx, path in enumerate(batch_paths):
            try:
                img = Image.open(path)
                img.load() # 強制讀取
                batch_images.append(img)
                valid_indices.append(i + idx)
            except Exception as e:
                print(f"跳過損壞圖片 {path}: {e}")
                # 遇到壞圖補黑圖，保持 index 對齊
                batch_images.append(Image.new('RGB', (224, 224)))
                valid_indices.append(i + idx)
        
        yield batch_images

def generate_embeddings():
    metadata = load_metadata()
    
    # 準備資料列表
    image_paths =  [Path('BIR_final_project/food_search') / item['image_path'] for item in metadata]
    ids = [item['id'] for item in metadata]

    title_key = f"title_{LANGUAGE}"
    desc_key = f"description_{LANGUAGE}"
    texts = [f"{item[title_key]}. {item[desc_key]}" for item in metadata]

    print(f"載入 {len(metadata)} 筆資料，準備進行編碼...")

    # 針對每一個模型進行處理
    for model_key, model_name in MODELS_CONFIG.items():
        print(f"\n" + "="*50)
        print(f"正在處理模型: {model_key} ({model_name})")
        print("="*50)
        
        # 載入模型
        print(f"1. 載入模型中...")
        model = SentenceTransformer(model_name, device=DEVICE)
        
        # 2. 生成 Image Embeddings
        print(f"2. 生成圖片向量 (Image Embeddings)...")
        # 讀取圖片物件
        img_embeddings_list = []
        total_batches = math.ceil(len(image_paths) / BATCH_SIZE)

        for batch_imgs in tqdm(image_batch_generator(image_paths, BATCH_SIZE), total=total_batches):
            batch_emb = model.encode(
                batch_imgs, 
                batch_size=BATCH_SIZE, 
                convert_to_numpy=True, 
                show_progress_bar=False,
                device=DEVICE
            )
            img_embeddings_list.append(batch_emb)
            
            # 顯式釋放圖片記憶體
            for img in batch_imgs:
                img.close()

        full_img_emb = np.vstack(img_embeddings_list)
        
        # 3. 生成 Text Embeddings
        print(f"3. 生成文字向量 (Text Embeddings)...")
        full_txt_emb = model.encode(
            texts, 
            batch_size=BATCH_SIZE * 2, 
            convert_to_numpy=True, 
            show_progress_bar=True,
            device=DEVICE
        )

        # 4. 儲存結果 (.npy)
        img_save_path = OUTPUT_DIR / f"{model_key}_img_{LANGUAGE}.npy"
        txt_save_path = OUTPUT_DIR / f"{model_key}_txt_{LANGUAGE}.npy"
        
        np.save(img_save_path, full_img_emb)
        np.save(txt_save_path, full_txt_emb)
        
        print(f"儲存完畢 -> {OUTPUT_DIR}")
        print(f"  - Image Shape: {full_img_emb.shape}") # (N, 512) or (N, 768)
        print(f"  - Text Shape:  {full_txt_emb.shape}")

    # 5. 儲存 ID Mapping
    # 這是為了讓 Django 知道 Array index 0 是哪一張圖的 ID
    id_map_path = OUTPUT_DIR / f"id_mapping_{LANGUAGE}.json"
    with open(id_map_path, 'w', encoding='utf-8') as f:
        json.dump(ids, f)
    print(f"\n所有程序完成！ID 對照表已儲存至 {id_map_path}")

if __name__ == "__main__":
    generate_embeddings()