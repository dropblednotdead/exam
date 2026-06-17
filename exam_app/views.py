from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import TransportCategory, BookingRequest, BookingReview
from .forms import RegistrationForm, LoginForm, BookingForm, ReviewForm, AdminFilterForm, AdminStatusForm

def home(request):
    courses = TransportCategory.objects.filter(is_active=True)
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.passenger = request.user.profile
            booking.save()
            messages.success(request, 'Ваша заявка успешно отправлена!')
            return redirect('profile')
    else:
        form = BookingForm()
    
    return render(request, 'exam_app/home.html', {'courses': courses, 'form': form})


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Вы успешно зарегистрировались!')
            return redirect('home')
    else:
        form = RegistrationForm()
    return render(request, 'exam_app/register.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                if user.is_staff:
                    return redirect('admin_panel')
                return redirect('home')
            else:
                messages.error(request, 'Неверный логин или пароль.')
    else:
        form = LoginForm()
    return render(request, 'exam_app/login.html', {'form': form})


@login_required
def user_logout(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы.')
    return redirect('home')


@login_required
def profile(request):
    if request.user.is_staff:
        return redirect('admin_panel')
        
    requests = BookingRequest.objects.filter(passenger=request.user.profile).order_by('-created_at')
    
    if request.method == 'POST':
        booking_id = request.POST.get('booking_id')
        booking = get_object_or_404(BookingRequest, id=booking_id, passenger=request.user.profile)
        review_form = ReviewForm(request.POST)
        if review_form.is_valid():
            review = review_form.save(commit=False)
            review.booking = booking
            review.save()
            messages.success(request, 'Отзыв успешно добавлен!')
            return redirect('profile')
    else:
        review_form = ReviewForm()
        
    return render(request, 'exam_app/profile.html', {
        'requests': requests,
        'review_form': review_form
    })


@user_passes_test(lambda u: u.is_staff, login_url='/login/')
def admin_panel(request):
    queryset = BookingRequest.objects.all()
    filter_form = AdminFilterForm(request.GET)
    
    if filter_form.is_valid():
        status = filter_form.cleaned_data.get('status')
        sort_by = filter_form.cleaned_data.get('sort_by')
        
        if status:
            queryset = queryset.filter(status=status)
        if sort_by:
            queryset = queryset.order_by(sort_by)
        else:
            queryset = queryset.order_by('-created_at')
    else:
        queryset = queryset.order_by('-created_at')

    if request.method == 'POST':
        booking_id = request.POST.get('booking_id')
        booking = get_object_or_404(BookingRequest, id=booking_id)
        status_form = AdminStatusForm(request.POST, instance=booking)
        if status_form.is_valid():
            status_form.save()
            messages.success(request, f'Статус заявки #{booking.id} обновлен.')
            return redirect('admin_panel')

    paginator = Paginator(queryset, 5) # 5 items per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'exam_app/admin_panel.html', {
        'requests': page_obj,
        'filter_form': filter_form,
    })
