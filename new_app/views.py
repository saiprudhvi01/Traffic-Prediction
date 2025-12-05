from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg, Max, Min
from django.utils import timezone
from datetime import datetime, timedelta
import json
import numpy as np
import joblib
import requests
import folium
import pandas as pd
import io
import urllib
import base64
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.utils
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
import warnings
warnings.filterwarnings('ignore')

# Import models and our new predictor
from .models import contact, AccidentPrediction, WeatherData, TrafficCondition, AccidentReport, UserPreference
from .accident_predictor import predictor

# Load pickle models
import os
try:
    # Get the absolute path to the dataset directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_dir = os.path.join(current_dir, 'dataset')
    
    kmeans_path = os.path.join(dataset_dir, 'kmeans_model_cldtst.pkl')
    scaler_path = os.path.join(dataset_dir, 'kmeans_scaler_cldtst.pkl')
    
    if os.path.exists(kmeans_path) and os.path.exists(scaler_path):
        kmeans = joblib.load(kmeans_path)
        scaler = joblib.load(scaler_path)
        print(f"ML models loaded successfully from {dataset_dir}")
    else:
        print(f"ML model files not found in {dataset_dir}")
        kmeans = None
        scaler = None
except Exception as e:
    print(f"Error loading ML models: {e}")
    kmeans = None
    scaler = None

# ---------------- AUTHENTICATION VIEWS ---------------- #

def login(request):
    return render(request, 'login.html')

def home(request):
    return render(request, 'home.html')

def index(request):
    return render(request, 'index.html')

def result(request):
    return render(request, 'result.html')

def register_view(request):
    if request.method == "POST":
        username = request.POST.get('rusnm')
        email = request.POST.get('remail')
        password = request.POST.get('regpass')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return redirect('register_view')
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()
            messages.success(request, 'Account successfully created. Please login!')
            return redirect('login_view')
    
    return render(request, 'login.html', {'form_type': 'register'})

def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect('index')
        else:
            messages.error(request, 'Incorrect username or password')
    
    return render(request, 'login.html', {'form_type': 'login'})

def logout_view(request):
    logout(request)
    messages.success(request, 'Successfully logged out')
    return redirect('home')

def contact_us(request):
    if request.method == 'POST':
        if request.POST.get('form_type') == 'contact_view':
            email = request.POST.get('email')
            name = request.POST.get('name')
            message = request.POST.get('message')
            if not name or not email or not message:
                messages.error(request, 'Please fill all fields')
            else:
                info = contact.objects.create(name=name, email=email, message=message)
                info.save()
                messages.success(request, 'Message uploaded')
                return redirect('contact_us') 
    return render(request, 'home.html')

def profile(request):
    if not request.user.is_authenticated:
        return redirect('login_view')
    
    # Get user's prediction history
    total_predictions = AccidentPrediction.objects.filter(user=request.user).count()
    recent_predictions = AccidentPrediction.objects.filter(user=request.user).order_by('-timestamp')[:5]
    
    # Get or create user preferences
    preferences, created = UserPreference.objects.get_or_create(user=request.user)
    
    context = {
        'user': request.user,
        'total_predictions': total_predictions,
        'recent_predictions': recent_predictions,
        'preferences': preferences
    }
    
    return render(request, 'profile.html', context)

@login_required
def update_profile(request):
    """Update user profile and preferences"""
    if request.method == 'POST':
        user = request.user
        user.username = request.POST['username']
        user.email = request.POST['email']
        user.save()
        
        # Update preferences
        preferences, created = UserPreference.objects.get_or_create(user=user)
        preferences.notification_enabled = 'notification_enabled' in request.POST
        preferences.risk_threshold = float(request.POST.get('risk_threshold', 0.7))
        preferences.preferred_radius = float(request.POST.get('preferred_radius', 5.0))
        preferences.email_alerts = 'email_alerts' in request.POST
        preferences.push_notifications = 'push_notifications' in request.POST
        preferences.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    return redirect('profile')

# ---------------- WEATHER INTEGRATION FUNCTIONS ---------------- #

