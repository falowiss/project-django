from django.shortcuts import render, redirect
from django.views import generic
from django.http import JsonResponse
from .models import Book, Author, BookInstance, Genre

# ... существующий код ...

def get_recently_viewed_books(request):
    """Вспомогательная функция для получения недавно просмотренных книг"""
    recently_viewed_books = []
    recently_viewed_ids = request.session.get('recently_viewed', [])
    
    if recently_viewed_ids:
        recently_viewed_books = Book.objects.filter(id__in=recently_viewed_ids)
        recently_viewed_books = sorted(recently_viewed_books, 
                                     key=lambda x: recently_viewed_ids.index(x.id), 
                                     reverse=True)
    return recently_viewed_books

def index(request):
    num_books = Book.objects.all().count()
    num_instances = BookInstance.objects.all().count()
    num_instances_available = BookInstance.objects.filter(status__exact='a').count()
    num_authors = Author.objects.count()

    num_visits = request.session.get('num_visits', 0)
    request.session['num_visits'] = num_visits + 1

    # Получаем недавно просмотренные книги
    recently_viewed_books = get_recently_viewed_books(request)
    
    # Получаем закладки для отображения в сайдбаре
    bookmarks = []
    bookmark_ids = request.session.get('bookmarks', [])
    if bookmark_ids:
        bookmarks = Book.objects.filter(id__in=bookmark_ids)

    return render(
        request, 
        'index.html', 
        context={
            'num_books': num_books, 
            'num_instances': num_instances, 
            'num_instances_available': num_instances_available, 
            'num_authors': num_authors, 
            'num_visits': num_visits,
            'recently_viewed_books': recently_viewed_books,
            'bookmarks': bookmarks,  # Добавляем закладки в контекст
            'bookmarks_count': len(bookmark_ids)  # Количество закладок
        }
    )

class BookListView(generic.ListView):
    model = Book
    context_object_name = 'my_book_list'
    template_name = 'catalog/book_list.html'
    paginate_by = 10

    def get_queryset(self):
        return Book.objects.all()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['some_data'] = 'какие то непонятные данные'
        
        # Добавляем недавно просмотренные книги
        context['recently_viewed_books'] = get_recently_viewed_books(self.request)
        
        # Добавляем информацию о закладках
        bookmark_ids = self.request.session.get('bookmarks', [])
        context['bookmarks'] = Book.objects.filter(id__in=bookmark_ids)
        context['bookmarks_count'] = len(bookmark_ids)
        
        return context

class BookDetailView(generic.DetailView):
    model = Book

    def get(self, request, *args, **kwargs):
        response = super().get(request, *args, **kwargs)
        book = self.object
        
        # Обновляем список недавно просмотренных книг
        recently_viewed = request.session.get('recently_viewed', [])
        
        if book.id in recently_viewed:
            recently_viewed.remove(book.id)
        
        recently_viewed.insert(0, book.id)
        
        if len(recently_viewed) > 5:
            recently_viewed = recently_viewed[:5]
        
        request.session['recently_viewed'] = recently_viewed
        
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Добавляем недавно просмотренные книги
        context['recently_viewed_books'] = get_recently_viewed_books(self.request)
        
        # Добавляем информацию о закладках для текущей книги
        bookmark_ids = self.request.session.get('bookmarks', [])
        context['bookmarks'] = Book.objects.filter(id__in=bookmark_ids)
        context['bookmarks_count'] = len(bookmark_ids)
        context['is_bookmarked'] = self.object.id in bookmark_ids
        
        return context

# НОВЫЕ ФУНКЦИИ ДЛЯ ЗАКЛАДОК

def toggle_bookmark(request, book_id):
    """Добавляет или удаляет книгу из закладок"""
    if request.method == 'POST':
        bookmarks = request.session.get('bookmarks', [])
        
        if book_id in bookmarks:
            # Удаляем из закладок
            bookmarks.remove(book_id)
            action = 'removed'
        else:
            # Добавляем в закладки
            bookmarks.append(book_id)
            action = 'added'
        
        request.session['bookmarks'] = bookmarks
        request.session.modified = True
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            # Для AJAX запросов
            return JsonResponse({
                'status': 'success',
                'action': action,
                'bookmarks_count': len(bookmarks)
            })
        
        return redirect('book-detail', pk=book_id)
    
    return redirect('books')

def bookmarks_list(request):
    """Страница со всеми закладками"""
    bookmark_ids = request.session.get('bookmarks', [])
    bookmarks_books = Book.objects.filter(id__in=bookmark_ids)
    
    # Сортируем в порядке добавления (последние - первыми)
    bookmarks_books = sorted(
        bookmarks_books,
        key=lambda x: bookmark_ids.index(x.id),
        reverse=True
    )
    
    context = {
        'bookmarks': bookmarks_books,
        'bookmarks_count': len(bookmark_ids)
    }
    
    return render(request, 'catalog/bookmarks_list.html', context)

def clear_all_bookmarks(request):
    """Очищает все закладки"""
    if request.method == 'POST':
        request.session['bookmarks'] = []
        request.session.modified = True
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'status': 'success'})
        
        return redirect('bookmarks-list')
    
    return redirect('bookmarks-list')