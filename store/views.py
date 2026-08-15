from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db import transaction

from .models import Product, Cart, CartItem, Order, OrderItem


# =========================
# HOME
# =========================

def home(request):
    products = Product.objects.all()[:6]

    return render(request, 'store/home.html', {
        'products': products
    })


# =========================
# PRODUCTS
# =========================

def products(request):
    products = Product.objects.all()

    return render(request, 'store/products.html', {
        'products': products
    })


# =========================
# LOGIN
# =========================

def login_view(request):

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        if not username or not password:

            messages.error(
                request,
                'Please enter username and password.'
            )

            return render(request, 'store/login.html')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            messages.success(
                request,
                f'Welcome, {user.username}!'
            )

            return redirect('home')

        messages.error(
            request,
            'Invalid username or password.'
        )

    return render(request, 'store/login.html')


# =========================
# REGISTER
# =========================

def register_view(request):

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        # Check required fields
        if not username or not password or not confirm_password:

            messages.error(
                request,
                'Please fill in all required fields.'
            )

            return redirect('register')

        # Check password
        if password != confirm_password:

            messages.error(
                request,
                'Passwords do not match.'
            )

            return redirect('register')

        # Check username
        if User.objects.filter(username=username).exists():

            messages.error(
                request,
                'Username already exists.'
            )

            return redirect('register')

        # Create user
        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(
            request,
            'Registration successful. Please login.'
        )

        return redirect('login')

    return render(request, 'store/register.html')


# =========================
# LOGOUT
# =========================

def logout_view(request):

    logout(request)

    messages.success(
        request,
        'You have been logged out successfully.'
    )

    return redirect('home')


# =========================
# PROFILE
# =========================

@login_required(login_url='login')
def profile(request):

    return render(request, 'store/profile.html')


# =========================
# ADD TO CART
# =========================

@login_required(login_url='login')
def add_to_cart(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    # Check stock
    if product.stock <= 0:

        messages.error(
            request,
            'This product is out of stock.'
        )

        return redirect('products')

    # Get or create cart
    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    # Get or create cart item
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if created:

        cart_item.quantity = 1

    else:

        # Check maximum stock
        if cart_item.quantity >= product.stock:

            messages.warning(
                request,
                'Maximum available stock reached.'
            )

            return redirect('cart')

        cart_item.quantity += 1

    cart_item.save()

    messages.success(
        request,
        f'{product.name} added to cart!'
    )

    return redirect('cart')


# =========================
# CART
# =========================

@login_required(login_url='login')
def cart(request):

    user_cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    cart_items = user_cart.cartitem_set.select_related(
        'product'
    ).all()

    total = sum(
        item.product.price * item.quantity
        for item in cart_items
    )

    return render(request, 'store/cart.html', {
        'cart': user_cart,
        'cart_items': cart_items,
        'total': total
    })


# =========================
# UPDATE CART QUANTITY
# =========================

@login_required(login_url='login')
def update_cart(request, item_id, action):

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    if action == 'increase':

        if item.quantity < item.product.stock:

            item.quantity += 1
            item.save()

        else:

            messages.warning(
                request,
                'You cannot add more than available stock.'
            )

    elif action == 'decrease':

        if item.quantity > 1:

            item.quantity -= 1
            item.save()

        else:

            item.delete()

    return redirect('cart')


# =========================
# REMOVE FROM CART
# =========================

@login_required(login_url='login')
def remove_from_cart(request, item_id):

    item = get_object_or_404(
        CartItem,
        id=item_id,
        cart__user=request.user
    )

    item.delete()

    messages.success(
        request,
        'Product removed from cart.'
    )

    return redirect('cart')


# =========================
# CHECKOUT
# =========================

@login_required(login_url='login')
def checkout(request):

    user_cart = get_object_or_404(
        Cart,
        user=request.user
    )

    cart_items = user_cart.cartitem_set.select_related(
        'product'
    ).all()

    # Check empty cart
    if not cart_items.exists():

        messages.warning(
            request,
            'Your cart is empty.'
        )

        return redirect('cart')

    # Calculate total
    total = sum(
        item.product.price * item.quantity
        for item in cart_items
    )

    # POST request
    if request.method == 'POST':

        address = request.POST.get(
            'address',
            ''
        ).strip()

        # Validate address
        if not address:

            messages.error(
                request,
                'Please enter your delivery address.'
            )

            return redirect('checkout')

        # Check stock before creating order
        for item in cart_items:

            if item.quantity > item.product.stock:

                messages.error(
                    request,
                    f'Not enough stock for {item.product.name}.'
                )

                return redirect('cart')

        # Create order
        with transaction.atomic():

            order = Order.objects.create(
                user=request.user,
                total_amount=total,
                address=address,
                status='Pending'
            )

            # Create order items
            for item in cart_items:

                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )

                # Reduce product stock
                item.product.stock -= item.quantity

                item.product.save(
                    update_fields=['stock']
                )

            # Empty cart
            cart_items.delete()

        messages.success(
            request,
            f'Order #{order.id} placed successfully!'
        )

        return redirect(
            'order_detail',
            order_id=order.id
        )

    return render(request, 'store/checkout.html', {
        'cart_items': cart_items,
        'total': total
    })


# =========================
# ORDER HISTORY
# =========================

@login_required(login_url='login')
def orders(request):

    user_orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'store/orders.html', {
        'orders': user_orders
    })


# =========================
# ORDER DETAIL / TRACKING
# =========================

@login_required(login_url='login')
def order_detail(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(request, 'store/order_detail.html', {
        'order': order
    })