def get_weather_data(latitude, longitude):
    """Fetch comprehensive weather data from Open-Meteo API"""
    try:
        # Use the OpenMeteo API URL you provided
        base_url = "https://api.open-meteo.com/v1/forecast"
        
        # Current weather with all available parameters
        current_params = {
            'latitude': latitude,
            'longitude': longitude,
            'current': 'temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,wind_direction_10m,pressure_msl,visibility,uv_index,is_day',
            'timezone': 'auto'
        }
        
        # Hourly forecast for next 24 hours
        hourly_params = {
            'latitude': latitude,
            'longitude': longitude,
            'hourly': 'temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m,wind_direction_10m,pressure_msl,visibility,uv_index',
            'timezone': 'auto'
        }
        
        # Make API calls
        current_response = requests.get(base_url, params=current_params, timeout=15)
        hourly_response = requests.get(base_url, params=hourly_params, timeout=15)
        
        if current_response.status_code == 200 and hourly_response.status_code == 200:
            current_data = current_response.json()
            hourly_data = hourly_response.json()
            
            # Combine current and hourly data
            weather_data = {
                'current': current_data.get('current', {}),
                'hourly': hourly_data.get('hourly', {}),
                'location': {
                    'latitude': latitude,
                    'longitude': longitude,
                    'timezone': hourly_data.get('timezone', 'UTC')
                }
            }
            
            print(f"Weather data fetched successfully for coordinates ({latitude}, {longitude})")
            return weather_data
        else:
            error_msg = f"API Error: Current={current_response.status_code}, Hourly={hourly_response.status_code}"
            print(f"Weather API error: {error_msg}")
            return {"error": error_msg}
            
    except Exception as e:
        print(f"Exception in get_weather_data: {e}")
        return {"error": str(e)}

def get_location_name(latitude, longitude):
    """Get location name from coordinates using reverse geocoding"""
    try:
        geolocator = Nominatim(user_agent="traffic_predictor")
        location = geolocator.reverse(f"{latitude}, {longitude}")
        if location:
            return location.address
        return f"Location at ({latitude}, {longitude})"
    except:
        return f"Location at ({latitude}, {longitude})"

def interpret_weather_code(code):
    """Convert weather codes to readable descriptions"""
    weather_codes = {
        0: 'Clear sky', 1: 'Mainly clear', 2: 'Partly cloudy', 3: 'Overcast',
        45: 'Foggy', 48: 'Depositing rime fog',
        51: 'Light drizzle', 53: 'Moderate drizzle', 55: 'Dense drizzle',
        61: 'Slight rain', 63: 'Moderate rain', 65: 'Heavy rain',
        71: 'Slight snow', 73: 'Moderate snow', 75: 'Heavy snow',
        80: 'Slight rain showers', 81: 'Moderate rain showers', 82: 'Violent rain showers',
        95: 'Thunderstorm', 96: 'Thunderstorm with slight hail', 99: 'Thunderstorm with heavy hail'
    }
    return weather_codes.get(code, 'Unknown')

def calculate_weather_risk(weather_data):
    """Calculate risk score based on weather conditions"""
    current = weather_data.get('current', {})
    
    risk_score = 0.0
    
    # Temperature risk (extremes are dangerous)
    temp = current.get('temperature_2m', 20)
    if temp < -10 or temp > 40:
        risk_score += 0.3
    elif temp < 0 or temp > 35:
        risk_score += 0.2
    
    # Visibility risk
    visibility = current.get('visibility', 10)
    if visibility < 1:
        risk_score += 0.4
    elif visibility < 5:
        risk_score += 0.2
    
    # Precipitation risk
    precipitation = current.get('precipitation', 0)
    if precipitation > 5:
        risk_score += 0.3
    elif precipitation > 1:
        risk_score += 0.1
    
    # Wind risk
    wind_speed = current.get('wind_speed_10m', 0)
    if wind_speed > 30:
        risk_score += 0.3
    elif wind_speed > 20:
        risk_score += 0.1
    
    # Weather code risk
    weather_code = current.get('weather_code', 0)
    if weather_code in [45, 48, 80, 81, 82, 95, 96, 99]:  # Fog, heavy rain, storms
        risk_score += 0.4
    elif weather_code in [51, 53, 55, 61, 63, 65, 71, 73, 75]:  # Rain, snow
        risk_score += 0.2
    
    return min(risk_score, 1.0)

