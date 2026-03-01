import os
from datetime import date, datetime
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.conf import settings
from django.db import transaction
import openpyxl

from shop.models import User, Category, Manufacturer, Supplier, Product, PickupPoint, Order, OrderItem


def to_date(v):
    if v is None:
        return date.today()
    try:
        if isinstance(v, date) and not isinstance(v, datetime):
            return v
        if isinstance(v, datetime):
            return v.date()
        if isinstance(v, str):
            from datetime import datetime as dt
            return dt.strptime(v.strip(), '%d.%m.%Y').date()
    except (ValueError, TypeError, AttributeError):
        pass
    return date.today()

IMPORT_DIR = os.path.join(settings.BASE_DIR, 'Прил_ОЗ_КОД 09.02.07-2-2026', 'БУ', 'Модуль 1', 'import')
ROLE_MAP = {
    'Администратор': User.ROLE_ADMIN,
    'Менеджер': User.ROLE_MANAGER,
    'Авторизированный клиент': User.ROLE_CLIENT,
}


class Command(BaseCommand):
    help = 'Import data from xlsx files in Прил_ОЗ_КОД 09.02.07-2-2026/БУ/Модуль 1/import'

    def add_arguments(self, parser):
        parser.add_argument('--clear', action='store_true', help='Clear existing data before import')

    @transaction.atomic
    def handle(self, *args, **options):
        if not os.path.isdir(IMPORT_DIR):
            self.stderr.write(self.style.ERROR(f'Import directory not found: {IMPORT_DIR}'))
            return
        if options.get('clear'):
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            Product.objects.all().delete()
            User.objects.all().delete()
            PickupPoint.objects.all().delete()
            Category.objects.all().delete()
            Manufacturer.objects.all().delete()
            Supplier.objects.all().delete()
        self.import_pickup_points()
        self.import_users()
        self.import_products()
        self.import_orders()
        self.stdout.write(self.style.SUCCESS('Import completed'))

    def import_pickup_points(self):
        path = os.path.join(IMPORT_DIR, 'Пункты выдачи_import.xlsx')
        if not os.path.isfile(path):
            return
        wb = openpyxl.load_workbook(path)
        ws = wb.active
        for row in ws.iter_rows(min_row=1, values_only=True):
            addr = row[0] if row[0] else ''
            if isinstance(addr, str) and addr.strip():
                PickupPoint.objects.get_or_create(address=addr.strip())
        needed = 11
        created = PickupPoint.objects.count()
        for i in range(created, needed):
            PickupPoint.objects.get_or_create(address=f'Пункт выдачи {i+1}', defaults={})

    def import_users(self):
        path = os.path.join(IMPORT_DIR, 'user_import.xlsx')
        if not os.path.isfile(path):
            return
        wb = openpyxl.load_workbook(path)
        ws = wb.active
        for row in ws.iter_rows(min_row=2, values_only=True):
            role_str, full_name, email, password = (row[0], row[1], row[2], row[3]) if len(row) >= 4 else (None, None, None, None)
            if not email or not isinstance(email, str):
                continue
            role = ROLE_MAP.get(role_str, User.ROLE_CLIENT)
            User.objects.get_or_create(
                email=email.strip(),
                defaults={
                    'full_name': (full_name or '').strip(),
                    'role': role,
                }
            )
            u = User.objects.get(email=email.strip())
            u.set_password(password if password else '')
            u.save()

    def import_products(self):
        path = os.path.join(IMPORT_DIR, 'Tovar.xlsx')
        if not os.path.isfile(path):
            return
        wb = openpyxl.load_workbook(path)
        ws = wb.active
        for row in ws.iter_rows(min_row=2, values_only=True):
            if len(row) < 11 or not row[0]:
                continue
            article = str(row[0]).strip()
            name = str(row[1] or '').strip()
            unit = str(row[2] or '').strip()
            price = Decimal(str(row[3] or 0))
            supplier_name = str(row[4] or '').strip()
            manufacturer_name = str(row[5] or '').strip()
            category_name = str(row[6] or '').strip()
            discount = int(row[7] or 0)
            quantity = int(row[8] or 0)
            description = str(row[9] or '').strip()
            photo = str(row[10] or '').strip() if row[10] else ''
            if not category_name:
                continue
            cat, _ = Category.objects.get_or_create(name=category_name)
            mfr, _ = Manufacturer.objects.get_or_create(name=manufacturer_name or 'Не указан')
            sup, _ = Supplier.objects.get_or_create(name=supplier_name or 'Не указан')
            Product.objects.update_or_create(
                article=article,
                defaults={
                    'name': name,
                    'category': cat,
                    'description': description,
                    'manufacturer': mfr,
                    'supplier': sup,
                    'price': price,
                    'unit': unit,
                    'quantity': max(0, quantity),
                    'discount': max(0, discount),
                    'photo': photo,
                }
            )

    def import_orders(self):
        path = os.path.join(IMPORT_DIR, 'Заказ_import.xlsx')
        if not os.path.isfile(path):
            return
        wb = openpyxl.load_workbook(path)
        ws = wb.active
        for row in ws.iter_rows(min_row=2, values_only=True):
            if len(row) < 8 or row[0] is None:
                continue
            number = int(row[0])
            article_list_str = str(row[1] or '')
            order_date = to_date(row[2])
            delivery_date = to_date(row[3])
            pickup_id = int(row[4]) if row[4] is not None else 1
            client_name = str(row[5] or '').strip()
            code = int(row[6]) if row[6] is not None else 0
            status = str(row[7] or '').strip()
            try:
                pickup = PickupPoint.objects.get(pk=pickup_id)
            except PickupPoint.DoesNotExist:
                pickup = PickupPoint.objects.first()
            user = None
            try:
                user = User.objects.get(full_name=client_name, role=User.ROLE_CLIENT)
            except User.DoesNotExist:
                pass
            except User.MultipleObjectsReturned:
                user = User.objects.filter(full_name=client_name, role=User.ROLE_CLIENT).first()
            order, _ = Order.objects.update_or_create(
                number=number,
                defaults={
                    'order_date': order_date,
                    'delivery_date': delivery_date,
                    'pickup_point': pickup,
                    'user': user,
                    'client_name': client_name,
                    'code': code,
                    'status': status,
                }
            )
            OrderItem.objects.filter(order=order).delete()
            for part in article_list_str.split(','):
                part = part.strip()
                if not part:
                    continue
                tokens = part.split()
                if len(tokens) >= 2:
                    art = tokens[0].strip()
                    qty = int(tokens[1]) if tokens[1].isdigit() else 1
                    try:
                        product = Product.objects.get(article=art)
                        OrderItem.objects.create(order=order, product=product, quantity=qty)
                    except Product.DoesNotExist:
                        pass
                elif len(tokens) == 1 and tokens[0]:
                    try:
                        product = Product.objects.get(article=tokens[0])
                        OrderItem.objects.create(order=order, product=product, quantity=1)
                    except Product.DoesNotExist:
                        pass
