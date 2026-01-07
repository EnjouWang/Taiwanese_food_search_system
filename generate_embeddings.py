import json
import numpy as np
import torch
from pathlib import Path
from sentence_transformers import SentenceTransformer
from PIL import Image
from tqdm import tqdm

# ================= 設定區 =================
METADATA_FILE = Path("dataset_metadata.json") # 上一步生成的資料
OUTPUT_DIR = Path("embeddings")               # 輸出資料夾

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

def generate_embeddings():
    metadata = load_metadata()
    
    # 準備資料列表
    image_paths = [item['file_path'] for item in metadata]
    texts = [item['description'] for item in metadata] # 英文描述
    ids = [item['id'] for item in metadata]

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
        images = []
        for path in tqdm(image_paths, desc="讀取圖片"):
            try:
                images.append(Image.open(path))
            except Exception as e:
                print(f"無法讀取圖片 {path}: {e}")
                # 若讀取失敗，補一張全黑圖避免程式崩潰 (極端情況)
                images.append(Image.new('RGB', (224, 224)))

        img_emb = model.encode(
            images, 
            batch_size=32, 
            convert_to_numpy=True, 
            show_progress_bar=True
        )
        
        # 3. 生成 Text Embeddings
        print(f"3. 生成文字向量 (Text Embeddings)...")
        txt_emb = model.encode(
            texts, 
            batch_size=32, 
            convert_to_numpy=True, 
            show_progress_bar=True
        )

        # 4. 儲存結果 (.npy)
        img_save_path = OUTPUT_DIR / f"{model_key}_img.npy"
        txt_save_path = OUTPUT_DIR / f"{model_key}_txt.npy"
        
        np.save(img_save_path, img_emb)
        np.save(txt_save_path, txt_emb)
        
        print(f"儲存完畢 -> {OUTPUT_DIR}")
        print(f"  - Image Shape: {img_emb.shape}") # (N, 512) or (N, 768)
        print(f"  - Text Shape:  {txt_emb.shape}")

    # 5. 儲存 ID Mapping
    # 這是為了讓 Django 知道 Array index 0 是哪一張圖的 ID
    id_map_path = OUTPUT_DIR / "id_mapping.json"
    with open(id_map_path, 'w', encoding='utf-8') as f:
        json.dump(ids, f)
    print(f"\n所有程序完成！ID 對照表已儲存至 {id_map_path}")

if __name__ == "__main__":
    generate_embeddings()