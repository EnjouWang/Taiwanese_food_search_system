from django.db import models

# Create your models here.
class Dish(models.Model):
    # 對應 metadata.json 裡的 "id"
    # 設定 primary_key=True 代表我們會手動指定 id，而不是讓 django 自動從 1 跳號
    id = models.IntegerField(primary_key=True) 
    
    title_en = models.CharField(max_length=200, verbose_name="title_en")
    title_zh = models.CharField(max_length=200, verbose_name="title_zh")

    description_en = models.TextField(verbose_name="desc_en", blank=True)
    description_zh = models.TextField(verbose_name="desc_zh", blank=True)

    # 圖片路徑 (因為我們已經把圖片存在 static/dataset_images，這裡存相對路徑即可)
    image_path = models.CharField(max_length=500, verbose_name="file_path")
    
    # 原始路徑 (備查用，可選)
    original_path = models.CharField(max_length=500, blank=True)

    def __str__(self):
        return f"{self.title_zh} ({self.title_en})"