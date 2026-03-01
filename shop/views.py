from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.views import LoginView as AuthLoginView
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy, reverse
from django.http import HttpResponseForbidden, JsonResponse
from django.db.models import Q
from django.utils.decorators import method_decorator
from django.views import View

from .models import User, Product, Order
from .forms import LoginForm, ProductForm


def get_user_role(user):
    if not user or not user.is_authenticated:
        return 'guest'
    return getattr(user, 'role', 'guest')


def role_required(*roles):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Для доступа необходимо войти в систему.')
                return redirect('shop:login')
            if get_user_role(request.user) not in roles:
                messages.error(request, 'Недостаточно прав для выполнения действия.')
                return redirect('shop:product_list')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


class CustomLoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('shop:product_list')
        return render(request, 'shop/login.html', {'form': LoginForm()})

    def post(self, request):
        form = LoginForm(request.POST)
        if not form.is_valid():
            messages.error(request, 'Введите логин и пароль.')
            return render(request, 'shop/login.html', {'form': form})
        email = form.cleaned_data.get('email')
        password = form.cleaned_data.get('password')
        user = authenticate(request, username=email, password=password)
        if user is None:
            messages.error(request, 'Неверный логин или пароль.')
            return render(request, 'shop/login.html', {'form': form})
        login(request, user)
        return redirect('shop:product_list')


def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы.')
    return redirect('shop:login')


class ProductListView(ListView):
    model = Product
    template_name = 'shop/product_list.html'
    context_object_name = 'products'
    paginate_by = 50

    def get_queryset(self):
        qs = Product.objects.select_related('category', 'manufacturer', 'supplier')
        role = get_user_role(self.request.user)
        if role in ('manager', 'admin'):
            search = (self.request.GET.get('search') or '').strip()
            if search:
                qs = qs.filter(
                    Q(article__icontains=search) |
                    Q(name__icontains=search) |
                    Q(description__icontains=search) |
                    Q(category__name__icontains=search) |
                    Q(manufacturer__name__icontains=search) |
                    Q(supplier__name__icontains=search) |
                    Q(unit__icontains=search)
                )
            supplier_id = self.request.GET.get('supplier')
            if supplier_id and supplier_id != '':
                qs = qs.filter(supplier_id=int(supplier_id))
            sort = self.request.GET.get('sort', '')
            if sort == 'quantity_asc':
                qs = qs.order_by('quantity')
            elif sort == 'quantity_desc':
                qs = qs.order_by('-quantity')
            else:
                qs = qs.order_by('article')
        else:
            qs = qs.order_by('article')
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['role'] = get_user_role(self.request.user)
        ctx['suppliers'] = list(
            Product.objects.values_list('supplier_id', 'supplier__name').distinct()
        )
        from .models import Supplier
        ctx['supplier_list'] = [('', 'Все поставщики')] + [
            (str(s.id), s.name) for s in Supplier.objects.order_by('name')
        ]
        ctx['current_search'] = self.request.GET.get('search', '')
        ctx['current_supplier'] = self.request.GET.get('supplier', '')
        ctx['current_sort'] = self.request.GET.get('sort', '')
        return ctx


class OrderListView(ListView):
    model = Order
    template_name = 'shop/order_list.html'
    context_object_name = 'orders'

    @method_decorator(login_required)
    @method_decorator(role_required('manager', 'admin'))
    def dispatch(self, *args, **kwargs):
        return super().dispatch(*args, **kwargs)

    def get_queryset(self):
        return Order.objects.select_related('pickup_point', 'user').prefetch_related('items__product').order_by('-order_date')


@login_required
@role_required('admin')
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Товар «{product.name}» успешно добавлен.')
            return redirect('shop:product_list')
        messages.error(request, 'Исправьте ошибки в форме.')
    else:
        form = ProductForm()
    return render(request, 'shop/product_form.html', {'form': form, 'title': 'Добавление товара'})


@login_required
@role_required('admin')
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'Товар «{product.name}» сохранён.')
            return redirect('shop:product_list')
        messages.error(request, 'Исправьте ошибки в форме.')
    else:
        form = ProductForm(instance=product)
    return render(request, 'shop/product_form.html', {'form': form, 'product': product, 'title': 'Редактирование товара'})


@login_required
@role_required('admin')
def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if product.order_items.exists():
        messages.error(request, 'Невозможно удалить товар: он присутствует в заказе.')
        return redirect('shop:product_list')
    if request.method == 'POST':
        name = product.name
        product.delete()
        messages.success(request, f'Товар «{name}» удалён.')
        return redirect('shop:product_list')
    return render(request, 'shop/product_confirm_delete.html', {'product': product})
