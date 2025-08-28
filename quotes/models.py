from django.db import models
from quote_proj.settings import SOUCRE_TYPE

class Source(models.Model):
    __tablename__ = 'sources'

    name = models.CharField(max_length=150, verbose_name='Название')
    type = models.CharField(max_length=50, choices=SOUCRE_TYPE, verbose_name='Тип')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.name}: {type}, создан {self.created_at}'


class Quote(models.Model):
    __tablename__ = 'quotes'

    text = models.TextField(max_length=500, verbose_name='Текст цитаты')
    source = models.ForeignKey(Source, on_delete=models.CASCADE, verbose_name='Источник')
    weight = models.PositiveIntegerField(default=1, verbose_name='Вес')
    count_views = models.PositiveIntegerField(default=0, verbose_name='Количество просмотров')
    likes = models.PositiveIntegerField(default=0, verbose_name='Количество лайков')
    dislikes = models.PositiveIntegerField(default=0, verbose_name='Количество лайков')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.text} ({self.source})'
