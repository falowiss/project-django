from django.urls import path, re_path
from . import views

urlpatterns = [
    re_path(r'^$', views.index, name='index'),
    re_path(r'^books/$', views.BookListView.as_view(), name='books'), 
    re_path(r'^book/(?P<pk>\d+)$', views.BookDetailView.as_view(), name='book-detail'),
    
    # НОВЫЕ URLS ДЛЯ ЗАКЛАДОК
    path('book/<int:book_id>/toggle-bookmark/', views.toggle_bookmark, name='toggle-bookmark'),
    path('bookmarks/', views.bookmarks_list, name='bookmarks-list'),
    path('bookmarks/clear/', views.clear_all_bookmarks, name='clear-bookmarks'),
]