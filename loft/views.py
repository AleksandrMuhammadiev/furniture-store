from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.urls import reverse

from .models import Category, Product, FavoriteProduct, Customer, Cart, Region, Order, OrderProduct
from django.views.generic import ListView, DetailView
from .forms import LoginForm, RegisterForm, ShippingForm, EditAccountForm, EditCustomerForm
from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from .utils import CartForAuthenticatedUser, get_cart_info
from django.contrib import messages
from store.settings import  EMAIL_HOST_USER
import stripe

# Create your views here.

class ProductListView(ListView):
    model = Product
    context_object_name = 'categories'
    template_name = 'loft/index.html'
    extra_context = {'title': 'LOFT МЕБЕЛЬ'}
    ordering = '-created_at'

    def get_queryset(self):
        categories = Category.objects.filter(parent=None)
        return categories




class ProductDetail(DetailView):
    model = Product
    context_object_name = 'product'

    def get_context_data(self, **kwargs):
        context = super().get_context_data()
        product = Product.objects.get(slug=self.kwargs['slug'])
        same_products = Product.objects.filter(category=product.category).exclude(
            slug=product.slug).order_by('-created_at')

        context['title'] = product.title
        context['same_products'] = same_products
        return context



def user_login(request):
    if request.user.is_authenticated:
        return redirect('main')
    else:
        if request.method == 'POST':
            log_form = LoginForm(data=request.POST)
            if log_form.is_valid():
                user = log_form.get_user()
                if user:
                    login(request, user)
                    messages.success(request, 'Успешно')
                    return redirect('main')

            messages.error(request, 'Не верный логин или пароль')

        else:
            log_form = LoginForm()

        context = {
            'log_form': log_form,
            'reg_form': RegisterForm(),
            'title': 'Авторизация'
        }

        return render(request, 'loft/auth.html', context)



def user_logout(request):
    if request.user.is_authenticated:
        logout(request)

    return redirect('main')



def register_user(request):
    if request.user.is_authenticated:
        return redirect('main')
    else:
        if request.method == 'POST':
            form = RegisterForm(data=request.POST)
            phone = request.POST.get('phone')
            if form.is_valid():
                user = form.save()
                customer = Customer.objects.create(user=user, phone=phone)  # Создаём покупателя
                customer.save()
                cart = Cart.objects.create(customer=customer)  # Для полкупателя создаём корзину
                cart.save()
            else:
                for field in form.errors:
                    messages.error(request, form.errors[field].as_text())

                return redirect('auth')


            return redirect('auth')



# Вьюшка для старницы категории
class ProductByCategory(ListView):
    model = Product
    context_object_name = 'products'
    template_name = 'loft/category.html'
    paginate_by = 8

    def get_queryset(self):
        cat = self.request.GET.get('cat')
        model_p = self.request.GET.get('model_p')
        f_rom = self.request.GET.get('from')
        to = self.request.GET.get('to')

        category = Category.objects.get(slug=self.kwargs['slug'])
        subcategories = category.subcategories.all()
        products = Product.objects.filter(category__in=subcategories).order_by('-created_at')

        if cat:
            products= products.filter(category__title=cat)

        if model_p:
            products = products.filter(model_product__title=model_p)

        if f_rom:
            products = [i for i in products if int(i.price) >= int(f_rom)]
        if to:
            products = [i for i in products if int(i.price) <= int(to)]

        return products

    def get_context_data(self, *, object_list=None, **kwargs):
        context = super().get_context_data()
        category = Category.objects.get(slug=self.kwargs['slug'])

        products = Product.objects.filter(category__title=self.request.GET.get('cat')).order_by('-created_at')
        context['title'] = category.title
        context['subcategories'] = category.subcategories.all()
        context['model_products'] = list( set([i.model_product for i in products]) )
        context['prices'] = [i for i in range(500, 120500, 500)]
        context['query'] = self.request.GET

        return context



class SalesProducts(ListView):
    model = Product
    context_object_name = 'products'
    template_name = 'loft/category.html'
    extra_context = {
        'title': 'Товары по акции'
    }

    def get_queryset(self):
        products = Product.objects.filter(discount__gt=0).order_by('-discount')
        return products


@login_required(login_url='auth')  # Декоратер проверит на Авторизацию полльзователя
def save_favorite_product(request):
    user = request.user
    if request.method == 'POST':
        pk = request.POST.get('product_id')
        print(pk, '++++++++++++++++++++++')
        product = Product.objects.get(pk=pk)
        favorites = FavoriteProduct.objects.filter(user=user)  # Список избранного пользователя

        if product in [i.product for i in favorites]:
            fav = FavoriteProduct.objects.get(product=product, user=user)
            fav.delete()
        else:
            FavoriteProduct.objects.create(product=product, user=user)
            messages.success(request, 'Товар добавлен в избранное')

        next_page = request.META.get('HTTP_REFERER', 'main')
        return redirect(next_page)




