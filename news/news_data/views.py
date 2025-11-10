from django.shortcuts import render,get_object_or_404,redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .models import News,Category,Comment,BreakinNews,SocialMedia
from django.db.models import Q
from django.core.paginator import Paginator,EmptyPage,PageNotAnInteger
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
def index(request):
    news = News.objects.all().order_by("-created_at")
    categories = Category.objects.all()  # ✅ categories kerak
    breaking_news = BreakinNews.objects.filter(is_active=True).order_by('-created_at')[:3]
    social_media = SocialMedia.objects.filter(is_active=True)
    
    paginator = Paginator(news, 9)  # Har sahifada 9 ta yangilik
    page = request.GET.get('page')
    
    try:
        news = paginator.page(page)
    except PageNotAnInteger:
        # Agar page butun son bo'lmasa, birinchi sahifani ko'rsat
        news = paginator.page(1)
    except EmptyPage:
        # Agar sahifa mavjud bo'lmasa, oxirgi sahifani ko'rsat
        news = paginator.page(paginator.num_pages)
    
    return render(request, "news/index.html", {
        "news": news,
        "categories": categories,  # ✅ base.html uchun kerak
        "breaking_news": breaking_news,
        "social_media":social_media,
    })
    
def category_news(request,category_id):
    category = get_object_or_404(Category,id = category_id)
    news = News.objects.filter(category=category).order_by("-created_at")
    categories = Category.objects.all()
    breaking_news = BreakinNews.objects.filter(is_active=True).order_by('-created_at')[:3]
    social_media = SocialMedia.objects.filter(is_active=True)
    
    paginator = Paginator(news, 9)
    page = request.GET.get('page')
    
    try:
        news = paginator.page(page)
    except PageNotAnInteger:
        news = paginator.page(1)
    except EmptyPage:
        news = paginator.page(paginator.num_pages)
        
    return render(request,'news/index.html',{
        'news':news,
        "categories":categories,
        'current_category':category,
        'breaking_news':breaking_news,
        "social_media":social_media
        })


def news_detail(request, news_id):
    # Yangilikni olish
    news = get_object_or_404(News, id=news_id)
    
    # Ko'rishlar sonini oshiramiz
    news.views += 1
    news.save()
    
    # Tegishli yangiliklarni olish
    related_news = News.objects.filter(category=news.category).exclude(id=news.id)[:4]
    
    # Faqat aktiv izohlarni olish
    comments = news.comment.filter(is_active=True)
    categories = Category.objects.all()
    
    # ✅ FORMASIZ IZOH QO'SHISH
    if request.method == 'POST':
        # Forma ma'lumotlarini olish
        author_name = request.POST.get('author_name')
        email = request.POST.get('email')
        text = request.POST.get('text')
        
        
        # Ma'lumotlarni tekshirish
        if author_name and text:
            # Yangi izoh yaratish
            Comment.objects.create(
                news=news,
                author_name=author_name,
                email=email,
                text=text
            )
            # Muvaffaqiyatli qo'shgandan keyin sahifani yangilash
            return redirect('news_detail', news_id=news.id)
    
    return render(request, "news/detail.html", {
        "news": news,
        "related_news": related_news,
        "comments": comments,
        'categories':categories,
    })
    
def search_news(request):
    query = request.GET.get('q', '')  # Qidiruv so'zini olish
    categories = Category.objects.all()
    breaking_news = BreakinNews.objects.filter(is_active=True).order_by('-created_at')[:3]
    social_media = SocialMedia.objects.filter(is_active=True)
    
    
    
    if query:
        # Nomi yoki kontentida qidiruv so'zi bor yangiliklarni qidirish
        news_list = News.objects.filter(
            Q(name__icontains=query) | 
            Q(content__icontains=query)
        ).order_by('-created_at')
    else:
        # Qidiruv so'zi bo'lmasa, barcha yangiliklarni ko'rsatish
        news_list = News.objects.all().order_by('-created_at')
        
    paginator = Paginator(news_list, 9)
    page = request.GET.get('page')
    
    try:
        news = paginator.page(page)
    except PageNotAnInteger:
        news = paginator.page(1)
    except EmptyPage:
        news = paginator.page(paginator.num_pages)
    
    return render(request, "news/index.html", {
        "news": news_list,
        "categories": categories,
        "query": query,  # Qidiruv so'zini template ga yuborish
        "search_mode": True ,
        'breaking_news':breaking_news,# Qidiruv rejimida ekanligini bildirish
        "social_media":social_media
    })
