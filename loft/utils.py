from .models import Customer, Cart, CartProduct, Product, Order, OrderProduct


# Класс для работы с корзиной покупателя
class CartForAuthenticatedUser:
    def __init__(self, request, slug=None, action=None):
        self.user = request.user
        if slug and action:
            self.add_or_delete(slug, action)

    # Метод получения товаров корзины
    def get_cart_info(self):
        customer = Customer.objects.get(user=self.user)

        cart = Cart.objects.get(customer=customer)
        cart_products = cart.cartproduct_set.all()  # Получим товары корзины

        cart_total_price = cart.get_cart_price
        cart_total_products = cart.get_quantity_cart

        return {
            'cart': cart,
            'cart_products': cart_products,
            'cart_total_price': cart_total_price,
            'cart_total_products': cart_total_products,
            'customer': customer
        }

    # Метод добавления и удаления товара из корзины
    def add_or_delete(self, slug, action):
        cart = self.get_cart_info()['cart']
        product = Product.objects.get(slug=slug)
        cart_product, created = CartProduct.objects.get_or_create(cart=cart, product=product)
        print(created)

        if action == 'add' and product.quantity > 0 and cart_product.quantity < product.quantity:
            cart_product.quantity += 1
        elif action == 'delete':
            cart_product.quantity -= 1

        elif action == 'clear':
            cart_product.quantity = 0

        cart_product.save()

        if cart_product.quantity <= 0:
            cart_product.delete()

    # Метод для очистки корзины от твоаров после оплаты
    def clear_cart(self):
        cart = self.get_cart_info()['cart']
        cart_products = cart.cartproduct_set.all()
        for cart_p in cart_products:
            item = Product.objects.get(pk=cart_p.product.pk)
            item.quantity -= cart_p.quantity
            item.save()
            cart_p.delete()

        cart.save()

    def save_order(self, shipping, request):
        data = get_cart_info(request)
        order = Order.objects.create(customer=data['customer'], price=data['cart_total_price'],
                                     cart=data['cart'], shipping=shipping)
        order.save()
        for item in data['cart_products']:
            product = OrderProduct.objects.create(order=order,
                                                  name=item.product.title, quantity=item.quantity,
                                                  price=item.product.get_price(), total_price=item.get_total_price,
                                                  slug=item.product.slug, photo=item.product.get_photo())

            product.save()



# Функция которая будит возвращать информацию о заказе
def get_cart_info(request):
    cart = CartForAuthenticatedUser(request)
    cart_info = cart.get_cart_info()
    return cart_info