def calculate_traffic_risk(vehicles, road_type):
    """Calculate risk score based on traffic conditions"""
    risk_score = 0.0
    
    # Vehicle count risk
    if vehicles > 10:
        risk_score += 0.4
    elif vehicles > 5:
        risk_score += 0.2
    
    # Road type risk
    if road_type == 1:  # Highway
        risk_score += 0.3
    elif road_type == 0:  # Residential
        risk_score += 0.1
    
    return min(risk_score, 1.0)

def calculate_location_risk(latitude, longitude):
    """Calculate risk score based on location (historical accident data)"""
    # Check historical accidents in nearby area
    nearby_accidents = AccidentPrediction.objects.filter(
        Q(latitude__range=(latitude-0.01, latitude+0.01)) &
        Q(longitude__range=(longitude-0.01, longitude+0.01))
    ).count()
    
    if nearby_accidents > 10:
        return 0.8
    elif nearby_accidents > 5:
        return 0.6
    elif nearby_accidents > 0:
        return 0.4
    else:
        return 0.2

# ---------------- MAIN PREDICTION VIEW ---------------- #

def predict_future_hotspot(request):
    """🛑 AI for Road Safety: Advanced Accident Hotspot Predictor"""
    context = {}
    
    if request.method == 'POST':
        try:
            latitude = float(request.POST.get('latitude'))
            longitude = float(request.POST.get('longitude'))
            vehicles = int(request.POST.get('vehicles', 5))
            road_type = int(request.POST.get('road_type', 0))
            
            # Validate coordinates
            if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
                messages.error(request, 'Invalid coordinates')
                return render(request, "dashboard.html", context)
            
            print(f"\n🚀 Starting AI prediction for coordinates ({latitude}, {longitude})")
            
            # Use our advanced AI predictor
            risk_factors = predictor.predict_accident_risk(
                latitude=latitude,
                longitude=longitude,
                vehicles=vehicles,
                road_type=road_type
            )
            
            # Get location name
            location_name = get_location_name(latitude, longitude)
            
            # Generate cluster based on risk score (simplified clustering)
            predicted_cluster = int(risk_factors['total_risk'] * 5) + 1
            predicted_cluster = min(predicted_cluster, 5)  # Max 5 clusters
            
            # Save prediction to database
            try:
                prediction = AccidentPrediction.objects.create(
                    user=None,  # Set to None for anonymous users
                    latitude=latitude,
                    longitude=longitude,
                    cluster=predicted_cluster,
                    severity=risk_factors['severity_level'],
                    confidence_score=risk_factors['total_risk'],
                    risk_factors=risk_factors
                )
                print(f"✅ Prediction saved: Cluster {predicted_cluster}, Severity {risk_factors['severity_level']}, Risk {risk_factors['total_risk']}")
            except Exception as e:
                print(f"⚠️  Could not save prediction to database: {e}")
            
            # Prepare weather forecast for display
            weather_data = predictor.get_weather_data(latitude, longitude)
            forecast_data = []
            
            if weather_data and 'hourly' in weather_data:
                hourly_data = weather_data['hourly']
                time_length = min(24, len(hourly_data.get('time', [])))
                for i in range(time_length):
                    forecast_data.append({
                        'time': hourly_data['time'][i],
                        'temperature': hourly_data['temperature_2m'][i],
                        'weather_code': hourly_data['weather_code'][i],
                        'precipitation': hourly_data['precipitation'][i],
                        'wind_speed': hourly_data['wind_speed_10m'][i]
                    })
            
            # Update context with comprehensive prediction data
            context.update({
                "cluster": predicted_cluster,
                "latitude": latitude,
                "longitude": longitude,
                "weather_data": weather_data or {},
                "location_name": location_name,
                "risk_analysis": risk_factors,
                "weather_forecast": forecast_data,
                "predicted_severity": risk_factors['severity_level'],
                "confidence_score": risk_factors['total_risk'],
                "severity_text": risk_factors['severity_text'],
                "prediction_success": True
            })
            
            messages.success(request, f'AI Prediction Complete! Risk Level: {risk_factors["severity_text"]}')
            
        except ValueError as e:
            messages.error(request, f'Invalid input: {str(e)}')
        except Exception as e:
            messages.error(request, f'AI Prediction Error: {str(e)}')
            print(f"❌ Prediction error: {e}")
    
    return render(request, "dashboard.html", context)