def admin_login(request):
    # Agar allaqachon superuser bo'lsa, admin panelga yo'naltiramiz
    if request.user.is_authenticated and request.user.is_superuser:
        return redirect('admin_panel')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_superuser:
            login(request, user)
            messages.success(request, f'Xush kelibsiz, {username}!')
            
            # Keyingi sahifaga yo'naltirish (agar mavjud bo'lsa)
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('admin_panel')
        else:
            messages.error(request, 'Login yoki parol noto\'g\'ri yoki superuser emas!')
    
    return render(request, 'news/admin_login.html')
# views.py
@login_required
def admin_panel(request):
    if not request.user.is_superuser:
        messages.error(request, "Sizga bu sahifaga kirish ruxsati yo'q!")
        return redirect('news_list')
    
    # Statistikalar
    stats = {
        'total_news': News.objects.count(),
        'total_categories': Category.objects.count(),
        'total_comments': Comment.objects.count(),
        'active_breaking_news': BreakinNews.objects.filter(is_active=True).count(),
        'social_media_count': SocialMedia.objects.filter(is_active=True).count(),  # ✅ YANGI
    }
    
    # So'nggi yangiliklar
    recent_news = News.objects.all().order_by('-created_at')
    
    # So'nggi izohlar
    recent_comments = Comment.objects.all().order_by('-created_at')
    
    # ✅ YANGI: Social media havolalari
    social_media = SocialMedia.objects.filter(is_active=True)
    
    return render(request, "news/admin_panel.html", {
        'stats': stats,
        'recent_news': recent_news,
        'recent_comments': recent_comments,
        'categories': Category.objects.all(),
        'social_media': social_media,  # ✅ YANGI
    })
