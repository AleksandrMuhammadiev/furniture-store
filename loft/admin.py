from django.contrib import admin
from django.utils.safestring import mark_safe

from .models import *
from .forms import CategoryForm

# Register your models here.

admin.site.register(ImageProduct)
admin.site.register(ModelProduct)
admin.site.register(FavoriteProduct)

# Модели для работы с заказами
admin.site.register(Customer)
admin.site.register(Cart)
admin.site.register(CartProduct)

# Модели для доставки
admin.site.register(ShippingAddress)
admin.site.register(Region)
admin.site.register(City)

# Меодели заказов
admin.site.register(Order)
admin.site.register(OrderProduct)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('pk', 'title', 'parent', 'get_icon_category')
    list_display_links = ('pk', 'title')
    prepopulated_fields = {'slug': ('title',)}
    form = CategoryForm

    def get_icon_category(self, obj):
        if obj.icon:
            try:
                return mark_safe(f'<img src="{obj.icon.url}" width="30" >')
            except:
                return '-'
        else:
            return '-'

    get_icon_category.short_description = 'Иконка'


class ImageProductInline(admin.TabularInline):
    fk_name = 'product'
    model = ImageProduct
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('pk', 'title', 'quantity', 'price', 'color_name', 'model_product', 'category', 'discount', 'get_image_product')
    list_display_links = ('pk', 'title')
    inlines = [ImageProductInline]
    prepopulated_fields = {'slug': ('title',)}
    list_editable = ('quantity', 'price', 'discount')
    list_filter = ('category', 'price', 'model_product', 'discount')

    def get_image_product(self, obj):
        if obj.images:
            try:
                return mark_safe(f'<img src="{obj.images.first().image.url}" width="60" >')
            except:
                return '-'
        else:
            return '-'

    get_image_product.short_description = 'Фото'
