from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import Dish
from .utils.search_engine import SearchEngine
from .utils.query_processor import QueryProcessor
from PIL import Image
from deep_translator import GoogleTranslator
from googletrans import Translator
import time
import random
import asyncio
import urllib.parse

import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

try:
    stop_words = set(stopwords.words('english'))
except:
    nltk.download('stopwords')
    nltk.download('punkt')
    stop_words = set(stopwords.words('english'))

SEARCH_THRESHOLD = 0.6  # 相似度門檻值
IMG_SEARCH_THRESHOLD = 0.75  # 以圖搜圖的門檻值

def get_image_url(request, image_path):
    if not image_path:
        return ""
    # 如果資料庫的路徑是 "static/..."，我們手動補上 "/" 變成 "/static/..."
    # 這樣 build_absolute_uri 就會把它當作根目錄路徑
    if not image_path.startswith('/'):
        image_path = '/' + image_path
    return request.build_absolute_uri(image_path)

def index_view(request):
    return HttpResponse("<h2>Django API Server is running! 🚀</h2><p>Please access the frontend via Vue.js.</p>")

# 文字搜尋 API
@require_http_methods(["GET"])
def search_view(request):
    raw_query = request.GET.get('q', '')
    model_choice = request.GET.get('model', 'vit_b32')
    
    if not raw_query:
        return JsonResponse({'error': '請提供搜尋關鍵字'}, status=400)
    
    # --- 中文處理 (只做糾錯與特定同義詞) ---
    processor = QueryProcessor.get_instance()
    corrected_query = processor.process(raw_query)
    
    # --- 翻譯 ---
    try:
        engine = SearchEngine.get_instance()
        try:
            # 1. 定義一個非同步的 helper function
            async def do_translate(text):
                async with Translator() as translator:
                    result = await translator.translate(text, src='zh-tw', dest='en')
                    return result.text

            # 2. 使用 asyncio.run() 來執行它
            # 注意：這會建立一個新的 event loop，可能會有效能開銷
            translated_query = asyncio.run(do_translate(corrected_query))
            print(f"翻譯成功: {corrected_query} -> {translated_query}")
            
        except Exception as e:
            print(f"翻譯失敗: {e}")
            translated_query = corrected_query

        # --- 英文處理 (分流) ---
        words = word_tokenize(translated_query.lower())
        keywords_en = [w for w in words if w.isalnum() and w not in stop_words]
        
        # --- 執行搜尋 ---
        start_time = time.time()
        vector_ids = engine.search(translated_query, model_key=model_choice, threshold=SEARCH_THRESHOLD, top_k=10)

        # 2. 關鍵字搜尋
        # 把資料庫的 title_en 也納入搜尋 (推薦!)        
        # 修改 Dish model 搜尋邏輯
        q_objects = Q()
        q_objects |= Q(title_zh__icontains=corrected_query)  # 加入中文糾錯後的詞 (作為保底)   
        # 加入英文關鍵字 (針對 title_en 搜尋)
        for kw in keywords_en:
            q_objects |= Q(title_en__icontains=kw) # 假設您資料庫有 title_en

        keyword_ids = []
        if q_objects:
            keyword_dishes = Dish.objects.filter(q_objects).values_list('id', flat=True)[:15]
            keyword_ids = list(keyword_dishes)
        
        # --- 合併與排序 ---
        # 策略：
        # 1. 優先顯示：同時出現在「向量搜尋」與「關鍵字搜尋」的結果 (既符合語意，又符合關鍵字)
        # 2. 次要顯示：關鍵字搜尋結果 (保證準確)
        # 3. 最後顯示：向量搜尋結果 (補足多樣性)
        final_ids = []
        seen = set()
        # Priority 1: Intersection (交集)
        intersection = set(vector_ids) & set(keyword_ids)
        for rid in intersection:
            final_ids.append(rid)
            seen.add(rid)
        
        # Priority 2: Vector matches
        for rid in vector_ids:
            if rid not in seen:
                final_ids.append(rid)
                seen.add(rid)
            
        # Priority 3: Keyword matches
        for rid in keyword_ids:
            if rid not in seen:
                final_ids.append(rid)
                seen.add(rid)       
        
        final_ids = final_ids[:10]
        search_time = time.time() - start_time

        # --- 回傳資料 ---
        dishes = Dish.objects.filter(id__in=final_ids)
        dishes_dict = {d.id: d for d in dishes}
        
        results = []
        for rid in final_ids:
            if rid in dishes_dict:
                dish = dishes_dict[rid]

                # 產生 Google Map 連結
                map_query = f"{dish.title_zh} 台南"
                encoded_query = urllib.parse.quote(map_query)
                google_map_url = f"https://www.google.com/maps/search/?api=1&query={encoded_query}&ll=22.9908,120.2133&z=14"

                results.append({
                    'id': dish.id,
                    'name': dish.title_zh,
                    'name_en': dish.title_en,    # (選項) 也可顯示英文
                    'description': dish.description_zh,
                    'image': get_image_url(request, dish.image_path),
                    'map_url': google_map_url,
                })
        
        return JsonResponse({
            'results': results,
            'search_time': f"{search_time:.4f}",
            'model': model_choice,
            'query': corrected_query
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# 圖片搜尋 API
@csrf_exempt  # 暫時關閉 CSRF 保護，生產環境請妥善處理
@require_http_methods(["POST"])
def image_search_view(request):
    model_choice = request.POST.get('model', 'vit_b32')
    uploaded_file = request.FILES.get('image_query')
    
    if not uploaded_file:
        return JsonResponse({'error': '請上傳圖片'}, status=400)
    
    try:
        engine = SearchEngine.get_instance()
        img = Image.open(uploaded_file)
        
        start_time = time.time()
        result_ids = engine.search_by_image(img, model_key=model_choice, threshold=IMG_SEARCH_THRESHOLD, top_k=10)
        search_time = time.time() - start_time
        
        # 獲取結果
        dishes = Dish.objects.filter(id__in=result_ids)
        dishes_dict = {d.id: d for d in dishes}
        
        results = []
        for rid in result_ids:
            if rid in dishes_dict:
                dish = dishes_dict[rid]

                # 產生 Google Map 連結
                map_query = f"{dish.title_zh} 台南"
                encoded_query = urllib.parse.quote(map_query)
                google_map_url = f"https://www.google.com/maps/search/?api=1&query={encoded_query}&ll=22.9908,120.2133&z=14"

                results.append({
                    'id': dish.id,
                    'name': dish.title_zh,
                    'name_en': dish.title_en,    # (選項) 也可顯示英文
                    'description': dish.description_zh,
                    'image': get_image_url(request, dish.image_path),
                    'map_url': google_map_url,
                })
        
        return JsonResponse({
            'results': results,
            'search_time': f"{search_time:.4f}",
            'model': model_choice
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# 隨機抽取 API（新增）
@require_http_methods(["GET"])
def random_dish_view(request):
    try:
        # 隨機抽取一個
        dishes = Dish.objects.all()
        if not dishes.exists():
            return JsonResponse({'error': '沒有小吃資料'}, status=404)
        
        dish = random.choice(dishes)
        
        return JsonResponse({
            'id': dish.id,
            'name': dish.title_zh,
            'name_en': dish.title_en,    # (選項) 也可顯示英文
            'description': dish.description_zh,
            'image': get_image_url(request, dish.image_path),
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)