@csrf_exempt
@login_required
def add_news_ajax(request):
    if request.method == 'POST' and request.user.is_superuser:
        try:
            name = request.POST.get('name')
            content = request.POST.get('content')
            category_id = request.POST.get('category')
            
            news = News.objects.create(
                name=name,
                content=content,
                category_id=category_id
            )
            
            if 'image' in request.FILES:
                news.image = request.FILES['image']
                news.save()
            
            return JsonResponse({'success': True, 'message': 'Yangilik muvaffaqiyatli qo\'shildi!'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Xatolik!'})

@csrf_exempt
@login_required
def add_category_ajax(request):
    if request.method == 'POST' and request.user.is_superuser:
        try:
            name = request.POST.get('name')
            category = Category.objects.create(name=name)
            return JsonResponse({'success': True, 'message': 'Kategoriya muvaffaqiyatli qo\'shildi!'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Xatolik!'})

@csrf_exempt
@login_required  
def delete_news_ajax(request, news_id):
    if request.method == 'POST' and request.user.is_superuser:
        try:
            news = News.objects.get(id=news_id)
            news.delete()
            return JsonResponse({'success': True, 'message': 'Yangilik o\'chirildi!'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Xatolik!'})

# views.py
@login_required
def toggle_comment(request, comment_id):
    if request.method == 'POST' and request.user.is_superuser:
        try:
            comment = Comment.objects.get(id=comment_id)
            comment.is_active = not comment.is_active
            comment.save()
            messages.success(request, f"Izoh {'aktivlashtirildi' if comment.is_active else 'noaktivlashtirildi'}")
        except Comment.DoesNotExist:
            messages.error(request, "Izoh topilmadi")
    return redirect('admin_panel')

@login_required
def delete_comment(request, comment_id):
    if request.method == 'POST' and request.user.is_superuser:
        try:
            comment = Comment.objects.get(id=comment_id)
            comment.delete()
            messages.success(request, "Izoh muvaffaqiyatli o'chirildi")
        except Comment.DoesNotExist:
            messages.error(request, "Izoh topilmadi")
    return redirect('admin_panel')

# views.py
@csrf_exempt
@login_required
def add_social_media_ajax(request):
    if request.method == 'POST' and request.user.is_superuser:
        try:
            platform = request.POST.get('platform')
            url = request.POST.get('url')
            
            # Platforma allaqachon mavjudligini tekshirish
            if SocialMedia.objects.filter(platform=platform).exists():
                return JsonResponse({'success': False, 'message': 'Bu platforma allaqachon mavjud!'})
            
            social_media = SocialMedia.objects.create(
                platform=platform,
                url=url
            )
            
            return JsonResponse({'success': True, 'message': 'Ijtimoiy tarmoq muvaffaqiyatli qo\'shildi!'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Xatolik!'})

@csrf_exempt
@login_required
def delete_social_media_ajax(request, social_id):
    if request.method == 'POST' and request.user.is_superuser:
        try:
            social_media = SocialMedia.objects.get(id=social_id)
            social_media.delete()
            return JsonResponse({'success': True, 'message': 'Ijtimoiy tarmoq o\'chirildi!'})
        except SocialMedia.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Ijtimoiy tarmoq topilmadi!'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Xatolik!'})

@csrf_exempt
@login_required
def edit_social_media_ajax(request, social_id):
    if request.method == 'POST' and request.user.is_superuser:
        try:
            social_media = SocialMedia.objects.get(id=social_id)
            url = request.POST.get('url')
            
            social_media.url = url
            social_media.save()
            
            return JsonResponse({'success': True, 'message': 'Ijtimoiy tarmoq muvaffaqiyatli yangilandi!'})
        except SocialMedia.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Ijtimoiy tarmoq topilmadi!'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Xatolik!'})

@csrf_exempt
@login_required
def add_breaking_ajax(request):
    if request.method == 'POST' and request.user.is_superuser:
        try:
            title = request.POST.get('title')
            content = request.POST.get('content')
            
            # Faqat 1 ta aktiv breaking news bo'lishi uchun eskilarni noaktiv qilish
            BreakinNews.objects.filter(is_active=True).update(is_active=False)
            
            breaking_news = BreakinNews.objects.create(
                title=title,
                content=content,
                is_active=True
            )
            
            return JsonResponse({'success': True, 'message': 'Tezkor yangilik muvaffaqiyatli qo\'shildi!'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Xatolik!'})

# views.py
@csrf_exempt
@login_required
def edit_news_ajax(request):
    if request.method == 'POST' and request.user.is_superuser:
        try:
            news_id = request.POST.get('news_id')
            name = request.POST.get('name')
            content = request.POST.get('content')
            category_id = request.POST.get('category')
            
            news = News.objects.get(id=news_id)
            news.name = name
            news.content = content
            news.category_id = category_id
            
            if 'image' in request.FILES:
                news.image = request.FILES['image']
            
            news.save()
            
            return JsonResponse({'success': True, 'message': 'Yangilik muvaffaqiyatli yangilandi!'})
        except News.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Yangilik topilmadi!'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Xatolik!'})

@csrf_exempt
@login_required
def get_news_data_ajax(request, news_id):
    if request.user.is_superuser:
        try:
            news = News.objects.get(id=news_id)
            data = {
                'id': news.id,
                'name': news.name,
                'content': news.content,
                'category_id': news.category.id,
                'views': news.views,
                'image_url': news.image.url if news.image else None,
                'created_at': news.created_at.strftime("%d.%m.%Y %H:%M"),
            }
            return JsonResponse({'success': True, 'data': data})
        except News.DoesNotExist:
            return JsonResponse({'success': False, 'message': 'Yangilik topilmadi!'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})
    
    return JsonResponse({'success': False, 'message': 'Ruxsat yo\'q!'})



def admin_logout(request):
    logout(request)
    messages.success(request, 'Siz tizimdan chiqdingiz!')
    return redirect('news_list')