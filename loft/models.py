from django.contrib.auth.models import User
from django.db import models

# Create your models here.
from django.urls import reverse


class Category(models.Model):
    title = models.CharField(max_length=100, verbose_name='Название категории')
    icon = models.ImageField(upload_to='icons/', null=True, blank=True, verbose_name='иконка')
    slug = models.SlugField(unique=True, null=True, verbose_name='Слаг категории')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True,
                               related_name='subcategories', verbose_name='Родитель')

    def get_absolute_url(self):
        return reverse('category', kwargs={'slug': self.slug})

    def get_icon(self):
        if self.icon:
            try:
                return self.icon.url
            except:
                return '-'
        else:
            return '-'

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Категорию'
        verbose_name_plural = 'Категории'


class Product(models.Model):
    title = models.CharField(max_length=100, verbose_name='Название товара')
    slug = models.SlugField(unique=True, null=True, verbose_name='Слаг товара')
    description = models.TextField(verbose_name='Описание товара')
    price = models.IntegerField(verbose_name='Цена товара', default=0)
    quantity = models.IntegerField(verbose_name='Количество', default=10)
    color_name = models.CharField(max_length=100, verbose_name='Цвет', default='Белый')
    color_code = models.CharField(max_length=100, verbose_name='Код цвета', default='#ffffff')
    width = models.IntegerField(verbose_name='Ширина', default=10)
    length = models.IntegerField(verbose_name='Глубина', default=10)
    height = models.IntegerField(verbose_name='Высота', default=10)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    update_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')
    discount = models.IntegerField(default=0, verbose_name='Скидка')
    category = models.ForeignKey(Category, on_delete=models.CASCADE,
                                 related_name='products', verbose_name='Категория товара')
    model_product = models.ForeignKey('ModelProduct', on_delete=models.CASCADE, verbose_name='Модель')

    def get_absolute_url(self):
        return reverse('product', kwargs={'slug': self.slug})

    # Метод для получения цена со скидкой или без
    def get_price(self):
        if self.discount:
            p = self.price - (int(self.price * self.discount / 100))
        else:
            p = self.price

        return p

    def get_photo(self):
        if self.images:
            try:
                return self.images.first().image.url
            except:
                return ''
        else:
            return '-'

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'


class ImageProduct(models.Model):
    image = models.ImageField(upload_to='images/', verbose_name='Фото товара')
    product = models.ForeignKey(Product, on_delete=models.CASCADE,
                                related_name='images', verbose_name='Товар')

    def __str__(self):
        return f'Фото товара {self.product.title}'

    class Meta:
        verbose_name = 'Фото'
        verbose_name_plural = 'Фото товаров'


class ModelProduct(models.Model):
    title = models.CharField(max_length=100, verbose_name='Название модели')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Модель'
        verbose_name_plural = 'Модели'


class FavoriteProduct(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')

    def __str__(self):
        return f'Товар {self.product.title} пользователя {self.user.username}'

    class Meta:
        verbose_name = 'Избранное'
        verbose_name_plural = 'Избранные товары'


# ----------------------------------------------------------

class Customer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name='Пользователь')
    phone = models.CharField(max_length=50, verbose_name='Номер телефона')
    region = models.CharField(max_length=150, verbose_name='Регион', null=True, blank=True, default='Не указано')
    city = models.CharField(max_length=150, verbose_name='Город', null=True, blank=True, default='Не указано')
    street = models.CharField(max_length=150, verbose_name='Улица', null=True, blank=True, default='Не указано')
    home = models.CharField(max_length=150, verbose_name='Дом/Копус', null=True, blank=True, default='Не указано')
    flat = models.CharField(max_length=150, verbose_name='Квартира номер', null=True, blank=True, default='Не указано')

    def __str__(self):
        return f'Покупатель {self.user.first_name} {self.user.last_name}'

    class Meta:
        verbose_name = 'Покупателя'
        verbose_name_plural = 'Покупатели'


