from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Sum, F
from django.core.exceptions import ValidationError
import random
from .models import Quote, Source
from .forms import QuoteForm

def random_quote(request):
    """Обработчик для случайной цитаты"""
    quotes = list(Quote.objects.all())

    if not quotes:
        return render(request, 'quotes/random_quote.html', {'error': 'Цитаты пока не добавлены'})
    
    # выбор случайной цитаты с учтом веса
    weigts = [quote.weight for quote in quotes]
    selected_quote = random.choices(quotes, weights=weigts, k=1)[0]

    selected_quote.count_views += 1
    selected_quote.save()

    return render(request, 'quotes/random_quote.html', {'quote': selected_quote})

def add_quote(request):
    """Добавление цитаты"""

    if request.method == 'POST':
        form = QuoteForm(request.POST)
        if form.is_valid():
            try:
                # Получаем или создаем источник
                source_name = form.cleaned_data['source_name']
                source_type = form.cleaned_data['source_type']

                source, created = Source.objects.get_or_create(
                    name = source_name,
                    defaults = {'type': source_type}
                )

                #Проверка, что не больше 3х цитат
                if Quote.objects.filter(source=source).count() >= 3:
                    form.add_error('source_name', 'У этого источника уже 3 цитаты')
                    return render(request, 'quotes/add_quote.html', {'form': form})
                
                #СОздаем цитату 
                quote = form.save(commit=False)
                quote.source = source
                quote.save()

                return redirect('quotes:random_quote')
            
            except ValidationError as e:
                form.add_error(None, e.message)
    else:
        form = QuoteForm()

    return render(request, 'quotes/add_quote.html', {'form': form})

def likes_quote(request, quote_id):
    """Лайк цитаты"""

    if request.method == 'POST':
        quote = get_object_or_404(Quote, id = quote_id)
        quote.likes += 1
        quote.save()
        return JsonResponse({'likes': quote.likes, 'dislikes': quote.dislikes})
    return JsonResponse({'error': 'Invalid request'}, status = 400)

def dislikes_quote(request, quote_id):
    """Дизлайк цитаты"""

    if request.method == 'POST':
        quote = get_object_or_404(Quote, id = quote_id)
        quote.dislikes += 1
        quote.save()
        return JsonResponse({'likes': quote.likes, 'dislikes': quote.dislikes})
    return JsonResponse({'error': 'Invalid request'}, status = 400)

def top_quotes(request):
    """10 популярных цитат по лайкам"""
    top_quotes = Quote.objects.annotate(
        rating = F('likes') - F('dislikes')).order_by('-likes')[:10]
    return render(request, 'quotes/top_quotes.html', {'quotes': top_quotes})

def quote_stats(request):
    """Просто статистика"""
    stats = {
        'total_quotes': Quote.objects.count(),
        'total_views': Quote.objects.aggregate(Sum('count_views'))['count_views__sum'] or 0,
        'total_likes': Quote.objects.aggregate(Sum('likes'))['likes__sum'] or 0,
        'total_dislikes': Quote.objects.aggregate(Sum('dislikes'))['dislikes__sum'] or 0,
    }

    return render(request, 'quotes/stats.html', {'stats': stats})
