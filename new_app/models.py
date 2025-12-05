from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class contact(models.Model):
    name = models.CharField(max_length=255)
    email = models.CharField(max_length=255)
    message = models.CharField(max_length=255)

class WeatherData(models.Model):
    WEATHER_CONDITIONS = [
        ('clear', 'Clear'),
        ('cloudy', 'Cloudy'),
        ('rain', 'Rain'),
        ('snow', 'Snow'),
        ('fog', 'Fog'),
        ('storm', 'Storm'),
    ]
    
    latitude = models.FloatField()
    longitude = models.FloatField()
    temperature = models.FloatField(help_text="Temperature in Celsius")
    humidity = models.FloatField(help_text="Relative humidity percentage")
    pressure = models.FloatField(help_text="Atmospheric pressure in hPa")
    wind_speed = models.FloatField(help_text="Wind speed in km/h")
    wind_direction = models.FloatField(help_text="Wind direction in degrees")
    visibility = models.FloatField(help_text="Visibility in km")
    weather_code = models.IntegerField(help_text="Weather condition code")
    weather_description = models.CharField(max_length=50, choices=WEATHER_CONDITIONS)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"Weather at ({self.latitude}, {self.longitude}) - {self.weather_description}"

class TrafficCondition(models.Model):
    ROAD_TYPES = [
        ('highway', 'Highway'),
        ('arterial', 'Arterial Road'),
        ('collector', 'Collector Road'),
        ('local', 'Local Street'),
        ('residential', 'Residential Street'),
    ]
    
    ROAD_SURFACES = [
        ('asphalt', 'Asphalt'),
        ('concrete', 'Concrete'),
        ('gravel', 'Gravel'),
        ('dirt', 'Dirt'),
    ]
    
    latitude = models.FloatField()
    longitude = models.FloatField()
    road_type = models.CharField(max_length=20, choices=ROAD_TYPES)
    road_surface = models.CharField(max_length=20, choices=ROAD_SURFACES)
    speed_limit = models.IntegerField(help_text="Speed limit in km/h")
    traffic_volume = models.IntegerField(help_text="Average daily traffic volume")
    lane_count = models.IntegerField(help_text="Number of lanes")
    has_traffic_signals = models.BooleanField(default=False)
    has_street_lights = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Traffic at ({self.latitude}, {self.longitude}) - {self.road_type}"

class AccidentPrediction(models.Model):
    SEVERITY_LEVELS = [
        (1, 'Minor'),
        (2, 'Moderate'),
        (3, 'Serious'),
        (4, 'Fatal'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    cluster = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    # Enhanced prediction data
    severity = models.IntegerField(choices=SEVERITY_LEVELS, default=1)
    confidence_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.5)
    risk_factors = models.JSONField(default=dict, help_text="JSON object containing risk factors")
    
    # Additional metadata
    prediction_model_version = models.CharField(max_length=20, default="v1.0")
    is_verified = models.BooleanField(default=False, help_text="Whether prediction was verified by actual accident")
    
    class Meta:
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"User {self.user.username} - Cluster {self.cluster} at ({self.longitude}, {self.latitude})"

class AccidentReport(models.Model):
    """Model for actual accident reports to validate predictions"""
    SEVERITY_LEVELS = [
        (1, 'Minor'),
        (2, 'Moderate'),
        (3, 'Serious'),
        (4, 'Fatal'),
    ]
    
    latitude = models.FloatField()
    longitude = models.FloatField()
    severity = models.IntegerField(choices=SEVERITY_LEVELS)
    description = models.TextField()
    vehicles_involved = models.IntegerField()
    casualties = models.IntegerField()
    weather_at_time = models.ForeignKey(WeatherData, on_delete=models.SET_NULL, null=True, blank=True)
    reported_by = models.ForeignKey(User, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Accident at ({self.latitude}, {self.longitude}) - Severity {self.severity}"

class UserPreference(models.Model):
    """User preferences for notifications and alerts"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    notification_enabled = models.BooleanField(default=True)
    risk_threshold = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)], default=0.7)
    preferred_radius = models.FloatField(default=5.0, help_text="Preferred radius in km for alerts")
    email_alerts = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Preferences for {self.user.username}"
