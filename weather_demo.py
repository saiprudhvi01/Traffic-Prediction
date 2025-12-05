#!/usr/bin/env python3
"""
Weather API Integration Demo Script
Demonstrates the weather data fetching and processing capabilities
"""

import requests
import json
from datetime import datetime
import time

def get_weather_data(latitude, longitude):
    """
    Fetch comprehensive weather data from Open-Meteo API
    
    Args:
        latitude (float): Latitude coordinate
        longitude (float): Longitude coordinate
    
    Returns:
        dict: Weather data including current conditions and forecast
    """
    try:
        print(f"🌍 Fetching weather data for coordinates: ({latitude}, {longitude})")
        
        # Current weather
        current_url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,wind_direction_10m,pressure_msl,visibility,uv_index"
        
        # Hourly forecast for next 24 hours
        hourly_url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&hourly=temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m,wind_direction_10m,pressure_msl,visibility,uv_index&timezone=auto"
        
        print("📡 Making API requests...")
        
        current_response = requests.get(current_url, timeout=10)
        hourly_response = requests.get(hourly_url, timeout=10)
        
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
            
            print("✅ Weather data fetched successfully!")
            return weather_data
        else:
            print(f"❌ API Error: {current_response.status_code}")
            return {"error": f"API Error: {current_response.status_code}"}
            
    except Exception as e:
        print(f"❌ Error fetching weather data: {str(e)}")
        return {"error": str(e)}

def interpret_weather_code(code):
    """
    Convert weather codes to readable descriptions
    
    Args:
        code (int): Weather condition code
    
    Returns:
        str: Human-readable weather description
    """
    weather_codes = {
        0: 'Clear sky',
        1: 'Mainly clear',
        2: 'Partly cloudy',
        3: 'Overcast',
        45: 'Foggy',
        48: 'Depositing rime fog',
        51: 'Light drizzle',
        53: 'Moderate drizzle',
        55: 'Dense drizzle',
        61: 'Slight rain',
        63: 'Moderate rain',
        65: 'Heavy rain',
        71: 'Slight snow',
        73: 'Moderate snow',
        75: 'Heavy snow',
        80: 'Slight rain showers',
        81: 'Moderate rain showers',
        82: 'Violent rain showers',
        95: 'Thunderstorm',
        96: 'Thunderstorm with slight hail',
        99: 'Thunderstorm with heavy hail'
    }
    return weather_codes.get(code, 'Unknown')

def calculate_weather_risk(weather_data):
    """
    Calculate risk score based on weather conditions
    
    Args:
        weather_data (dict): Weather data from API
    
    Returns:
        float: Risk score between 0 and 1
    """
    current = weather_data.get('current', {})
    
    risk_score = 0.0
    
    # Temperature risk (extremes are dangerous)
    temp = current.get('temperature_2m', 20)
    if temp < -10 or temp > 40:
        risk_score += 0.3
        print(f"🌡️ Temperature risk: High (Temperature: {temp}°C)")
    elif temp < 0 or temp > 35:
        risk_score += 0.2
        print(f"🌡️ Temperature risk: Medium (Temperature: {temp}°C)")
    else:
        print(f"🌡️ Temperature risk: Low (Temperature: {temp}°C)")
    
    # Visibility risk
    visibility = current.get('visibility', 10)
    if visibility < 1:
        risk_score += 0.4
        print(f"👁️ Visibility risk: Critical (Visibility: {visibility} km)")
    elif visibility < 5:
        risk_score += 0.2
        print(f"👁️ Visibility risk: High (Visibility: {visibility} km)")
    else:
        print(f"👁️ Visibility risk: Low (Visibility: {visibility} km)")
    
    # Precipitation risk
    precipitation = current.get('precipitation', 0)
    if precipitation > 5:
        risk_score += 0.3
        print(f"🌧️ Precipitation risk: High ({precipitation} mm)")
    elif precipitation > 1:
        risk_score += 0.1
        print(f"🌧️ Precipitation risk: Medium ({precipitation} mm)")
    else:
        print(f"🌧️ Precipitation risk: Low ({precipitation} mm)")
    
    # Wind risk
    wind_speed = current.get('wind_speed_10m', 0)
    if wind_speed > 30:
        risk_score += 0.3
        print(f"💨 Wind risk: High ({wind_speed} km/h)")
    elif wind_speed > 20:
        risk_score += 0.1
        print(f"💨 Wind risk: Medium ({wind_speed} km/h)")
    else:
        print(f"💨 Wind risk: Low ({wind_speed} km/h)")
    
    # Weather code risk
    weather_code = current.get('weather_code', 0)
    weather_desc = interpret_weather_code(weather_code)
    
    if weather_code in [45, 48, 80, 81, 82, 95, 96, 99]:  # Fog, heavy rain, storms
        risk_score += 0.4
        print(f"🌩️ Weather risk: Critical ({weather_desc})")
    elif weather_code in [51, 53, 55, 61, 63, 65, 71, 73, 75]:  # Rain, snow
        risk_score += 0.2
        print(f"🌩️ Weather risk: Medium ({weather_desc})")
    else:
        print(f"🌩️ Weather risk: Low ({weather_desc})")
    
    final_score = min(risk_score, 1.0)
    print(f"\n🎯 Total Weather Risk Score: {final_score:.2f}")
    
    if final_score > 0.8:
        print("🚨 HIGH RISK: Dangerous weather conditions detected!")
    elif final_score > 0.6:
        print("⚠️ MEDIUM-HIGH RISK: Exercise caution")
    elif final_score > 0.4:
        print("⚠️ MEDIUM RISK: Be aware of conditions")
    else:
        print("✅ LOW RISK: Safe weather conditions")
    
    return final_score

