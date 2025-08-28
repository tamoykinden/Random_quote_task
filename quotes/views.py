from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Count, Sum, F
from django.core.exceptions import ValidationError
import random
from .models import Quote, Source
from .forms import QuoteForm, SourceForm

def random_quote(request):
    """Обработчик для случайной цитаты"""
    quotes = list(Quote.objects.all())

    if not quotes:
        return render(request, 'quotes/random_quote.html', {'error': 'Цитаты пока не добавлены'})
    
    # выбор случайной цитаты с учтом веса
    weigts = [quote.weight for quote in quotes]
    selected_quote = random.choices(quotes, weights=weigts, k=1)[0]

    selected_quote.count_view += 1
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

                return redirect('random_quote')
            
            except ValidationError as e:
                form.add_error(None, e.message)
    else:
        form = QuoteForm()

    return render(request, 'quotes/add_quote.html', {'form': form})

