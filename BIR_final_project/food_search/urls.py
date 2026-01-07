from . import views
from django.urls import path

app_name = 'food_search'
urlpatterns = [
    # 這裡不需要寫 'api/'，因為主程式已經處理過了
    # 當網址是 /api/search/ -> 主程式削掉 /api/ -> 這裡匹配 search/
    path('search/', views.search_view, name='search'),      
    
    # 當網址是 /api/search/image/ -> 主程式削掉 /api/ -> 這裡匹配 search/image/
    path('search/image/', views.image_search_view, name='image_search'), 
    
    path('random/', views.random_dish_view, name='random'), 
]