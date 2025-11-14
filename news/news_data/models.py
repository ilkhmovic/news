from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Kategoriya nomi")
    slug = models.SlugField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name = "Kategoriya"
        verbose_name_plural = "Kategoriyalar"

class News(models.Model):
    name = models.CharField(max_length=200, verbose_name="Yangilik nomi")
    content = models.TextField(verbose_name="Yangilik matni")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Kategoriya")
    image = models.ImageField(upload_to='news_image/',verbose_name='rasm',blank=True,null=True)
    views = models.PositiveIntegerField(default=0, verbose_name="Ko'rishlar soni")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return str(self.name)
    
    class Meta:
        verbose_name = "Yangilik"
        verbose_name_plural = "Yangiliklar"
        
class Comment(models.Model):
    news = models.ForeignKey(News,on_delete=models.CASCADE,related_name="comment")
    author_name = models.CharField(max_length=200,verbose_name="Ism")
    email = models.EmailField(verbose_name="Email",blank=True,default=True,null=True)
    text = models.TextField(verbose_name="Izoh matni")
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True,verbose_name="Aktiv")
    
    def __str__(self):
        return f"{self.author_name}-{self.news.name}"
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Izoh'
        verbose_name_plural = 'Izohlar'
        
class BreakinNews(models.Model):
    URGENT = 'urgent'
    IMPORTANT = 'important'
    NORMAL = 'normal'
    
    PRIORITY_CHOICES = [
        (URGENT, 'Urgʻuli'),
        (IMPORTANT, 'Muhim'),
        (NORMAL, 'Oddiy'),
    ]
    
    title = models.CharField(max_length=200, verbose_name="Sarlavha")
    content = models.TextField(verbose_name="Matn")
    priority = models.CharField(
        max_length=10, 
        choices=PRIORITY_CHOICES, 
        default=NORMAL,
        verbose_name="Muhimlik darajasi"
    )  # ✅ YANGI
    is_active = models.BooleanField(default=True, verbose_name="Aktiv")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

class SocialMedia(models.Model):
    PLATFORM_CHOICE = {
        'telegram':'Telegram',
        'instagram':'Instagram',
        'facebook':'Facebook',
    }
    
    platform = models.CharField(max_length=20,choices=PLATFORM_CHOICE,null=True,blank=True,verbose_name='platforma')
    url = models.URLField(verbose_name='havola')
    is_active = models.BooleanField(default=True,verbose_name='Aktiv')
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.get_platform_display()
    
    class Meta:
        verbose_name = 'Ijtimoiy tarmoq'
        verbose_name_plural = 'Ijtimoiy tarmoqlar'