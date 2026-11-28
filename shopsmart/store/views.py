
from decimal import Decimal

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.db.models import Q
from django.views.decorators.http import require_POST

from .models import Product, Category, Order, OrderItem


def home(request):
    products = Product.objects.filter(is_available=True)

    query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )

    if category_slug:
        products = products.filter(category__slug=category_slug)

    return render(request, 'store/home.html', {
        'products': products,
        'categories': Category.objects.all(),
        'query': query,
        'selected_category': category_slug,
    })


def product_detail(request, slug):
    product = get_object_or_404(
        Product,
        slug=slug,
        is_available=True
    )

    return render(request, 'store/product_detail.html', {
        'product': product
    })


def _cart_items(request):
    cart = request.session.get('cart', {})

    products = Product.objects.filter(
        id__in=cart.keys(),
        is_available=True
    )

    items = []
    total = Decimal('0.00')
    count = 0

    for product in products:
        quantity = max(1, int(cart.get(str(product.id), 1)))
        subtotal = product.price * quantity

        items.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })

        total += subtotal
        count += quantity

    return items, total, count


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(
        Product,
        id=product_id,
        is_available=True
    )

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity < 1:
        messages.error(request, 'Please enter a valid quantity.')
        return redirect('store:product_detail', slug=product.slug)

    if product.stock < 1:
        messages.error(request, 'This product is out of stock.')
        return redirect('store:product_detail', slug=product.slug)

    cart = request.session.get('cart', {})
    key = str(product.id)

    cart[key] = min(
        int(cart.get(key, 0)) + quantity,
        product.stock
    )

    request.session['cart'] = cart
    request.session.modified = True

    messages.success(
        request,
        f'{product.name} added to your cart.'
    )

    return redirect('store:cart')


def cart_detail(request):
    items, total, count = _cart_items(request)

    return render(request, 'store/cart.html', {
        'items': items,
        'total': total,
        'count': count
    })


@require_POST
def cart_update(request, product_id):
    cart = request.session.get('cart', {})
    key = str(product_id)

    product = get_object_or_404(Product, id=product_id)

    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 1

    if quantity <= 0:
        cart.pop(key, None)
    else:
        cart[key] = min(quantity, product.stock)

    request.session['cart'] = cart
    request.session.modified = True

    return redirect('store:cart')


@require_POST
def cart_remove(request, product_id):
    cart = request.session.get('cart', {})

    cart.pop(str(product_id), None)

    request.session['cart'] = cart
    request.session.modified = True

    messages.info(request, 'Item removed from your cart.')

    return redirect('store:cart')


def checkout(request):
    items, total, count = _cart_items(request)

    if not items:
        messages.info(
            request,
            'Your cart is empty. Add a product before checkout.'
        )
        return redirect('store:home')

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        address = request.POST.get('address', '').strip()
        city = request.POST.get('city', '').strip()

        if not all([full_name, email, phone, address, city]):
            messages.error(
                request,
                'Please complete every delivery field.'
            )

            return render(request, 'store/checkout.html', {
                'items': items,
                'total': total,
                'count': count
            })

        with transaction.atomic():
            for item in items:
                product = Product.objects.select_for_update().get(
                    id=item['product'].id
                )

                if product.stock < item['quantity']:
                    messages.error(
                        request,
                        f'Not enough stock for {product.name}.'
                    )
                    return redirect('store:cart')

            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                full_name=full_name,
                email=email,
                phone=phone,
                address=address,
                city=city,
                payment_method='Cash on delivery',
                total=total
            )

            for item in items:
                product = Product.objects.select_for_update().get(
                    id=item['product'].id
                )

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    product_name=product.name,
                    price=product.price,
                    quantity=item['quantity']
                )

                product.stock -= item['quantity']
                product.save(update_fields=['stock'])

        request.session['cart'] = {}
        request.session.modified = True

        return redirect(
            'store:order_success',
            order_id=order.id
        )

    return render(request, 'store/checkout.html', {
        'items': items,
        'total': total,
        'count': count
    })


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    return render(request, 'store/order_success.html', {
        'order': order
    })


def register(request):
    if request.user.is_authenticated:
        return redirect('store:home')

    form = UserCreationForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user = form.save()

        login(request, user)

        messages.success(
            request,
            'Your account has been created. Welcome to ShopSmart!'
        )

        return redirect('store:home')

    return render(request, 'registration/register.html', {
        'form': form
    })
