from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Dish
from .utils.search_engine import SearchEngine
from PIL import Image
from deep_translator import GoogleTranslator
from googletrans import Translator
import time
import random
import asyncio
import urllib.parse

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
    query_text = request.GET.get('q', '')
    model_choice = request.GET.get('model', 'vit_b32')
    
    if not query_text:
        return JsonResponse({'error': '請提供搜尋關鍵字'}, status=400)
    
    try:
        engine = SearchEngine.get_instance()

        # translated_query = query_text
        # try:
        #     # target='en' 表示目標是英文
        #     # translator = GoogleTranslator(source='auto', target='en')
        #     translated_query = translator.translate(query_text, src='zh-tw', dest='en')
        #     print(f"使用者輸入: {query_text} -> 翻譯後: {translated_query}")
        # except Exception as e:
        #     print(f"翻譯失敗，使用原始文字搜尋: {e}")

        try:
            # 1. 定義一個非同步的 helper function
            async def do_translate(text):
                async with Translator() as translator:
                    result = await translator.translate(text, src='zh-tw', dest='en')
                    return result.text

            # 2. 使用 asyncio.run() 來執行它
            # 注意：這會建立一個新的 event loop，可能會有效能開銷
            translated_query = asyncio.run(do_translate(query_text))
            print(f"翻譯成功: {query_text} -> {translated_query}")
            
        except Exception as e:
            print(f"翻譯失敗: {e}")
            translated_query = query_text
        
        start_time = time.time()
        result_ids = engine.search(translated_query, model_key=model_choice, threshold=SEARCH_THRESHOLD, top_k=10)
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
            'model': model_choice,
            'query': query_text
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