# 台灣小吃搜尋引擎
這是一個結合 Computer Vision (電腦視覺) 與 NLP (自然語言處理) 的智慧搜尋引擎系統。本系統利用 CLIP 模型 實現了語意搜尋，使用者可以透過模糊的描述或上傳圖片來尋找台灣特色小吃。

系統整合了 Django 後端與 Vue.js 前端，並採用 Hybrid Search (混合搜尋) 演算法，兼顧了語意理解的廣度與關鍵字搜尋的精確度。

![alt text](/img/home_page.png)


## 核心功能
### 語意文字搜尋
- 支援自然語言描述（例：「紅色的湯」）
![alt text](/img/semantic_search.png)

### 以圖搜圖
- 上傳一張照片，系統自動辨識並推薦相似的食物

### 抽籤頁面
- 隨機抽出一種食物，幫助使用者決定今天要吃什麼
![alt text](/img/random_page.png)
![alt text](/img/random_result.png)

### 智慧導航
- 搜尋結果串接 Google Maps，一鍵尋找附近店家
![alt text](/img/map.png)


## Installation & Setup
1. Install packages
2. Database & Static Files
```bash
cd /BIR_final_project
```
```bash
python manage.py makemigrations
python manage.py migrate
```
Import data to database
```bash
python import_data.py
```
3. Run the server
```bash
python manage.py runserver 0.0.0.0:8000
```


## Tech Stack
### Backend
- **Framework**: Django, Django REST Framework
- **Language**: Python 3.10.12
- **Search Core**:
    - OpenAI CLIP
    - FAISS
    - SentenceTransformers
- **NLP Tools**:
    - Jieba
    - RapidFuzz
    - NLTK
    - googletrans
### Frontend
- **Framework**: Vue.js 3
- **Build Tool**: Vue CLI / Webpack
- **Styling**: CSS3, RWD Design