# ---------------- ADDITIONAL FEATURES ---------------- #

@login_required
def accident_report_view(request):
    """View for reporting actual accidents"""
    if request.method == 'POST':
        # Create accident report
        report = AccidentReport.objects.create(
            latitude=float(request.POST['latitude']),
            longitude=float(request.POST['longitude']),
            severity=int(request.POST['severity']),
            description=request.POST['description'],
            vehicles_involved=int(request.POST['vehicles_involved']),
            casualties=int(request.POST['casualties']),
            reported_by=request.user
        )
        
        # Link weather data if available
        weather_data = WeatherData.objects.filter(
            latitude__range=(report.latitude-0.01, report.latitude+0.01),
            longitude__range=(report.longitude-0.01, report.longitude+0.01),
            timestamp__gte=report.timestamp - timedelta(hours=1)
        ).first()
        
        if weather_data:
            report.weather_at_time = weather_data
            report.save()
        
        messages.success(request, 'Accident report submitted successfully!')
        return redirect('index')
    
    return render(request, 'accident_report.html')

@login_required
def traffic_analysis_view(request):
    """Advanced traffic pattern analysis"""
    # Get traffic patterns
    traffic_data = TrafficCondition.objects.all()
    accident_data = AccidentPrediction.objects.all()
    
    # Analyze patterns
    patterns = analyze_traffic_patterns(traffic_data, accident_data)
    
    return render(request, 'traffic_analysis.html', {'patterns': patterns})

def analyze_traffic_patterns(traffic_data, accident_data):
    """Analyze traffic patterns and correlations"""
    # This is a placeholder for advanced traffic analysis
    # In a real implementation, you would use machine learning models
    # to identify patterns and correlations
    
    patterns = {
        'high_risk_road_types': ['highway', 'arterial'],
        'peak_accident_hours': [8, 17, 18],
        'weather_correlation': 'strong',
        'traffic_volume_impact': 'high'
    }
    
    return patterns

# ---------------- API ENDPOINTS ---------------- #

