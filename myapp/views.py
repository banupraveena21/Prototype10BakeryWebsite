from django.shortcuts import render, get_object_or_404, redirect
from .models import ProductCategory, Product
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.models import User

def home(request):
    return render(request, 'home.html')

def aboutus_view(request):
    return render(request, 'aboutus.html')

def contactus_view(request):
    return render(request, 'contactus.html')

def blog_view(request):
    return render(request, 'blog.html')


def products_page(request):
    categories = ProductCategory.objects.all()
    return render(request, 'products.html', {'categories': categories})

def category_detail(request, category_id):
    category = get_object_or_404(ProductCategory, pk=category_id)
    products = Product.objects.filter(category=category)
    return render(request, 'category_detail.html', {
        'category': category,
        'products': products
    })


cart = []

WEIGHT_MULTIPLIERS = {
    '500G': 0.5,
    '1KG': 1,
    '2KG': 2,
    '3KG': 3,
    '4KG': 4,
    '5KG': 5,
}

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    weights = ['500G', '1KG', '2KG', '3KG', '4KG', '5KG']
    return render(request, 'productdetails.html', {'product': product, 'weights': weights, })

def add_to_cart(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        weight = request.POST.get('weight')
        quantity = int(request.POST.get('quantity', 1))

        weight_multiplier = WEIGHT_MULTIPLIERS.get(weight.upper(), 1)
        unit_price = float(product.price) * weight_multiplier
        total_price = unit_price * quantity

        cart.append({
            'product': product,
            'weight': weight,
            'quantity': quantity,
            'unit_price': unit_price,
            'total_price': total_price
        })
        return redirect('cart_view')
    return redirect('product_detail', product_id=product_id)

def cart_view(request):
    grand_total = sum(item['total_price'] for item in cart)
    return render(request, 'addtocart.html', {'cart': cart, 'grand_total': grand_total})


def remove_from_cart(request, item_index):
    if request.method == 'POST':
        global cart
        try:
            cart.pop(item_index)
        except IndexError:
            pass
    return redirect('cart_view')


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            # Authenticate using email (optional)
            from django.contrib.auth.models import User
            user_obj = User.objects.get(email=email)
            username = user_obj.username
        except User.DoesNotExist:
            messages.error(request, "Invalid email or password.")
            return redirect('login')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')  # ✅ redirect to home
        else:
            messages.error(request, "Invalid email or password.")
            return redirect('login')

    return render(request, 'login.html')




def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect('register')

        user = User.objects.create_user(username=username, email=email, password=password1)
        user.save()
        messages.success(request, "Registration successful. Please log in.")
        return redirect('login')

    return render(request, 'register.html')