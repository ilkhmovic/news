# urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="news_list"),
    path("category/<int:category_id>/", views.category_news, name="category_news"),
    path("news/<int:news_id>/", views.news_detail, name="news_detail"),
    path("search/", views.search_news, name="search_news"),
    
    # Admin URLs
    path("admin-login/", views.admin_login, name="admin_login"),
    path("admin-panel/", views.admin_panel, name="admin_panel"),
    path("admin-logout/", views.admin_logout, name="admin_logout"),
    
    # AJAX URLs
    path("admin-panel/add-news/", views.add_news_ajax, name="add_news_ajax"),
    path("admin-panel/add-category/", views.add_category_ajax, name="add_category_ajax"),
    path("admin-panel/add-breaking-news/", views.add_breaking_ajax, name="add_breaking_ajax"),
    path("admin-panel/add-social/", views.add_social_media_ajax, name="add_social_ajax"),
    path("admin-panel/delete-news/<int:news_id>/", views.delete_news_ajax, name="delete_news_ajax"),
    path("admin-panel/delete-social/<int:social_id>/", views.delete_social_media_ajax, name="delete_social_ajax"),
    path("admin-panel/edit-social/<int:social_id>/", views.edit_social_media_ajax, name="edit_social_ajax"),
    path("admin-panel/edit-news/", views.edit_news_ajax, name="edit_news_ajax"),
    path("admin-panel/get-news/<int:news_id>/", views.get_news_data_ajax, name="get_news_data"),
    path("admin-panel/toggle-comment/<int:comment_id>/", views.toggle_comment, name="toggle_comment"),
    path("admin-panel/delete-comment/<int:comment_id>/", views.delete_comment, name="delete_comment"),
]