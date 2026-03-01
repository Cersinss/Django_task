from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_CLIENT = 'client'
    ROLE_MANAGER = 'manager'
    ROLE_ADMIN = 'admin'
    ROLE_CHOICES = [
        (ROLE_CLIENT, 'Авторизированный клиент'),
        (ROLE_MANAGER, 'Менеджер'),
        (ROLE_ADMIN, 'Администратор'),
    ]
    username = None
    email = models.EmailField('Логин', unique=True)
    full_name = models.CharField('ФИО', max_length=255)
    role = models.CharField('Роль', max_length=20, choices=ROLE_CHOICES)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name', 'role']

    class Meta:
        db_table = 'shop_user'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'


class Category(models.Model):
    name = models.CharField('Категория товара', max_length=255, unique=True)

    class Meta:
        db_table = 'shop_category'
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Manufacturer(models.Model):
    name = models.CharField('Производитель', max_length=255, unique=True)

    class Meta:
        db_table = 'shop_manufacturer'
        verbose_name = 'Производитель'
        verbose_name_plural = 'Производители'

    def __str__(self):
        return self.name


class Supplier(models.Model):
    name = models.CharField('Поставщик', max_length=255, unique=True)

    class Meta:
        db_table = 'shop_supplier'
        verbose_name = 'Поставщик'
        verbose_name_plural = 'Поставщики'

    def __str__(self):
        return self.name


class Product(models.Model):
    article = models.CharField('Артикул', max_length=50, unique=True, db_index=True)
    name = models.CharField('Наименование товара', max_length=255)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products', verbose_name='Категория')
    description = models.TextField('Описание товара', blank=True)
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.PROTECT, related_name='products', verbose_name='Производитель')
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='products', verbose_name='Поставщик')
    price = models.DecimalField('Цена', max_digits=12, decimal_places=2)
    unit = models.CharField('Единица измерения', max_length=50)
    quantity = models.PositiveIntegerField('Кол-во на складе', default=0)
    discount = models.PositiveSmallIntegerField('Действующая скидка', default=0)
    photo = models.CharField('Фото', max_length=255, blank=True)

    class Meta:
        db_table = 'shop_product'
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['article']

    def __str__(self):
        return f'{self.article} {self.name}'

    def get_final_price(self):
        from decimal import Decimal
        if self.discount <= 0:
            return self.price
        return (self.price * Decimal(100 - self.discount) / 100).quantize(Decimal('0.01'))


class PickupPoint(models.Model):
    address = models.CharField('Адрес пункта выдачи', max_length=500)

    class Meta:
        db_table = 'shop_pickuppoint'
        verbose_name = 'Пункт выдачи'
        verbose_name_plural = 'Пункты выдачи'

    def __str__(self):
        return self.address


class Order(models.Model):
    number = models.PositiveIntegerField('Номер заказа', unique=True)
    order_date = models.DateField('Дата заказа')
    delivery_date = models.DateField('Дата доставки')
    pickup_point = models.ForeignKey(PickupPoint, on_delete=models.PROTECT, related_name='orders', verbose_name='Пункт выдачи')
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='orders', verbose_name='Клиент', null=True, blank=True)
    client_name = models.CharField('ФИО клиента', max_length=255, blank=True)
    code = models.PositiveIntegerField('Код для получения')
    status = models.CharField('Статус заказа', max_length=100)

    class Meta:
        db_table = 'shop_order'
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-order_date']

    def __str__(self):
        return f'Заказ №{self.number}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name='Заказ')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='order_items', verbose_name='Товар')
    quantity = models.PositiveIntegerField('Количество')

    class Meta:
        db_table = 'shop_orderitem'
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'
        unique_together = [['order', 'product']]

    def __str__(self):
        return f'{self.order} - {self.product} x{self.quantity}'