class Cart(models.Model):  # Корзина
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, verbose_name='Покупатель')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    def __str__(self):
        return f'Корзина покупателя {self.customer.user.first_name} №{self.pk}'

    class Meta:
        verbose_name = 'Корзину'
        verbose_name_plural = 'Корзины покупателей'

    # Реализовать методы для подсч  та заказа
    @property
    def get_cart_price(self):
        cart_products = self.cartproduct_set.all()
        total_price = sum([i.get_total_price for i in cart_products])  # [20000, 15000] 35000
        return total_price

    @property
    def get_quantity_cart(self):
        cart_products = self.cartproduct_set.all()
        total_quantity = sum([i.quantity for i in cart_products])  # [2, 1]
        return total_quantity


class CartProduct(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name='Товар')
    quantity = models.IntegerField(default=0, verbose_name='В количестве')
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, verbose_name='Корзина')
    added_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата добавления')
    update_at = models.DateTimeField(auto_now=True, verbose_name='Дата изменения')

    @property
    def get_total_price(self):
        return self.quantity * self.product.get_price()

    @property
    def get_old_total_price(self):
        return self.quantity * self.product.price

    def __str__(self):
        return f'Товар {self.product.title} корзины №{self.cart.pk}'

    class Meta:
        verbose_name = 'Товар в корзину'
        verbose_name_plural = 'Товары корзины'


class ShippingAddress(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, verbose_name='Покупатель')
    phone = models.CharField(max_length=50, verbose_name='Номер телефона получателя')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата оформления доставки')
    comment = models.CharField(max_length=300, default='Отсутствует', null=True, blank=True,
                               verbose_name='Комментарий к заказу')
    street = models.CharField(max_length=150, verbose_name='Улица')
    home = models.CharField(max_length=150, verbose_name='Номер дома')
    flat = models.CharField(max_length=150, verbose_name='Квартира №', default='Отсутствует', null=True, blank=True)
    region = models.ForeignKey('Region', on_delete=models.CASCADE, verbose_name='Регион')
    city = models.ForeignKey('City', on_delete=models.CASCADE, verbose_name='Город')
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, verbose_name='Корзина', related_name='shippings')

    def __str__(self):
        return f'Доставка покупателя {self.customer.user.username}'

    class Meta:
        verbose_name = 'Адрес доставки'
        verbose_name_plural = 'Адреса доставок'


class Region(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название региона')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Регион'
        verbose_name_plural = 'Регионы'


class City(models.Model):
    name = models.CharField(max_length=200, verbose_name='Название города')
    region = models.ForeignKey(Region, on_delete=models.CASCADE, related_name='cities', verbose_name='Регион')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Город'
        verbose_name_plural = 'Города'


class Order(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.SET_NULL, null=True, verbose_name='Покупатель')
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, verbose_name='Корзина')
    shipping = models.OneToOneField(ShippingAddress, on_delete=models.CASCADE,
                                    verbose_name='Адрес доставки', related_name='order')
    price = models.IntegerField(default=0, verbose_name='Сумма заказа')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата заказа')
    completed = models.BooleanField(default=False)

    def __str__(self):
        return f'Заказ № {self.pk} покупателю {self.customer.user.username}'

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'


class OrderProduct(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CharField, verbose_name='Заказ', related_name='order_products')
    name = models.CharField(max_length=300, verbose_name='Название товара')
    quantity = models.IntegerField(default=0, verbose_name='В количестве')
    price = models.IntegerField(default=0, verbose_name='Цена товара')
    slug = models.CharField(max_length=300, verbose_name='Слаг товара')
    total_price = models.IntegerField(default=0, verbose_name='На сумму в кол-ве')
    photo = models.ImageField(upload_to='images/', verbose_name='Фото товара')



    def __str__(self):
        return f'Товар {self.name} заказа №: {self.order.pk}'

    class Meta:
        verbose_name = 'Товар в заказ'
        verbose_name_plural = 'Товары заказов'


