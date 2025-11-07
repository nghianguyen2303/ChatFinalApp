<<<<<<< Updated upstream
from django.contrib import admin
from django.urls import path, include
from home import views as home


=======
from django.urls import path
from django.shortcuts import redirect
from . import views

def home_redirect(request):
    return redirect('login')  # hoặc redirect('chat:index')

urlpatterns = [
       
    path('login/', views.login_view, name='login'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('signup/', views.SignUp, name='signup'),
    path('logout/', views.LogoutView, name='logout'),
    path('', views.home, name='home'), 
]
>>>>>>> Stashed changes
