from django.shortcuts import render, redirect
<<<<<<< Updated upstream
from django.contrib.auth import login
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.mail import send_mail
from .forms import SignUpForm
from chat.models import UserProfile, LoginOTP
import random
from django.utils import timezone
=======
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.models import User
import random
from .models import LoginOTP
>>>>>>> Stashed changes


# ==============================
# 🔐 Gửi mã OTP qua email
# ==============================
from django.shortcuts import render

def home(request):
    return render(request, 'registration/home.html')

def send_otp(user):
    code = str(random.randint(100000, 999999))
    LoginOTP.objects.update_or_create(user=user, defaults={'otp': code})
    send_mail(
        subject="Mã xác thực PyChatApp",
        message=f"Mã OTP của bạn là: {code}. Có hiệu lực trong 5 phút.",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )


# ==============================
# 🔑 Đăng nhập và gửi OTP
# ==============================
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user:
            send_otp(user)
            request.session['pending_user_id'] = user.id
            messages.info(request, f"Mã OTP đã được gửi tới email {user.email}.")
            return redirect('verify_otp')
        else:
            messages.error(request, 'Sai tên đăng nhập hoặc mật khẩu.')

    return render(request, 'registration/login.html')


# ==============================
# 🔏 Xác thực mã OTP
# ==============================
def verify_otp(request):
    if request.method == 'POST':
        otp = request.POST.get('otp')
        user_id = request.session.get('pending_user_id')

        if not user_id:
            messages.error(request, 'Phiên đăng nhập đã hết hạn hoặc không hợp lệ.')
            return redirect('login')

        user = User.objects.get(id=user_id)
        record = LoginOTP.objects.filter(user=user, otp=otp).first()

        if record:
            # Kiểm tra thời hạn 5 phút
            if (timezone.now() - record.created_at).seconds > 300:
                messages.error(request, 'Mã OTP đã hết hạn.')
                record.delete()
                request.session.pop('pending_user_id', None)
                return redirect('login')

            auth_login(request, user)
            record.delete()
            request.session.pop('pending_user_id', None)
            messages.success(request, f'Chào mừng {user.username} quay lại!')
            return redirect('chat:index')
        else:
            messages.error(request, 'Mã OTP không hợp lệ.')

    return render(request, 'registration/verify_otp.html')



# ==============================
# 🚪 Đăng xuất
# ==============================
def LogoutView(request):
    logout(request)
    messages.info(request, "Bạn đã đăng xuất.")
    return redirect('login')


# ==============================
# 🧍‍♂️ Đăng ký tài khoản
# ==============================
# ==============================
# 🧍‍♂️ Đăng ký tài khoản
# ==============================
from django.contrib.auth import authenticate, login as auth_login

def SignUp(request):
<<<<<<< Updated upstream
    """
    Trang đăng ký tài khoản mới + gửi OTP xác thực qua email
    """
    message = []
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data.get("name")
            username = form.cleaned_data.get("username")
            email = form.cleaned_data.get("email")
            password1 = form.cleaned_data.get("password1")
            password2 = form.cleaned_data.get("password2")

            # Kiểm tra trùng username / email
            if User.objects.filter(username=username).exists():
                message.append("⚠️ Username đã tồn tại!")
            elif User.objects.filter(email=email).exists():
                message.append("⚠️ Email đã được đăng ký!")
            elif password1 != password2:
                message.append("⚠️ Mật khẩu nhập lại không khớp!")
            else:
                # Tạo tài khoản mới
                user = form.save()

                # Tạo hoặc lấy profile (tránh lỗi trùng UNIQUE)
                profile, created = UserProfile.objects.get_or_create(
                    user=user,
                    defaults={
                        "name": name,
                        "email": email,
                        "username": username,
                    },
                )

                # Tạo mã OTP ngẫu nhiên
                otp_code = random.randint(100000, 999999)
                LoginOTP.objects.create(user=user, code=otp_code, created_at=timezone.now())

                # Gửi email chứa OTP
                try:
                    send_mail(
                        subject="Mã xác thực đăng nhập ChatApp",
                        message=f"Mã OTP của bạn là: {otp_code}\nMã có hiệu lực trong 5 phút.",
                        from_email="phamduycuong2005241@gmail.com",
                        recipient_list=[email],
                        fail_silently=False,
                    )
                except Exception as e:
                    messages.error(request, f"Lỗi khi gửi email OTP: {str(e)}")
                    return redirect("/signup/")

                # Lưu user chờ xác thực
                request.session["pending_user"] = user.id
                messages.success(request, "🎉 Đăng ký thành công! Mã OTP đã được gửi tới email của bạn.")
                return redirect("/verify-otp/")
    else:
        form = SignUpForm()

    return render(
        request,
        "registration/signup.html",
        {"form": form, "heading": "Sign Up", "message": message},
    )
=======
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm')

        if password != confirm:
            messages.error(request, 'Mật khẩu không khớp.')
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Tên người dùng đã tồn tại.')
            return redirect('signup')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email đã được sử dụng.')
            return redirect('signup')

        # ✅ Tạo user mới
        user = User.objects.create_user(username=username, email=email, password=password)

        # ✅ Đăng nhập ngay sau khi tạo
        auth_login(request, user)
        messages.success(request, f'Chào mừng {user.username}! Tài khoản của bạn đã được tạo thành công.')
        return redirect('login')

    return render(request, 'registration/signup.html')

>>>>>>> Stashed changes
