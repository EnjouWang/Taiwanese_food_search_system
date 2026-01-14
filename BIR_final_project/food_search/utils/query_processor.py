from rapidfuzz import process, fuzz
from food_search.models import Dish
import jieba
import re

class QueryProcessor:
    _instance = None

    # 1. 定義中文停用詞：這些詞對於資料庫匹配沒有幫助，會干擾 SQL 搜尋
    STOP_WORDS = {
        # 意圖與語助詞
        "我要", "想", "要", "找", "搜尋", "一下", "幫我", "想吃", "有沒有", "的", "了", "嗎", "啊", "喔", "食譜",
        "請問", "知道", "哪裡", "有", "好吃", "推薦", "謝謝", "甚麼", "什麼", "多少錢", "價錢", "價格",
        
        # 動作與狀態
        "外帶", "內用", "排隊", "購買", "訂位", "介紹", "作法", "做法", "怎麼做", "怎麼買",
        "一份", "一碗", "一顆", "一杯", "幾個", "點心", "宵夜", "消夜", "午餐", "晚餐", "早餐",
        
        # 形容詞與評價 (這些通常不是菜名的一部分，除非是特定的招牌菜)
        "必吃", "超人氣", "熱門", "有名", "知名", "老店", "正宗", "道地", "傳統", "特產",
        "便宜", "平價", "銅板美食", "巷弄", "隱藏版", "古早味",
        
        # 地點泛稱 (如果是針對特定縣市搜尋，這部分應由前端 Filter 處理，這邊視為雜訊)
        "附近", "這裡", "那裡", "全台", "台灣", "南部", "北部", "中部", "夜市", "老街"
    }
    
    # 2. 定義同義詞：台灣小吃特有的縮寫 -> 標準名稱
    SYNONYMS = {
        # --- 飲料與冰品 ---
        "珍奶": "珍珠奶茶",
        "波霸": "珍珠奶茶",
        "波霸奶茶": "珍珠奶茶",
        "波奶": "珍珠奶茶",
        "手搖飲": "珍珠奶茶", # 廣義
        "木瓜奶": "木瓜牛奶",
        "綠豆沙": "綠豆沙牛奶",
        "芒果雪花冰": "芒果冰",
        "芒果刨冰": "芒果冰",
        "八寶粥": "八寶冰", # 雖然有熱的，但常混用
        
        # --- 麵食與飯類 ---
        "魯肉": "滷肉飯",
        "魯肉飯": "滷肉飯",
        "肉燥飯": "滷肉飯", # 南部常稱肉燥飯，對應 DB 的滷肉飯
        "控肉": "焢肉飯", # 常見錯字
        "控肉飯": "焢肉飯",
        "爌肉飯": "焢肉飯", # 正字
        "爌肉": "焢肉飯",
        "牛麵": "牛肉麵",
        "紅燒牛肉麵": "牛肉麵",
        "清燉牛肉麵": "牛肉麵",
        "鱔魚麵": "鱔魚意麵",
        "炒意麵": "鍋燒意麵", # 或是鱔魚意麵，視情境，這裡傾向鍋燒
        "鍋燒麵": "鍋燒意麵",
        "雞肉飯": "火雞肉飯", # 嘉義火雞肉飯常簡稱雞肉飯
        "大腸麵線": "大腸蚵仔麵線",
        "蚵仔麵線": "大腸蚵仔麵線",
        "麵線糊": "大腸蚵仔麵線",
        "麵線": "大腸蚵仔麵線",
        "米粉炒": "炒米粉",
        "小卷粗米粉": "小卷米粉",
        "透抽米粉": "小卷米粉",
        "涼伴小黃瓜": "涼拌小黃瓜", # 錯字
        
        # --- 小吃與炸物 ---
        "雞排": "炸雞排",
        "香雞排": "炸雞排",
        "鹽酥雞": "鹹酥雞", # 常見異體字
        "塩酥雞": "鹹酥雞",
        "紅豆餅": "車輪餅", # 台灣人非常常用「紅豆餅」代指車輪餅
        "奶油餅": "車輪餅",
        "地瓜球": "地瓜球", # 雖然有些叫 QQ 蛋，但地瓜球最通用
        "QQ蛋": "地瓜球",   # 夜市叫法
        "qq蛋": "地瓜球",
        "蚵仔": "蚵仔煎", # 雖然有可能是蚵嗲或麵線，但搜尋意圖通常是蚵仔煎
        "蚵煎": "蚵仔煎",
        "喔阿煎": "蚵仔煎", # 台語諧音
        "煎餃": "鍋貼",     # 雖然不一樣，但搜尋意圖接近
        "水餃": "鍋貼",     # 視情況，若資料庫沒水餃，可能導向鍋貼
        "小龍包": "小籠包", # 錯字
        "湯包": "小籠包",   # 常混用
        "胡椒餅": "胡椒餅",
        "蔥油餅": "蔥油餅",
        "蔥抓餅": "蔥油餅", # 類似產品
        "炸蛋蔥油餅": "蔥油餅",
        "大腸包小腸": "大腸包小腸",
        "大包小": "大腸包小腸", # 簡稱
        "米腸香腸": "大腸包小腸",
        
        # --- 湯品與鍋物 ---
        "貢丸湯": "貢丸湯",
        "摃丸湯": "貢丸湯", # 台語正字
        "豬血": "豬血湯",
        "四神": "四神湯",
        "排骨酥": "排骨酥湯",
        "苦瓜排骨湯": "排骨酥湯", # 類似
        "薑母鴨": "薑母鴨",
        "羊肉爐": "羊肉爐",
        "沙鍋魚頭": "砂鍋魚頭", # 錯字
        
        # --- 點心與伴手禮 ---
        "麻糬": "麻糬",
        "燒麻糬": "麻糬",
        "鳳梨酥": "鳳梨酥",
        "旺來酥": "鳳梨酥",
        "糖葫蘆": "糖葫蘆",
        "番茄蜜餞": "糖葫蘆", # 相關產品
        "牛軋糖": "牛軋糖",
        "牛扎糖": "牛軋糖", # 錯字
        "刈包": "刈包",
        "掛包": "刈包", # 讀音寫法
        "割包": "刈包", # 讀音寫法
        "虎咬豬": "刈包", # 俗稱
        "鐵蛋": "鐵蛋",
        "阿婆鐵蛋": "鐵蛋",
    }

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def __init__(self):
        # 3. 載入資料庫中的標準菜名 (Standard Titles)
        # 用於 Fuzzy Match 的比對庫
        self.valid_titles = list(Dish.objects.values_list('title_zh', flat=True).distinct())

        # 4. 初始化 Jieba 分詞
        # 將標準菜名加入 Jieba 字典，防止它把「牛肉麵」切成「牛肉」+「麵」
        for title in self.valid_titles:
            jieba.add_word(title)

        # 加入一些常見形容詞，避免它們跟菜名黏在一起
        adjectives = ["辣味", "紅燒", "清燉", "炸", "烤", "大碗", "小碗"]
        for adj in adjectives:
            jieba.add_word(adj)

        self.sorted_synonym_keys = sorted(self.SYNONYMS.keys(), key=len, reverse=True)
        for synonym_key in self.sorted_synonym_keys:
            jieba.add_word(synonym_key)

    def clean_text(self, text):
        # 只保留中文、英文、數字，移除標點符號與表情符號
        return re.sub(r'[^\w\s\u4e00-\u9fa5]', '', text)

    def process(self, raw_query):
        """
        處理流程：清洗 -> 斷詞 -> 去停用詞 -> 同義詞替換 -> 錯字糾正 -> 重組
        """
        # A. 基礎清洗
        text = self.clean_text(raw_query.lower())

        for key in self.sorted_synonym_keys:
            if key in text:
                # 執行替換
                target_word = self.SYNONYMS[key]
                text = text.replace(key, target_word)
        # 如果發生了替換，印出 Log
        if text != raw_query:
            print(f"  [NLP] 部分同義詞替換: {raw_query} -> {text}")
        
        # B. 斷詞 (Segmentation)
        # 使用 cut_for_search 模式，對於長句子處理較好
        tokens = jieba.lcut(text)
        # tokens = text
        
        processed_tokens = []
        
        for token in tokens:
            token = token.strip()
            if not token:
                continue
            
            # C. 去除停用詞
            if token in self.STOP_WORDS:
                continue
            
            # D. 同義詞替換
            # 例如: "珍奶" -> "珍珠奶茶"
            original_token = token
            for key in self.sorted_synonym_keys:
                if key in token:
                    # 執行替換
                    target_word = self.SYNONYMS[key]
                    token = token.replace(key, target_word)
            # 如果發生了替換，印出 Log
            if token != original_token:
                print(f"  [NLP] 部分同義詞替換: {original_token} -> {token}")
            
            # E. 錯字/模糊糾正 (Fuzzy Correction)
            # 只有當 token 不在正確名單中，且長度 > 1 (避免改掉單字)，才嘗試糾錯
            if token not in self.valid_titles and len(token) > 1:
                # 使用 fuzz.ratio 進行比對，分數門檻設為 70 (可微調)
                # extractOne 會從 valid_titles 中找出最像的一個
                match = process.extractOne(token, self.valid_titles, scorer=fuzz.ratio, score_cutoff=70)
                
                if match:
                    best_match, score, _ = match
                    # 如果原本 token 已經很短(2字)，要求更高的相似度才改，避免誤判
                    if score >= 80 or (len(token) > 2 and score >= 70):
                        print(f"  [NLP] 糾錯: '{token}' -> '{best_match}' (相似度 {score})")
                        token = best_match
            
            processed_tokens.append(token)
            
        # F. 重組字串
        # 用空白連接，方便翻譯軟體理解結構，也方便 views.py 進行 contains 搜尋
        final_query = " ".join(processed_tokens)
        
        # 防呆：如果濾完變成空字串 (例如輸入"我要找")，就回傳原始輸入，避免搜尋壞掉
        return final_query if final_query else raw_query