class FavoriteListView(LoginRequiredMixin, ListView):
    model = FavoriteProduct
    context_object_name = 'favorites'
    template_name = 'loft/favorite.html'
    login_url = 'auth'
    extra_context = {
        'title': 'Избранное'
    }

    def get_queryset(self):
        favorites = FavoriteProduct.objects.filter(user=self.request.user)
        favorites = [i.product for i in favorites]
        return favorites

# ==============================  Вьюшки для работы с корзиной ===================
@login_required(login_url='login')
def add_or_delete_product(request ):
    if request.method == 'POST':
        slug = request.POST.get('product_slug')
        action = request.POST.get('action')
        user_cart = CartForAuthenticatedUser(request, slug, action)
        next_page = request.META.get('HTTP_REFERER', 'main')
        return redirect(next_page)


@login_required(login_url='auth')
def my_cart_view(request):
    cart_info = get_cart_info(request)  # Функция венёт информацию о корзине
    cart_products = cart_info['cart_products']

    context = {
        'title': 'Ваша корзина',
        'cart_total_price': cart_info['cart_total_price'],
        'cart_total_products': cart_info['cart_total_products'],
        'cart_products': cart_products
    }
    return render(request, 'loft/my_cart.html', context)


@login_required(login_url='auth')
def checkout_view(request):
    cart_info = get_cart_info(request)
    if cart_info['cart_products']:
        regions = Region.objects.all()
        dict_city = {i.pk: [[j.name, j.pk] for j in i.cities.all()] for i in regions}

        context = {
            'title': 'Оформление заказа',
            'cart': cart_info['cart'],
            'items': cart_info['cart_products'],
            'form': ShippingForm(),
            'dict_city': dict_city
        }

        return render(request, 'loft/checkout.html', context)

    else:
        return redirect('main')


# Функция оплаты
@login_required(login_url='auth')
def create_checkout_session(request):
    stripe.api_key = ''
    if request.method == 'POST':
        cart_info = get_cart_info(request)

        # Логика совершения оплаты
        total_price = cart_info['cart_total_price']
        session = stripe.checkout.Session.create(
            line_items=[{
                'price_data': {
                    'currency': 'rub',
                    'product_data': {'name': 'Товары магазина LOFT'},
                    'unit_amount': int(total_price) * 100
                },
                'quantity': 1
            }],
            mode='payment',
            success_url=request.build_absolute_uri(reverse('success')),
            cancel_url=request.build_absolute_uri(reverse('checkout'))
        )
        request.session[f'form_{request.user.pk}'] = request.POST
        return redirect(session.url)


@login_required(login_url='auth')
def success_payment(request):
    cart_info = get_cart_info(request)
    try:
        form = request.session.get(f'form_{request.user.pk}')
        request.session.pop(f'form_{request.user.pk}')
    except:
        form = False
    if cart_info['cart_products'] and form:
        ship_form = ShippingForm(data=form)
        if ship_form.is_valid:
            shipping = ship_form.save(commit=False)
            shipping.customer = Customer.objects.get(user=request.user)
            shipping.cart = cart_info['cart']
            shipping.save()
        else:
            return redirect('checkout')

        cart = CartForAuthenticatedUser(request)
        # Логика сохранения заказа
        cart.save_order(shipping, request)
        cart.clear_cart()

        context = {
            'title': 'Успешная оплата'
        }

        return render(request, 'loft/success.html', context)

    else:
        messages.warning(request, 'Обломайся')
        return redirect('main')


@login_required(login_url='auth')
def profile_customer(request):
    if request.method == 'POST':
        account_form = EditAccountForm(request.POST, instance=request.user)
        customer_form = EditCustomerForm(request.POST, instance=request.user.customer)
        if account_form.is_valid() and customer_form.is_valid():
            account_form.save()
            customer_form.save()

    else:
        account_form = EditAccountForm(instance=request.user)
        customer_form = EditCustomerForm(instance=request.user.customer)

    order = Order.objects.filter(customer=request.user.customer).order_by('-created_at').first()

    context = {
        'title': 'Ваш профиль',
        'account_form': account_form,
        'customer_form': customer_form,
        'order': order
    }

    return render(request, 'loft/profile.html', context)



# Вьщка для рассылки
def send_mail_to_customer(request):
    if request.user.is_superuser:
        if request.method == 'POST':
            text = request.POST.get('text')
            users = User.objects.all().exclude(username=request.user.username)
            mails = [i.username for i in users]
            for email in mails:
                mail = send_mail(
                    subject='Ность от  магазина LOFT',
                    message=text,
                    from_email=EMAIL_HOST_USER,
                    recipient_list=[email],
                    fail_silently=False
                )
                print(f'Сообщение отправленно на почту {email}? -> {bool(mail)}')

            messages.success(request, 'Рассылка выполненна')

    else:
        return redirect('main')

    return render(request, 'loft/send_mail.html')













