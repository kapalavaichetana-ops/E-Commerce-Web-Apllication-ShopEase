from django.urls import path
from . import views


urlpatterns = [

    # =========================
    # HOME
    # =========================

    path(
        '',
        views.home,
        name='home'
    ),


    # =========================
    # PRODUCTS
    # =========================

    path(
        'products/',
        views.products,
        name='products'
    ),


    # =========================
    # AUTHENTICATION
    # =========================

    path(
        'login/',
        views.login_view,
        name='login'
    ),

    path(
        'register/',
        views.register_view,
        name='register'
    ),

    path(
        'logout/',
        views.logout_view,
        name='logout'
    ),


    # =========================
    # CART
    # =========================

    path(
        'cart/',
        views.cart,
        name='cart'
    ),

    path(
        'cart/add/<int:product_id>/',
        views.add_to_cart,
        name='add_to_cart'
    ),

    path(
        'cart/update/<int:item_id>/<str:action>/',
        views.update_cart,
        name='update_cart'
    ),

    path(
        'cart/remove/<int:item_id>/',
        views.remove_from_cart,
        name='remove_from_cart'
    ),


    # =========================
    # CHECKOUT
    # =========================

    path(
        'checkout/',
        views.checkout,
        name='checkout'
    ),


    # =========================
    # ORDERS
    # =========================

    path(
        'orders/',
        views.orders,
        name='orders'
    ),

    path(
        'orders/<int:order_id>/',
        views.order_detail,
        name='order_detail'
    ),


    # =========================
    # PROFILE
    # =========================

    path(
        'profile/',
        views.profile,
        name='profile'
    ),

]