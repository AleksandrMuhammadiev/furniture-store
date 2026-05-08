from django.urls import path
from .views import *

urlpatterns = [
    path('', ProductListView.as_view(), name='main'),
    path('product/<slug:slug>/', ProductDetail.as_view(), name='product'),
    path('authentication/', user_login, name='auth'),
    path('logout/', user_logout, name='logout'),
    path('register/', register_user, name='register'),
    path('category/<slug:slug>/', ProductByCategory.as_view(), name='category'),
    path('sales/', SalesProducts.as_view(), name='sales'),
    path('save_favorite/', save_favorite_product, name='add_favourite'),
    path('favorites/', FavoriteListView.as_view(), name='my_favorite'),
    path('add_or_del/', add_or_delete_product, name='action'),
    path('my_cart/', my_cart_view, name='my_cart'),
    path('checkout/', checkout_view, name='checkout'),
    path('payment/', create_checkout_session, name='payment'),
    path('success/', success_payment, name='success'),
    path('profile/', profile_customer, name='profile'),
    path('send_mail/', send_mail_to_customer, name='send_mail'),
]