from django.shortcuts import render,redirect
from .models import Product, Category, Profile
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import update_session_auth_hash
from .forms import SignUpForm, UpdateUserProfile, ChangePasswordForm, UserInfoForm
from django import forms
from cart.cart import Cart
from payment.forms import ShippingForm
from payment.models import ShippingAddress
import json
# Create your views here.
def home(request):
    products = Product.objects.all()

    context = {
        'products' : products,
    }

    return render(request, 'pages/home.html', context)

def product(request, pk):   
    product = Product.objects.get(id=pk)

    context = {
        'product' : product,
    }

    return render(request, 'pages/product.html', context)

def category(request, foo):
    foo = foo.replace('-', ' ')
    try:
        category = Category.objects.get(name__iexact=foo)  # iexact = case-insensitive
        products = Product.objects.filter(category=category)
        return render(request, 'pages/category.html', {"products": products, "category": category})
    except Category.DoesNotExist:
        messages.error(request, "That category doesn't exist")
        return redirect('home')

def category_summary(request):
    categories = Category.objects.all() 

    context = {
        "categories" : categories,
    }

    return render(request, 'pages/category_summary.html', context)

def about(request):
    return render(request, 'pages/about.html')


def login_user(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)

            current_user = Profile.objects.get(user__id=request.user.id)
            saved_cart = current_user.old_cart
            if saved_cart:
                converted_cart = json.loads(saved_cart) 
                cart = Cart(request)
                for key, value in converted_cart.items():
                    cart.db_add(product=key, quantity=value)

            messages.success(request, ('You have been logged in!'))
            return redirect('home')
        else:
            messages.error(request, ('There was an error, please try again...'))
            return redirect('login')
    else:
        return render(request, 'users/login.html')

def logout_user(request):
    logout(request)
    messages.success(request, ('you have been logged out.....'))
    return redirect('login')


def register_user(request):
    form = SignUpForm()
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data['username']
            password = form.cleaned_data['password1']
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, 'You have registered successfully!! Welcome')
            return redirect('update_info')
        else:
            messages.error(request, 'Whoops! There was a problem registering please try again...')
            return redirect('register')

    context = {
        'form' : form,
    }

    return render(request, 'users/register.html', context)

def update_user(request):
    if request.user.is_authenticated:
        current_user = User.objects.get(id=request.user.id)
        user_form = UpdateUserProfile(request.POST or None, instance=current_user)
        if user_form.is_valid():
            user_form.save()
            login(request, current_user)
            messages.success(request, 'user has been updated')
            return redirect('home')
        return render(request, 'users/update_user.html', {'user_form':user_form})
    else:
        messages.error(request, 'you must be logged in to access this page')
        return redirect('login')
    

def update_password(request):
    if request.user.is_authenticated:
        current_user = request.user
        if request.method == 'POST':
            form = ChangePasswordForm(current_user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'your password has been updated')
                login(request, current_user)
                return redirect('home')
            else:
                for error in list(form.errors.values()):
                    messages.error(request, error)
                    return redirect('update_password')
        else:
            form = ChangePasswordForm(current_user)
            return render(request, 'users/update_password.html', {'form':form})
    else:
        messages.error(request, 'you must be logged in to access this page')
        return redirect('login')
    

def update_info(request):
    if request.user.is_authenticated:
        current_user = Profile.objects.get(user__id=request.user.id)
        shipping_user = ShippingAddress.objects.get(user__id=request.user.id)
        form = UserInfoForm(request.POST or None, instance=current_user)
        shipping_form = ShippingForm(request.POST or None, instance=shipping_user)
        if form.is_valid() or shipping_form.is_valid():
            form.save()
            shipping_form.save()
            messages.success(request, 'Your info has been updated')
            return redirect('home')
        return render(request, 'users/update_info.html', {'form':form, 'shipping_form':shipping_form})
    else:
        messages.error(request, 'you must be logged in to access this page')
        return redirect('login')

def search(request):
    if request.method == 'POST':
        searched = request.POST['searched']
        searched = Product.objects.filter(name__icontains=searched)

        if not searched:
            messages.error(request, 'sorry that product is not exits please try again...')
            return render(request, 'pages/search.html')
        else:
            return render(request, 'pages/search.html', {'searched':searched})
    else:
        return render(request, 'pages/search.html')












