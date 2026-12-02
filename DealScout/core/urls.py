from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('search/', views.search_view, name='search'),
    path('api/search/', views.api_live_search, name='api_search'),
    path('set-alert/', views.set_alert_view, name='set_alert'),
    path('proxy-image/', views.image_proxy, name='proxy_image'),
    
    # Authentication URLs
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
]