def api_weather_data(request):
    """API endpoint for weather data"""
    lat = request.GET.get('lat')
    lon = request.GET.get('lon')
    
    if not lat or not lon:
        return JsonResponse({'error': 'Latitude and longitude required'}, status=400)
    
    try:
        weather_data = get_weather_data(float(lat), float(lon))
        return JsonResponse(weather_data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def api_accident_stats(request):
    """API endpoint for accident statistics"""
    try:
        total_accidents = AccidentPrediction.objects.count()
        recent_accidents = AccidentPrediction.objects.filter(
            timestamp__gte=timezone.now() - timedelta(days=30)
        ).count()
        
        # Safe field access for confidence_score
        if hasattr(AccidentPrediction.objects.first(), 'confidence_score'):
            high_risk_areas = AccidentPrediction.objects.filter(
                confidence_score__gte=0.7
            ).count()
        else:
            high_risk_areas = 0
        
        stats = {
            'total_accidents': total_accidents,
            'recent_accidents': recent_accidents,
            'high_risk_areas': high_risk_areas
        }
        
        return JsonResponse(stats)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# ---------------- MAP VIEW ---------------- #

def map_view(request):
    """Dynamic Risk Area Analysis View - No Map Dependency"""
    try:
        # Get coordinates from request or use defaults
        user_lat = request.GET.get('lat')
        user_lon = request.GET.get('lon')
        
        if user_lat and user_lon:
            try:
                center_lat, center_lon = float(user_lat), float(user_lon)
                print(f"Analyzing risk areas for coordinates: ({center_lat}, {center_lon})")
            except ValueError:
                center_lat, center_lon = 20.5937, 78.9629  # Center of India
                print("Invalid coordinates, using India center")
        else:
            # Default to center of India
            center_lat, center_lon = 20.5937, 78.9629
            print("No coordinates provided, using India center")
        
        # Import our risk analyzer
        from .risk_analyzer import risk_analyzer
        
        # Generate dynamic risk areas around the coordinates
        risk_areas = risk_analyzer.generate_dynamic_risk_areas(center_lat, center_lon, radius_km=25)
        
        # Get safety recommendations
        safety_recommendations = risk_analyzer.get_safety_recommendations(risk_areas)
        
        # Get risk statistics
        risk_stats = risk_analyzer.get_risk_statistics(risk_areas)
        
        # Get location name
        location_name = get_location_name(center_lat, center_lon)
        
        # Auto-refresh every 5 minutes
        refresh_interval = 300  # 5 minutes in seconds
        
        context = {
            'center_lat': center_lat,
            'center_lon': center_lon,
            'location_name': location_name,
            'risk_areas': risk_areas,
            'safety_recommendations': safety_recommendations,
            'risk_stats': risk_stats,
            'refresh_interval': refresh_interval,
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        return render(request, 'hotspot_analysis.html', context)
        
    except Exception as e:
        print(f"Error in risk analysis view: {e}")
        context = {
            'error_message': f"Risk analysis could not be performed: {str(e)}",
            'center_lat': 20.5937,
            'center_lon': 78.9629
        }
        return render(request, 'hotspot_analysis.html', context)

# ---------------- VISUALIZATION VIEW ---------------- #

def visualizations(request):
    """Advanced analytics and visualizations"""
    try:
        # Get data for charts
        predictions = AccidentPrediction.objects.all()
        
        # Prepare chart data with safe field access
        chart_data = {
            'total_predictions': predictions.count(),
            'high_risk_count': 0,
            'weather_impact': 0,
            'recent_trends': predictions.filter(
                timestamp__gte=timezone.now() - timedelta(days=30)
            ).count(),
            'severity_distribution': {},
            'risk_distribution': {}
        }
        
        # Check if fields exist and add data safely
        if predictions.exists():
            first_prediction = predictions.first()
            
            # Add high risk count if confidence_score exists
            if hasattr(first_prediction, 'confidence_score'):
                chart_data['high_risk_count'] = predictions.filter(confidence_score__gte=0.7).count()
            
            # Add severity distribution if severity exists
            if hasattr(first_prediction, 'severity'):
                try:
                    severity_counts = predictions.values('severity').annotate(count=Count('severity'))
                    chart_data['severity_distribution'] = {item['severity']: item['count'] for item in severity_counts}
                except Exception as e:
                    print(f"Error getting severity distribution: {e}")
                    chart_data['severity_distribution'] = {}
            
            # Add risk distribution if confidence_score exists
            if hasattr(first_prediction, 'confidence_score'):
                try:
                    risk_ranges = [
                        (0.0, 0.3, 'Low'),
                        (0.3, 0.6, 'Medium'),
                        (0.6, 0.8, 'High'),
                        (0.8, 1.0, 'Very High')
                    ]
                    
                    risk_dist = {}
                    for low, high, label in risk_ranges:
                        if low == 0.0:
                            count = predictions.filter(confidence_score__gte=low, confidence_score__lte=high).count()
                        else:
                            count = predictions.filter(confidence_score__gt=low, confidence_score__lte=high).count()
                        risk_dist[label] = count
                    
                    chart_data['risk_distribution'] = risk_dist
                except Exception as e:
                    print(f"Error getting risk distribution: {e}")
                    chart_data['risk_distribution'] = {}
        
        print(f"Chart data prepared: {chart_data}")
        
        # Create charts with instant loading (no loading states)
        charts = []
        
        # 1. Total Predictions Over Time
        if predictions.exists():
            time_data = predictions.extra(select={'date': 'date(timestamp)'}).values('date').annotate(count=Count('id')).order_by('date')
            dates = [item['date'] for item in time_data]
            counts = [item['count'] for item in time_data]
            
            fig1 = go.Figure(data=go.Scatter(x=dates, y=counts, mode='lines+markers', line=dict(color='#d32f2f', width=3)))
            fig1.update_layout(
                title='Total Predictions Over Time',
                xaxis_title='Date',
                yaxis_title='Number of Predictions',
                template='plotly_white',
                height=400,
                showlegend=False
            )
            charts.append(('predictions_over_time', fig1))
        
        # 2. Risk Distribution
        if hasattr(first_prediction, 'confidence_score'):
            try:
                risk_ranges = [
                    (0.0, 0.3, 'Low'),
                    (0.3, 0.6, 'Medium'),
                    (0.6, 0.8, 'High'),
                    (0.8, 1.0, 'Very High')
                ]
                
                risk_dist = {}
                for low, high, label in risk_ranges:
                    if low == 0.0:
                        count = predictions.filter(confidence_score__gte=low, confidence_score__lte=high).count()
                    else:
                        count = predictions.filter(confidence_score__gt=low, confidence_score__lte=high).count()
                    risk_dist[label] = count
                
                fig2 = go.Figure(data=go.Pie(labels=list(risk_dist.keys()), values=list(risk_dist.values()), hole=0.4))
                fig2.update_layout(
                    title='Risk Distribution',
                    template='plotly_white',
                    height=400,
                    showlegend=True
                )
                fig2.update_traces(marker=dict(colors=['#4caf50', '#ff9800', '#f57c00', '#d32f2f']))
                charts.append(('risk_distribution', fig2))
            except Exception as e:
                print(f"Error creating risk distribution chart: {e}")
        
        # 3. Severity Distribution
        if hasattr(first_prediction, 'severity'):
            try:
                severity_counts = predictions.values('severity').annotate(count=Count('severity'))
                severity_labels = ['Minor', 'Moderate', 'Serious', 'Fatal']
                severity_values = [0, 0, 0, 0]
                
                for item in severity_counts:
                    severity_values[item['severity'] - 1] = item['count']
                
                fig3 = go.Figure(data=go.Bar(x=severity_labels, y=severity_values, marker_color=['#4caf50', '#ff9800', '#f57c00', '#d32f2f']))
                fig3.update_layout(
                    title='Severity Distribution',
                    xaxis_title='Severity Level',
                    yaxis_title='Count',
                    template='plotly_white',
                    height=400,
                    showlegend=False
                )
                charts.append(('severity_distribution', fig3))
            except Exception as e:
                print(f"Error creating severity distribution chart: {e}")
        
        # 4. Cluster Analysis
        cluster_counts = predictions.values('cluster').annotate(count=Count('cluster')).order_by('cluster')
        cluster_labels = [f'Cluster {item["cluster"]}' for item in cluster_counts]
        cluster_values = [item['count'] for item in cluster_counts]
        
        fig4 = go.Figure(data=go.Bar(x=cluster_labels, y=cluster_values, marker_color='#1976d2'))
        fig4.update_layout(
            title='Cluster Distribution',
            xaxis_title='Cluster',
            yaxis_title='Count',
            template='plotly_white',
            height=400,
            showlegend=False
        )
        charts.append(('cluster_distribution', fig4))
        
        # Convert charts to HTML with instant display
        chart_htmls = {}
        for chart_name, fig in charts:
            chart_htmls[chart_name] = fig.to_html(full_html=False, include_plotlyjs=False, config={'displayModeBar': False})
        
        context = {
            'chart_data': chart_data,
            'chart_htmls': chart_htmls,
            'total_charts': len(charts),
            'charts_ready': True
        }
        
    except Exception as e:
        print(f"Error in visualizations view: {e}")
        # Fallback data if there are any errors
        context = {
            'chart_data': {
                'total_predictions': 0,
                'high_risk_count': 0,
                'weather_impact': 0,
                'recent_trends': 0,
                'severity_distribution': {},
                'risk_distribution': {},
                'error': str(e)
            },
            'chart_htmls': {},
            'total_charts': 0,
            'charts_ready': False
        }
    
    return render(request, 'enhanced_visualization_simple.html', context)
