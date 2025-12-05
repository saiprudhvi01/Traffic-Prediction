from django.contrib import admin
from .models import contact, AccidentPrediction, WeatherData, TrafficCondition, AccidentReport, UserPreference

# Register your models here.
admin.site.register(contact)
admin.site.register(AccidentPrediction)
admin.site.register(WeatherData)
admin.site.register(TrafficCondition)
admin.site.register(AccidentReport)
admin.site.register(UserPreference)
