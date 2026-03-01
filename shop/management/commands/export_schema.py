from django.core.management.base import BaseCommand
from django.db import connection
from pathlib import Path


class Command(BaseCommand):
    help = 'Export DB schema SQL and ER diagram HTML (print to PDF for ER)'

    def handle(self, *args, **options):
        base = Path(__file__).resolve().parent.parent.parent.parent
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name LIKE 'shop_%' ORDER BY name"
            )
            rows = cursor.fetchall()
        sql_lines = []
        for (sql,) in rows:
            if sql:
                sql_lines.append(sql + ';\n')
        sql_path = base / 'db_schema.sql'
        sql_path.write_text('\n'.join(sql_lines), encoding='utf-8')
        self.stdout.write(f'Wrote {sql_path}')
        tables = [
            ('shop_user', 'User', ['id', 'email', 'full_name', 'role', 'password', '...']),
            ('shop_category', 'Category', ['id', 'name']),
            ('shop_manufacturer', 'Manufacturer', ['id', 'name']),
            ('shop_supplier', 'Supplier', ['id', 'name']),
            ('shop_product', 'Product', ['id', 'article', 'name', 'category_id', 'manufacturer_id', 'supplier_id', 'price', 'unit', 'quantity', 'discount', 'photo']),
            ('shop_pickuppoint', 'PickupPoint', ['id', 'address']),
            ('shop_order', 'Order', ['id', 'number', 'order_date', 'delivery_date', 'pickup_point_id', 'user_id', 'client_name', 'code', 'status']),
            ('shop_orderitem', 'OrderItem', ['id', 'order_id', 'product_id', 'quantity']),
        ]
        links = [
            ('shop_product', 'category_id', 'shop_category', 'id'),
            ('shop_product', 'manufacturer_id', 'shop_manufacturer', 'id'),
            ('shop_product', 'supplier_id', 'shop_supplier', 'id'),
            ('shop_order', 'pickup_point_id', 'shop_pickuppoint', 'id'),
            ('shop_order', 'user_id', 'shop_user', 'id'),
            ('shop_orderitem', 'order_id', 'shop_order', 'id'),
            ('shop_orderitem', 'product_id', 'shop_product', 'id'),
        ]
        html = '''<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>ER-диаграмма</title>
<style>
table { border-collapse: collapse; margin: 20px; display: inline-block; vertical-align: top; }
th, td { border: 1px solid #000; padding: 4px 8px; text-align: left; }
th { background: #ddd; }
.attr { font-size: 12px; }
.fk { color: #00a; }
</style>
</head><body>
<h1>ER-диаграмма БД (Магазин обуви)</h1>
'''
        for tname, tlabel, attrs in tables:
            html += f'<table><tr><th>{tlabel}</th></tr>'
            for a in attrs:
                html += f'<tr><td class="attr">{a}</td></tr>'
            html += '</table>\n'
        html += '<p><strong>Связи (внешние ключи):</strong></p><ul>'
        for from_t, fk, to_t, pk in links:
            html += f'<li>{from_t}.{fk} → {to_t}.{pk}</li>'
        html += '</ul></body></html>'
        er_path = base / 'ER_diagram.html'
        er_path.write_text(html, encoding='utf-8')
        self.stdout.write(f'Wrote {er_path} (open in browser and Print to PDF for ER diagram)')
