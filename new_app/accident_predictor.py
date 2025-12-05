#!/usr/bin/env python3
"""
AI for Road Safety: Accident Hotspot Predictor
Advanced accident prediction system using weather, traffic, and location data
"""

import numpy as np
import pandas as pd
import requests
import json
from datetime import datetime, timedelta
import math

class AccidentHotspotPredictor:
    """Advanced accident hotspot prediction system"""
    
    def __init__(self):
        self.weather_api_base = "https://api.open-meteo.com/v1/forecast"
        self.risk_factors = {}
        
    def get_weather_data(self, latitude, longitude):
        """Fetch comprehensive weather data from OpenMeteo"""
        try:
            # Current weather parameters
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
            current_response = requests.get(self.weather_api_base, params=current_params, timeout=15)
            hourly_response = requests.get(self.weather_api_base, params=hourly_params, timeout=15)
            
            if current_response.status_code == 200 and hourly_response.status_code == 200:
                current_data = current_response.json()
                hourly_data = hourly_response.json()
                
                weather_data = {
                    'current': current_data.get('current', {}),
                    'hourly': hourly_data.get('hourly', {}),
                    'location': {
                        'latitude': latitude,
                        'longitude': longitude,
                        'timezone': hourly_data.get('timezone', 'UTC')
                    }
                }
                
                print(f"✅ Weather data fetched for ({latitude}, {longitude})")
                return weather_data
            else:
                print(f"❌ Weather API error: Current={current_response.status_code}, Hourly={hourly_response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error fetching weather data: {e}")
            return None
    
    def calculate_weather_risk(self, weather_data):
        """Calculate weather-based accident risk score"""
        if not weather_data or 'current' not in weather_data:
            return 0.0
        
        current = weather_data['current']
        risk_score = 0.0
        
        # Temperature risk (extremes are dangerous)
        temp = current.get('temperature_2m', 20)
        if temp < -10 or temp > 40:
            risk_score += 0.4
        elif temp < 0 or temp > 35:
            risk_score += 0.3
        elif temp < 5 or temp > 30:
            risk_score += 0.1
        
        # Visibility risk
        visibility = current.get('visibility', 10)
        if visibility < 1:
            risk_score += 0.5
        elif visibility < 3:
            risk_score += 0.4
        elif visibility < 5:
            risk_score += 0.2
        
        # Precipitation risk
        precipitation = current.get('precipitation', 0)
        if precipitation > 10:
            risk_score += 0.4
        elif precipitation > 5:
            risk_score += 0.3
        elif precipitation > 1:
            risk_score += 0.1
        
        # Wind risk
        wind_speed = current.get('wind_speed_10m', 0)
        if wind_speed > 40:
            risk_score += 0.4
        elif wind_speed > 25:
            risk_score += 0.3
        elif wind_speed > 15:
            risk_score += 0.1
        
        # Weather code risk (fog, storms, etc.)
        weather_code = current.get('weather_code', 0)
        high_risk_codes = [45, 48, 80, 81, 82, 95, 96, 99]  # Fog, heavy rain, storms
        medium_risk_codes = [51, 53, 55, 61, 63, 65, 71, 73, 75]  # Rain, snow
        
        if weather_code in high_risk_codes:
            risk_score += 0.4
        elif weather_code in medium_risk_codes:
            risk_score += 0.2
        
        return min(risk_score, 1.0)
    
    def calculate_traffic_risk(self, vehicles, road_type, time_of_day):
        """Calculate traffic-based accident risk"""
        risk_score = 0.0
        
        # Vehicle count risk
        if vehicles > 15:
            risk_score += 0.4
        elif vehicles > 10:
            risk_score += 0.3
        elif vehicles > 5:
            risk_score += 0.2
        
        # Road type risk
        road_risk = {
            0: 0.1,  # Residential
            1: 0.3,  # Collector
            2: 0.4,  # Arterial
            3: 0.5,  # Highway
            4: 0.6   # Expressway
        }
        risk_score += road_risk.get(road_type, 0.2)
        
        # Time of day risk (rush hours)
        hour = time_of_day.hour
        if hour in [7, 8, 17, 18, 19]:  # Rush hours
            risk_score += 0.3
        elif hour in [6, 9, 16, 20]:  # Near rush hours
            risk_score += 0.2
        
        return min(risk_score, 1.0)
    
    def calculate_location_risk(self, latitude, longitude, historical_data=None):
        """Calculate location-based accident risk using historical data"""
        risk_score = 0.2  # Base risk
        
        # Urban vs rural risk (simplified)
        # Major cities have higher accident rates
        major_cities = {
            (28.7041, 77.1025): 0.6,  # Delhi
            (19.0760, 72.8777): 0.5,  # Mumbai
            (12.9716, 77.5946): 0.5,  # Bengaluru
            (13.0827, 80.2707): 0.4,  # Chennai
            (22.5726, 88.3639): 0.4,  # Kolkata
        }
        
        for city_coords, city_risk in major_cities.items():
            distance = self.calculate_distance(latitude, longitude, city_coords[0], city_coords[1])
            if distance < 50:  # Within 50km of major city
                risk_score = max(risk_score, city_risk * (1 - distance/50))
                break
        
        # Historical accident density (if available)
        if historical_data:
            nearby_accidents = len(historical_data)
            if nearby_accidents > 20:
                risk_score += 0.3
            elif nearby_accidents > 10:
                risk_score += 0.2
            elif nearby_accidents > 5:
                risk_score += 0.1
        
        return min(risk_score, 1.0)
    
    def calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two coordinates in km"""
        R = 6371  # Earth's radius in km
        
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def predict_accident_risk(self, latitude, longitude, vehicles=5, road_type=0, historical_data=None):
        """Main prediction function - generates comprehensive accident risk assessment"""
        print(f"\n🔮 Predicting accident risk for coordinates ({latitude}, {longitude})")
        print("=" * 60)
        
        # Get weather data
        weather_data = self.get_weather_data(latitude, longitude)
        if not weather_data:
            print("❌ Could not fetch weather data, using default values")
            weather_data = {'current': {}}
        
        # Calculate risk factors
        weather_risk = self.calculate_weather_risk(weather_data)
        traffic_risk = self.calculate_traffic_risk(vehicles, road_type, datetime.now())
        location_risk = self.calculate_location_risk(latitude, longitude, historical_data)
        
        # Weighted combination of risk factors
        total_risk_score = (
            weather_risk * 0.35 +      # Weather has highest impact
            traffic_risk * 0.30 +      # Traffic conditions
            location_risk * 0.25 +     # Historical/location factors
            0.10                       # Base risk
        )
        
        # Determine severity level
        if total_risk_score > 0.8:
            severity = 4  # Fatal
            severity_text = "FATAL"
        elif total_risk_score > 0.6:
            severity = 3  # Serious
            severity_text = "SERIOUS"
        elif total_risk_score > 0.4:
            severity = 2  # Moderate
            severity_text = "MODERATE"
        else:
            severity = 1  # Minor
            severity_text = "MINOR"
        
        # Generate risk factors breakdown
        risk_factors = {
            'weather_risk': round(weather_risk, 3),
            'traffic_risk': round(traffic_risk, 3),
            'location_risk': round(location_risk, 3),
            'total_risk': round(total_risk_score, 3),
            'severity_level': severity,
            'severity_text': severity_text,
            'weather_condition': self.get_weather_description(weather_data.get('current', {}).get('weather_code', 0)),
            'temperature': weather_data.get('current', {}).get('temperature_2m', 'N/A'),
            'visibility': weather_data.get('current', {}).get('visibility', 'N/A'),
            'wind_speed': weather_data.get('current', {}).get('wind_speed_10m', 'N/A'),
            'precipitation': weather_data.get('current', {}).get('precipitation', 'N/A'),
            'prediction_timestamp': datetime.now().isoformat()
        }
        
        # Print prediction results
        print(f"🌡️  Temperature: {risk_factors['temperature']}°C")
        print(f"🌫️  Visibility: {risk_factors['visibility']} km")
        print(f"💨 Wind Speed: {risk_factors['wind_speed']} km/h")
        print(f"🌧️  Precipitation: {risk_factors['precipitation']} mm")
        print(f"☁️  Weather: {risk_factors['weather_condition']}")
        print(f"🚗 Vehicles: {vehicles}")
        print(f"🛣️  Road Type: {self.get_road_type_name(road_type)}")
        print("-" * 60)
        print(f"🌪️  Weather Risk: {weather_risk:.3f}")
        print(f"🚦 Traffic Risk: {traffic_risk:.3f}")
        print(f"📍 Location Risk: {location_risk:.3f}")
        print(f"⚠️  TOTAL RISK SCORE: {total_risk_score:.3f}")
        print(f"🚨 SEVERITY LEVEL: {severity_text}")
        print("=" * 60)
        
        return risk_factors
    
    def get_weather_description(self, weather_code):
        """Convert weather codes to readable descriptions"""
        weather_descriptions = {
            0: 'Clear sky', 1: 'Mainly clear', 2: 'Partly cloudy', 3: 'Overcast',
            45: 'Foggy', 48: 'Depositing rime fog',
            51: 'Light drizzle', 53: 'Moderate drizzle', 55: 'Dense drizzle',
            61: 'Slight rain', 63: 'Moderate rain', 65: 'Heavy rain',
            71: 'Slight snow', 73: 'Moderate snow', 75: 'Heavy snow',
            80: 'Slight rain showers', 81: 'Moderate rain showers', 82: 'Violent rain showers',
            95: 'Thunderstorm', 96: 'Thunderstorm with slight hail', 99: 'Thunderstorm with heavy hail'
        }
        return weather_descriptions.get(weather_code, 'Unknown')
    
    def get_road_type_name(self, road_type):
        """Convert road type codes to names"""
        road_types = {
            0: 'Residential Street',
            1: 'Collector Road',
            2: 'Arterial Road',
            3: 'Highway',
            4: 'Expressway'
        }
        return road_types.get(road_type, 'Unknown')
    
    def generate_hotspot_map_data(self, predictions):
        """Generate data for hotspot visualization"""
        if not predictions:
            return []
        
        hotspot_data = []
        for pred in predictions:
            hotspot_data.append({
                'latitude': pred.latitude,
                'longitude': pred.longitude,
                'risk_score': pred.confidence_score,
                'severity': pred.severity,
                'timestamp': pred.timestamp.isoformat(),
                'color': 'red' if pred.confidence_score > 0.7 else 'orange' if pred.confidence_score > 0.5 else 'green'
            })
        
        return hotspot_data

# Global predictor instance
predictor = AccidentHotspotPredictor()
