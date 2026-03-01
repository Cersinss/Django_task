from django import forms
from django.core.exceptions import ValidationError
from .models import Product, Category, Manufacturer, Supplier
import os
from PIL import Image
from django.conf import settings


class LoginForm(forms.Form):
    email = forms.EmailField(label='Логин', widget=forms.EmailInput(attrs={'autofocus': True}))
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            'article', 'name', 'category', 'description', 'manufacturer', 'supplier',
            'price', 'unit', 'quantity', 'discount', 'photo'
        ]
        widgets = {
            'article': forms.TextInput(attrs={'readonly': True, 'class': 'readonly'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }

    photo_file = forms.ImageField(
        label='Фото товара',
        required=False,
        widget=forms.FileInput(attrs={'accept': 'image/*'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        instance = kwargs.get('instance')
        if instance:
            self.fields['article'].disabled = True
        else:
            self.fields['article'].widget.attrs.pop('readonly', None)
            self.fields['article'].required = True

    def clean_price(self):
        value = self.cleaned_data.get('price')
        if value is not None and value < 0:
            raise ValidationError('Цена не может быть отрицательной.')
        return value

    def clean_quantity(self):
        value = self.cleaned_data.get('quantity')
        if value is not None and value < 0:
            raise ValidationError('Количество не может быть отрицательным.')
        return value

    def save(self, commit=True):
        instance = super().save(commit=commit)
        photo_file = self.cleaned_data.get('photo_file')
        if photo_file and instance:
            media_dir = settings.MEDIA_ROOT / 'products'
            media_dir.mkdir(parents=True, exist_ok=True)
            ext = os.path.splitext(photo_file.name)[1] or '.jpg'
            new_name = f'product_{instance.pk}{ext}'
            path = media_dir / new_name
            img = Image.open(photo_file)
            img = img.convert('RGB')
            img.thumbnail((300, 200), Image.Resampling.LANCZOS)
            img.save(path, 'JPEG', quality=85)
            old_path = instance.photo
            instance.photo = f'products/{new_name}'
            if old_path and old_path.startswith('products/'):
                old_full = settings.MEDIA_ROOT / old_path
                if old_full.exists():
                    try:
                        old_full.unlink()
                    except OSError:
                        pass
            instance.save(update_fields=['photo'])
        return instance
