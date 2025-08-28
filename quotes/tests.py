import pytest
from django.urls import reverse
from django.test import Client
from quotes.models import Source, Quote

@pytest.fixture
def client():
    return Client()

@pytest.fixture
@pytest.mark.django_db
def test_source():
    return Source.objects.create(name="Тестовый фильм", type="Фильм")

@pytest.fixture
@pytest.mark.django_db
def test_quote(test_source):
    return Quote.objects.create(
        text="Тестовая цитата для проверки", 
        source=test_source, 
        weight=5
    )

# Тесты моделей
@pytest.mark.django_db
def test_source_creation(test_source):
    """Тест создания источника"""
    assert test_source.name == "Тестовый фильм"
    assert test_source.type == "Фильм"
    assert "фильм" in str(test_source).lower()

@pytest.mark.django_db
def test_quote_creation(test_quote):
    """Тест создания цитаты"""
    assert test_quote.text == "Тестовая цитата для проверки"
    assert test_quote.weight == 5
    assert test_quote.views == 0
    assert test_quote.likes == 0
    assert test_quote.dislikes == 0

@pytest.mark.django_db
def test_quote_str_representation(test_quote):
    """Тест строкового представления цитаты"""
    assert test_quote.text in str(test_quote)

# Тесты views
@pytest.mark.django_db
def test_random_quote_page(client, test_quote):
    """Тест главной страницы со случайной цитатой"""
    response = client.get(reverse('quotes:random_quote'))
    assert response.status_code == 200
    assert "Случайная цитата" in response.content.decode()
    assert test_quote.text in response.content.decode()

@pytest.mark.django_db
def test_random_quote_increases_views(client, test_quote):
    """Тест увеличения счетчика просмотров"""
    initial_views = test_quote.views
    client.get(reverse('quotes:random_quote'))
    test_quote.refresh_from_db()
    assert test_quote.views == initial_views + 1

@pytest.mark.django_db
def test_add_quote_get(client):
    """Тест страницы добавления цитаты (GET)"""
    response = client.get(reverse('quotes:add_quote'))
    assert response.status_code == 200
    assert "Добавить цитату" in response.content.decode()

@pytest.mark.django_db
def test_add_quote_post_valid(client):
    """Тест добавления цитаты (POST валидные данные)"""
    data = {
        'source_name': 'Новый источник',
        'source_type': 'Книга',
        'text': 'Новая уникальная цитата',
        'weight': '2'
    }
    response = client.post(reverse('quotes:add_quote'), data)
    assert response.status_code == 302
    assert Quote.objects.filter(text='Новая уникальная цитата').exists()

@pytest.mark.django_db
def test_add_quote_post_invalid(client):
    """Тест добавления цитаты (POST невалидные данные)"""
    data = {
        'source_name': '',
        'source_type': 'Книга',
        'text': '',
        'weight': '2'
    }
    response = client.post(reverse('quotes:add_quote'), data)
    assert response.status_code == 200  # form with errors
    assert "обязательное поле" in response.content.decode().lower()

@pytest.mark.django_db
def test_like_quote_functionality(client, test_quote):
    """Тест функциональности лайков"""
    # Первый лайк
    response = client.post(reverse('quotes:like_quote', args=[test_quote.id]))
    data = response.json()
    assert data['likes'] == 1
    assert data['dislikes'] == 0
    
    # Второй лайк (должен убрать лайк)
    response = client.post(reverse('quotes:like_quote', args=[test_quote.id]))
    data = response.json()
    assert data['likes'] == 0
    assert data['dislikes'] == 0

@pytest.mark.django_db
def test_dislike_quote_functionality(client, test_quote):
    """Тест функциональности дизлайков"""
    # Первый дизлайк
    response = client.post(reverse('quotes:dislike_quote', args=[test_quote.id]))
    data = response.json()
    assert data['likes'] == 0
    assert data['dislikes'] == 1
    
    # Второй дизлайк (должен убрать дизлайк)
    response = client.post(reverse('quotes:dislike_quote', args=[test_quote.id]))
    data = response.json()
    assert data['likes'] == 0
    assert data['dislikes'] == 0

@pytest.mark.django_db
def test_like_dislike_switch(client, test_quote):
    """Тест переключения между лайком и дизлайком"""
    # Сначала лайк
    client.post(reverse('quotes:like_quote', args=[test_quote.id]))
    test_quote.refresh_from_db()
    assert test_quote.likes == 1
    assert test_quote.dislikes == 0
    
    # Затем дизлайк (должен убрать лайк и поставить дизлайк)
    client.post(reverse('quotes:dislike_quote', args=[test_quote.id]))
    test_quote.refresh_from_db()
    assert test_quote.likes == 0
    assert test_quote.dislikes == 1

@pytest.mark.django_db
def test_top_quotes_page(client, test_quote):
    """Тест страницы топ цитат"""
    response = client.get(reverse('quotes:top_quotes'))
    assert response.status_code == 200
    assert "популярных" in response.content.decode().lower()

@pytest.mark.django_db
def test_stats_page(client, test_quote):
    """Тест страницы статистики"""
    response = client.get(reverse('quotes:stats'))
    assert response.status_code == 200
    assert "статистик" in response.content.decode().lower()

@pytest.mark.django_db
def test_quote_three_per_source_limit(test_source):
    """Тест ограничения на 3 цитаты на источник"""
    # Создаем 3 цитаты
    Quote.objects.create(text="Цитата 1", source=test_source, weight=1)
    Quote.objects.create(text="Цитата 2", source=test_source, weight=1)
    Quote.objects.create(text="Цитата 3", source=test_source, weight=1)
    
    # Попытка создать 4-ю должна вызвать ошибку
    with pytest.raises(Exception):
        Quote.objects.create(text="Цитата 4", source=test_source, weight=1)

@pytest.mark.django_db
def test_quote_unique_text(test_source):
    """Тест уникальности текста цитат"""
    Quote.objects.create(text="Уникальный текст", source=test_source, weight=1)
    
    # Попытка создать цитату с таким же текстом должна вызвать ошибку
    with pytest.raises(Exception):
        Quote.objects.create(text="Уникальный текст", source=test_source, weight=2)