def display_weather_summary(weather_data):
    """
    Display a formatted summary of weather data
    
    Args:
        weather_data (dict): Weather data from API
    """
    current = weather_data.get('current', {})
    location = weather_data.get('location', {})
    
    print("\n" + "="*60)
    print("🌤️  WEATHER SUMMARY REPORT")
    print("="*60)
    
    print(f"📍 Location: ({location.get('latitude')}, {location.get('longitude')})")
    print(f"🕐 Timezone: {location.get('timezone')}")
    print(f"📅 Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    print("\n🌡️  CURRENT CONDITIONS:")
    print(f"   Temperature: {current.get('temperature_2m', 'N/A')}°C")
    print(f"   Feels Like: {current.get('apparent_temperature', 'N/A')}°C")
    print(f"   Humidity: {current.get('relative_humidity_2m', 'N/A')}%")
    print(f"   Pressure: {current.get('pressure_msl', 'N/A')} hPa")
    
    print("\n💨 WIND & VISIBILITY:")
    print(f"   Wind Speed: {current.get('wind_speed_10m', 'N/A')} km/h")
    print(f"   Wind Direction: {current.get('wind_direction_10m', 'N/A')}°")
    print(f"   Visibility: {current.get('visibility', 'N/A')} km")
    
    print("\n🌧️  PRECIPITATION & UV:")
    print(f"   Precipitation: {current.get('precipitation', 'N/A')} mm")
    print(f"   UV Index: {current.get('uv_index', 'N/A')}")
    
    # Weather description
    weather_code = current.get('weather_code', 0)
    weather_desc = interpret_weather_code(weather_code)
    print(f"   Weather: {weather_desc} (Code: {weather_code})")
    
    print("\n📊 HOURLY FORECAST (Next 6 hours):")
    hourly = weather_data.get('hourly', {})
    if hourly and 'time' in hourly:
        for i in range(min(6, len(hourly['time']))):
            time_str = hourly['time'][i].split('T')[1][:5]  # Extract HH:MM
            temp = hourly['temperature_2m'][i]
            weather = interpret_weather_code(hourly['weather_code'][i])
            precip = hourly['precipitation'][i]
            print(f"   {time_str}: {temp}°C, {weather}, {precip}mm")

def demo_weather_integration():
    """
    Main demo function showcasing weather integration
    """
    print("🚗 TRAFFIC PREDICTOR - WEATHER INTEGRATION DEMO")
    print("="*60)
    
    # Demo coordinates (Bangalore, India)
    demo_locations = [
        {"name": "Bangalore, India", "lat": 12.9716, "lon": 77.5946},
        {"name": "Mumbai, India", "lat": 19.0760, "lon": 72.8777},
        {"name": "Delhi, India", "lat": 28.7041, "lon": 77.1025}
    ]
    
    for location in demo_locations:
        print(f"\n{'='*60}")
        print(f"📍 Testing location: {location['name']}")
        print(f"{'='*60}")
        
        # Fetch weather data
        weather_data = get_weather_data(location['lat'], location['lon'])
        
        if "error" not in weather_data:
            # Display weather summary
            display_weather_summary(weather_data)
            
            # Calculate and display risk assessment
            print(f"\n🎯 RISK ASSESSMENT FOR {location['name'].upper()}:")
            print("-" * 40)
            risk_score = calculate_weather_risk(weather_data)
            
            # Traffic safety recommendations
            print(f"\n🚦 TRAFFIC SAFETY RECOMMENDATIONS:")
            print("-" * 40)
            if risk_score > 0.7:
                print("   • Reduce speed significantly")
                print("   • Increase following distance")
                print("   • Use hazard lights if necessary")
                print("   • Consider delaying travel if possible")
            elif risk_score > 0.5:
                print("   • Moderate speed reduction")
                print("   • Increase following distance")
                print("   • Be extra cautious at intersections")
            else:
                print("   • Normal driving conditions")
                print("   • Standard safety practices apply")
            
            # Wait between API calls to be respectful
            if location != demo_locations[-1]:  # Don't wait after last location
                print("\n⏳ Waiting 2 seconds before next location...")
                time.sleep(2)
        else:
            print(f"❌ Failed to fetch weather data: {weather_data['error']}")
    
    print(f"\n{'='*60}")
    print("🎉 WEATHER INTEGRATION DEMO COMPLETED!")
    print("="*60)
    print("\nThis demo showcases:")
    print("✅ Real-time weather data fetching")
    print("✅ Weather code interpretation")
    print("✅ Risk assessment calculation")
    print("✅ Traffic safety recommendations")
    print("✅ Multi-location testing")
    print("✅ Error handling and validation")

if __name__ == "__main__":
    try:
        demo_weather_integration()
    except KeyboardInterrupt:
        print("\n\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed with error: {str(e)}")
        print("Please check your internet connection and try again")
