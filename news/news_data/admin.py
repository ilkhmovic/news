from django.contrib import admin
from .models import News,Category,Comment,BreakinNews,SocialMedia

@admin.register(Category)
class categoryAdmin(admin.ModelAdmin):
    list_display = ['name','slug','created_at']
    search_fields = ['name']
    
@admin.register(News)
class NewAdmin(admin.ModelAdmin):
    list_display = ['name','category','created_at','updated_at']
    list_filter = ['category','created_at']
    search_fields = ['name','content']
    readonly_fields = ['image_preview']
    
    def image_preview(self,obj):
        if obj.image:
            return f'<img src = "{obj.image.url}" style= "max-height: 200px;" />'
        return "Rasm yo'q"
    image_preview.allow_tags = True
    image_preview.short_description = "Rasm ko'rinishi"
    
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author_name', 'news', 'created_at', 'is_active']
    list_filter = ['is_active', 'created_at']
    list_editable = ['is_active']
    search_fields = ['author_name', 'text', 'news__name']
    actions = ['activate_comments', 'deactivate_comments']
    
    def activate_comments(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} ta izoh aktiv qilindi.")
    
    def deactivate_comments(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} ta izoh noaktiv qilindi.")

@admin.register(BreakinNews)
class BreakingNewsAdmin(admin.ModelAdmin):
    list_display = ['title', 'priority', 'is_active', 'created_at']
    list_filter = ['priority', 'is_active', 'created_at']  # ✅ priority qo'shildi
    list_editable = ['priority', 'is_active']  # ✅ priority qo'shildi
    
    fieldsets = (
        ('Asosiy maʼlumotlar', {
            'fields': ('title', 'content', 'priority', 'is_active')
        }),
    )
    
@admin.register(SocialMedia)
class SocialMediaAdmin(admin.ModelAdmin):
    list_display = ['platform','is_active','created_at','url']
    list_editable = ['url','is_active']
    list_filter = ['platform','is_active']
    readonly_fields = ['created_at']
    
    def has_add_permission(self, request):
        count = SocialMedia.objects.count()
        if count>=5:
            return False
        return True
        

