from django.urls import path
from . import views 

urlpatterns = [
    path('', views.home, name='home'),
    path('index/', views.index, name='index'),
    path('login_view/', views.login_view, name='login_view'),
    path('logout_view/', views.logout_view, name='logout_view'),
    path('register_view/', views.register_view, name='register_view'),
    path('contact_us/', views.contact_us, name='contact_us'),
    path('predict/', views.predict_future_hotspot, name='predict_future_hotspot'),
    path('dashboard/', views.predict_future_hotspot, name='dashboard'),
    path('map/', views.map_view, name='map_view'),
    path('visualizations/', views.visualizations, name='visualizations'),
    path('profile/', views.profile, name='profile'),
    path('update_profile/', views.update_profile, name='update_profile'),
    
    # New enhanced features
    path('accident_report/', views.accident_report_view, name='accident_report'),
    path('traffic_analysis/', views.traffic_analysis_view, name='traffic_analysis'),
    path('api/weather/', views.api_weather_data, name='api_weather_data'),
    path('api/stats/', views.api_accident_stats, name='api_accident_stats'),
]
