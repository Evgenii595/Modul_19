# Импортируем класс, который говорит нам о том,
# что в этом представлении мы будем выводить список объектов из БД
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Post
from django.shortcuts import render
from .filters import PostFilter
from .forms import PostForm


class PostList(ListView):
    # Указываем модель, объекты которой мы будем выводить
    model = Post
    # Поле, которое будет использоваться для сортировки объектов
    # Сортируем от новых к старым (знак минус означает обратный порядок)
    ordering = '-created_at'
    # Указываем имя шаблона, в котором будут все инструкции о том,
    # как именно пользователю должны быть показаны наши объекты
    template_name = 'news/posts_list.html'
    # Это имя списка, в котором будут лежать все объекты.
    # Его надо указать, чтобы обратиться к списку объектов в html-шаблоне.
    context_object_name = 'posts'
    # Количество новостей на одной странице
    paginate_by = 10


class PostDetail(DetailView):
    # Модель всё та же, но мы хотим получать информацию по отдельному товару
    model = Post
    # Используем другой шаблон — post_detail.html
    template_name = 'news/post_detail.html'
    # Название объекта, в котором будет выбранный пользователем продукт
    context_object_name = 'post'


class PostSearch(ListView):
    model = Post
    ordering = '-created_at'
    template_name = 'news/search.html'
    context_object_name = 'posts'
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        self.filterset = PostFilter(self.request.GET, queryset)
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filterset'] = self.filterset
        return context


# Базовый класс для создания
class PostCreateBase(LoginRequiredMixin, CreateView):
    form_class = PostForm
    model = Post
    template_name = 'news/post_edit.html'
    success_url = reverse_lazy('posts_list')
    
    def form_valid(self, form):
        post = form.save(commit=False)
        post.author = self.request.user.author
        # Тип поста будет установлен в дочерних классах
        return super().form_valid(form)


# Создание новости
class NewsCreate(PostCreateBase):
    def form_valid(self, form):
        post = form.save(commit=False)
        post.author = self.request.user.author
        post.post_type = 'NW'  # Новость
        return super().form_valid(form)


# Создание статьи
class ArticleCreate(PostCreateBase):
    def form_valid(self, form):
        post = form.save(commit=False)
        post.author = self.request.user.author
        post.post_type = 'AR'  # Статья
        return super().form_valid(form)


# Базовый класс для редактирования
class PostUpdateBase(LoginRequiredMixin, UpdateView):
    form_class = PostForm
    model = Post
    template_name = 'news/post_edit.html'
    success_url = reverse_lazy('posts_list')


# Редактирование новости
class NewsUpdate(PostUpdateBase):
    def get_queryset(self):
        return Post.objects.filter(post_type='NW')


# Редактирование статьи
class ArticleUpdate(PostUpdateBase):
    def get_queryset(self):
        return Post.objects.filter(post_type='AR')


# Базовый класс для удаления
class PostDeleteBase(LoginRequiredMixin, DeleteView):
    model = Post
    template_name = 'news/post_delete.html'
    success_url = reverse_lazy('posts_list')


# Удаление новости
class NewsDelete(PostDeleteBase):
    def get_queryset(self):
        return Post.objects.filter(post_type='NW')


# Удаление статьи
class ArticleDelete(PostDeleteBase):
    def get_queryset(self):
        return Post.objects.filter(post_type='AR')

