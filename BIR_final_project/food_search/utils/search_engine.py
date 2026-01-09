import json
import numpy as np
import faiss
import torch
from pathlib import Path
from sentence_transformers import SentenceTransformer

# 設定路徑
BASE_DIR = Path(__file__).resolve().parent.parent
EMBEDDINGS_DIR = BASE_DIR / "embeddings"

class SearchEngine:
    _instance = None
    
    # 這是 Singleton 模式，確保整個網站只會載入一次模型，節省記憶體
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            print("正在初始化搜尋引擎... (這可能需要幾秒鐘)")
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        self.indices_img = {} 
        self.indices_txt = {}
        self.id_map = []  # ID 對照表

        self.encoders = {} 
        self.model_name_map = {
            "vit_b32": "clip-ViT-B-32",
            "vit_b16": "clip-ViT-B-16",
            "vit_l14": "clip-ViT-L-14"
        }

        # 檢查 GPU
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Loading CLIP model on {self.device}...")
        
        # 1. 載入 ID Mapping
        self._load_id_mapping()
        
        # 2. 載入所有可用的向量並建立 FAISS 索引
        self._build_indices()
        
        # 3. 預載入 CLIP 模型 (為了將使用者的文字查詢轉成向量)
        # 這裡我們預設載入 ViT-B-32 作為主要模型，其他可以視需求 Lazy Load        
        self._get_encoder("vit_b32")

    def _load_id_mapping(self):
        mapping_path = EMBEDDINGS_DIR / "id_mapping_en.json"
        if not mapping_path.exists():
            raise FileNotFoundError(f"找不到 {mapping_path}，請先執行 embedding 生成步驟。")
        
        with open(mapping_path, 'r', encoding='utf-8') as f:
            self.id_map = json.load(f)
        print(f"已載入 {len(self.id_map)} 筆 ID 對照資料。")

    def _build_indices(self):
        # 掃描 embeddings 資料夾下的所有 .npy 檔案
        # 檔名格式預期: {model_name}_img_en.npy (例如 vit_b32_img_en.npy)
        
        for file_path in EMBEDDINGS_DIR.glob("*_img_en.npy"):
            model_key = file_path.stem.replace("_img_en", "") # 取得模型名稱，如 vit_b32
            
            print(f"正在為 {model_key} 建立索引...")
            
            # 載入向量矩陣
            embeddings = np.load(file_path).astype('float32')            
            
            # 建立 FAISS 索引 (使用最簡單的 L2 距離或是 Inner Product)
            # 這裡使用 IndexFlatIP (Inner Product = Cosine Similarity if normalized)
            
            # 注意：FAISS 計算 Cosine Similarity 前先 Normalize 向量
            faiss.normalize_L2(embeddings)
            # 取得向量維度 (例如 512 或 768)
            dimension = embeddings.shape[1]
            index = faiss.IndexFlatIP(dimension)
            index.add(embeddings) # 將向量加入索引
            
            self.indices_img[model_key] = index
            print(f"  - {model_key} 索引建立完成，包含 {index.ntotal} 筆資料。")

        # 2. 載入文字向量 (_txt_en.npy) - 備援
        for file_path in EMBEDDINGS_DIR.glob("*_txt_en.npy"):
            try:
                model_key = file_path.stem.replace("_txt_en", "") # 取得模型名
                
                embeddings = np.load(file_path).astype('float32')
                faiss.normalize_L2(embeddings)
                
                index = faiss.IndexFlatIP(embeddings.shape[1])
                index.add(embeddings)
                
                self.indices_txt[model_key] = index
                print(f"  [TXT] {model_key} 載入成功 (筆數: {index.ntotal})")
            except Exception as e:
                print(f"  [TXT] 載入失敗 {file_path}: {e}")

    def _get_encoder(self, model_key):
        """
        根據 model_key 取得對應的 CLIP 模型。
        如果還沒載入過，現在才載入 (節省記憶體)。
        """
        # 如果請求的模型我們沒有索引，就退回到預設值，避免錯誤
        if model_key not in self.indices_img:
            print(f"請求的模型 {model_key} 沒有索引資料，將使用 vit_b32")
            model_key = "vit_b32"

        # 如果該模型已經載入過，直接回傳
        if model_key in self.encoders:
            return self.encoders[model_key]

        # 否則，開始載入模型
        hf_name = self.model_name_map.get(model_key, "clip-ViT-B-32")
        print(f"正在載入模型: {hf_name} 到 {self.device}...")
        
        try:
            encoder = SentenceTransformer(hf_name, device=self.device)
            self.encoders[model_key] = encoder
            return encoder
        except Exception as e:
            print(f"模型載入失敗: {e}，切換回 vit_b32")
            # 萬一載入失敗，遞歸嘗試載入預設模型
            if model_key != "vit_b32":
                return self._get_encoder("vit_b32")
            raise e
        
    def _perform_faiss_search(self, index, vector, threshold, top_k):
        """
        封裝 FAISS 搜尋邏輯，方便重複使用
        """
        distances, ann_indices = index.search(vector, top_k)
        
        found_ids = []
        for i, idx in enumerate(ann_indices[0]):
            score = distances[0][i]
            if idx != -1 and score >= threshold:
                found_ids.append(self.id_map[idx])
            else:
                # 因為是有序的，一旦低於 threshold 後面都不用看了
                break
        return found_ids

    def search(self, query_text, model_key="vit_b32", threshold=0.25, top_k=10):
        """
        搜尋功能入口
        :param query_text: 使用者輸入的文字
        :param model_key: 使用者選擇的模型 (對應檔名 prefix)
        :param threshold: 相似度門檻值
        :param top_k: 回傳幾筆結果
        :return: List of Dish IDs
        智慧搜尋：先搜圖，如果結果太少，改搜文字
        """
        if model_key not in self.indices_img:
            print(f"Warning: Model {model_key} index not found, fallback to vit_b32")
            model_key = "vit_b32"
        
        # 取得正確的 Encoder (會自動處理載入)
        encoder = self._get_encoder(model_key)

        # 1. 將查詢文字轉成向量
        query_vector = encoder.encode([query_text], convert_to_numpy=True)        
        # Normalize query vector (for Cosine Similarity)
        faiss.normalize_L2(query_vector)

        # --- 第一階段：Text-to-Image (以文搜圖) ---
        index_img = self.indices_img[model_key]
        results = self._perform_faiss_search(index_img, query_vector, threshold, top_k)
        
        # --- 第二階段：Fallback 機制 (如果搜不到圖，就搜文) ---
        # 如果結果少於 3 筆 (您可以自訂這個數字)，就啟動備援
        if len(results) < 3:
            print(f"以文搜圖結果過少 ({len(results)} 筆)，切換為以文搜文 (Text-to-Text)...")
            
            if model_key in self.indices_txt:
                index_txt = self.indices_txt[model_key]
                # 注意：Text-to-Text 分數通常比較高，threshold 可以設高一點，或是維持原樣
                fallback_results = self._perform_faiss_search(index_txt, query_vector, threshold, top_k)
                
                # 合併結果 (避免重複)
                existing_ids = set(results)
                for rid in fallback_results:
                    if rid not in existing_ids:
                        results.append(rid)
                        existing_ids.add(rid)
            else:
                print("警告: 找不到對應的文字索引，無法執行 Fallback。")

        return results

    def search_by_image(self, image_obj, model_key="vit_b32", threshold=0.25, top_k=10):
        """
        以圖搜圖功能 (Bonus)
        """
        if model_key not in self.indices_img:
            model_key = "vit_b32"
        
        encoder = self._get_encoder(model_key)

        # 圖片轉向量
        query_vector = encoder.encode([image_obj], convert_to_numpy=True)
        faiss.normalize_L2(query_vector)
        
        index = self.indices_img[model_key]
        distances, ann_indices = index.search(query_vector, top_k)
        
        return self._perform_faiss_search(index, query_vector, threshold, top_k)