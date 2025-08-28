from django.urls import path
from . import views

app_name = 'quotes'

urlpatterns = [
    path('', views.random_quote, name='random_quote'),
    path('add/', views.add_quote, name='add_quote'),
    path('like/<int:quote_id>/', views.likes_quote, name='like_quote'),
    path('dislike/<int:quote_id>/', views.dislikes_quote, name='dislike_quote'),
    path('top/', views.top_quotes, name='top_quotes'),
    path('stats/', views.quote_stats, name='stats'),
]
