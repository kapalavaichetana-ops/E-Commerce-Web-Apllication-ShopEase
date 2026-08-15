from django.contrib import admin

from .models import (
    Product,
    Cart,
    CartItem,
    Order,
    OrderItem
)


# =========================
# PRODUCT ADMIN
# =========================

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'price',
        'stock',
        'image',
        'created_at',
    )

    search_fields = (
        'name',
        'description',
    )

    list_filter = (
        'created_at',
    )

    ordering = (
        '-created_at',
    )


# =========================
# CART ADMIN
# =========================

@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'created_at',
    )

    search_fields = (
        'user__username',
    )


# =========================
# CART ITEM ADMIN
# =========================

@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'cart',
        'product',
        'quantity',
    )

    search_fields = (
        'product__name',
        'cart__user__username',
    )


# =========================
# ORDER ADMIN
# =========================

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'user',
        'total_amount',
        'status',
        'created_at',
    )

    search_fields = (
        'user__username',
    )

    list_filter = (
        'status',
        'created_at',
    )

    ordering = (
        '-created_at',
    )


# =========================
# ORDER ITEM ADMIN
# =========================

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'order',
        'product',
        'quantity',
        'price',
    )

    search_fields = (
        'product__name',
    )