from django import forms
from .models import Quote, Source

# Специальный класс Django для создания форм, которые связаны с моделями
class SourceForm(forms.ModelForm):
    # Внутренний класс метаданных для передачи доп.ифнормации форме
    class Meta:
        model = Source
        # список полей моделли, которые должны быть включены
        fields = ['name', 'type']
        # словарь для кастомизации элементов HTML полей формы, виджет - django-компонент, который отвечает за отображение html-полей и обработку ввода данных
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}), # TextInput - создает HTML-тег <input type='text>
            'type': forms.Select(attrs={'class': 'form-control'}), # создает тег Select
        }
class QuoteForm(forms.ModelForm):
    # 2 доп поля source_name и source-type
    source_name = forms.CharField(max_length=150, label='Источник', widgets = forms.TextInput(attrs={'class': 'form-control'}))
    source_type = forms.ChoiceField(choices=Source._meta.get_field('type').choices, # -meta - доступ к мета информации, get_field - получаем поле type, .choises - список choises из этого поля
    label = 'Тип источника',
    widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Quote
        fields = ['text', 'weight']
        widgets = {
            'text': forms.Textarea(attrs={ # создает 'textarea вместо <input type='text>
                'class': 'form-control',
                'rows': 3, #высота текстовго поля
                'placeholder': 'Введите текст цитаты' # подсказка
            }),
            'weight': forms.NumberInput(attrs={ # <input type='number'>
                'class': 'form-control',
                'min': 1,
                'value': 1 #по умолчанию
            }),
        }
    def clean(self): #валидация
        cleaned_data = super().clean() #clean() для стандартной валидации всей формы
        source_name = cleaned_data.get('source_name')
        source_name = cleaned_data.get('source_type') #очищенные поля
        text = cleaned_data.get('text')

        # проверка на дубликаты
        if Quote.objects.filter(text=text).exists():
            raise forms.ValidationError('Цитата уже существует')
        return cleaned_data