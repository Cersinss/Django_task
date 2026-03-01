from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('orders/', views.OrderListView.as_view(), name='order_list'),
    path('product/add/', views.product_create, name='product_add'),
    path('product/<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('product/<int:pk>/delete/', views.product_delete, name='product_delete'),
]
