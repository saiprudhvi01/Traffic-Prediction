#!/usr/bin/env python3
"""
Dynamic Risk Area Analyzer for Road Safety
Analyzes accident-prone areas near given coordinates
"""

import math
import random
from datetime import datetime, timedelta
import json

class RiskAreaAnalyzer:
    """Analyzes risk areas near given coordinates"""
    
    def __init__(self):
        # Pre-defined high-risk areas in major cities (no API needed)
        self.risk_zones = {
            'delhi': {
                'center': (28.7041, 77.1025),
                'high_risk_areas': [
                    {'lat': 28.7041, 'lon': 77.1025, 'risk': 0.85, 'type': 'Traffic Junction', 'description': 'High congestion area'},
                    {'lat': 28.6139, 'lon': 77.2090, 'risk': 0.78, 'type': 'School Zone', 'description': 'Peak hour traffic'},
                    {'lat': 28.7041, 'lon': 77.1025, 'risk': 0.82, 'type': 'Market Area', 'description': 'Pedestrian heavy zone'},
                    {'lat': 28.6139, 'lon': 77.2090, 'risk': 0.75, 'type': 'Hospital Zone', 'description': 'Emergency vehicle traffic'},
                    {'lat': 28.7041, 'lon': 77.1025, 'risk': 0.80, 'type': 'Construction Zone', 'description': 'Road work in progress'}
                ]
            },
            'mumbai': {
                'center': (19.0760, 72.8777),
                'high_risk_areas': [
                    {'lat': 19.0760, 'lon': 72.8777, 'risk': 0.88, 'type': 'Expressway', 'description': 'High-speed corridor'},
                    {'lat': 19.0170, 'lon': 72.8478, 'risk': 0.82, 'type': 'Port Area', 'description': 'Heavy vehicle traffic'},
                    {'lat': 19.0760, 'lon': 72.8777, 'risk': 0.79, 'type': 'Railway Station', 'description': 'Pedestrian crossing'},
                    {'lat': 19.0170, 'lon': 72.8478, 'risk': 0.76, 'type': 'Airport Road', 'description': 'Rush hour congestion'},
                    {'lat': 19.0760, 'lon': 72.8777, 'risk': 0.81, 'type': 'Shopping District', 'description': 'Weekend traffic'}
                ]
            },
            'chennai': {
                'center': (13.0827, 80.2707),
                'high_risk_areas': [
                    {'lat': 13.0827, 'lon': 80.2707, 'risk': 0.83, 'type': 'IT Corridor', 'description': 'Office rush hours'},
                    {'lat': 13.0827, 'lon': 80.2707, 'risk': 0.77, 'type': 'Beach Road', 'description': 'Tourist traffic'},
                    {'lat': 13.0827, 'lon': 80.2707, 'risk': 0.79, 'type': 'Port Area', 'description': 'Container traffic'},
                    {'lat': 13.0827, 'lon': 80.2707, 'risk': 0.74, 'type': 'University Zone', 'description': 'Student traffic'},
                    {'lat': 13.0827, 'lon': 80.2707, 'risk': 0.76, 'type': 'Industrial Area', 'description': 'Shift change traffic'}
                ]
            },
            'kolkata': {
                'center': (22.5726, 88.3639),
                'high_risk_areas': [
                    {'lat': 22.5726, 'lon': 88.3639, 'risk': 0.86, 'type': 'Howrah Bridge', 'description': 'Bridge congestion'},
                    {'lat': 22.5726, 'lon': 88.3639, 'risk': 0.80, 'type': 'Park Street', 'description': 'Entertainment district'},
                    {'lat': 22.5726, 'lon': 88.3639, 'risk': 0.78, 'type': 'Airport Road', 'description': 'International traffic'},
                    {'lat': 22.5726, 'lon': 88.3639, 'risk': 0.75, 'type': 'University Area', 'description': 'Academic traffic'},
                    {'lat': 22.5726, 'lon': 88.3639, 'risk': 0.77, 'type': 'Port Zone', 'description': 'Cargo traffic'}
                ]
            },
            'bengaluru': {
                'center': (12.9716, 77.5946),
                'high_risk_areas': [
                    {'lat': 12.9716, 'lon': 77.5946, 'risk': 0.89, 'type': 'IT Corridor', 'description': 'Tech rush hours'},
                    {'lat': 12.9716, 'lon': 77.5946, 'risk': 0.84, 'type': 'Airport Road', 'description': 'International traffic'},
                    {'lat': 12.9716, 'lon': 77.5946, 'risk': 0.81, 'type': 'Mall District', 'description': 'Weekend shopping'},
                    {'lat': 12.9716, 'lon': 77.5946, 'risk': 0.78, 'type': 'University Area', 'description': 'Student traffic'},
                    {'lat': 12.9716, 'lon': 77.5946, 'risk': 0.82, 'type': 'Hospital Zone', 'description': 'Emergency access'}
                ]
            }
        }
        
        # Risk factors that affect accident probability
        self.risk_factors = {
            'weather': ['Rain', 'Fog', 'Storm', 'Heat', 'Cold'],
            'traffic': ['Congestion', 'Rush Hour', 'Construction', 'Event Traffic'],
            'road': ['Potholes', 'Narrow Lanes', 'Sharp Turns', 'Steep Gradients'],
            'environment': ['School Zone', 'Hospital Zone', 'Market Area', 'Industrial Zone']
        }
    
    def calculate_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two coordinates in km"""
        R = 6371  # Earth's radius in km
        
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def find_nearest_city(self, latitude, longitude):
        """Find the nearest major city to the given coordinates"""
        min_distance = float('inf')
        nearest_city = None
        
        for city_name, city_data in self.risk_zones.items():
            distance = self.calculate_distance(
                latitude, longitude,
                city_data['center'][0], city_data['center'][1]
            )
            if distance < min_distance:
                min_distance = distance
                nearest_city = city_name
        
        return nearest_city, min_distance
    
    def generate_dynamic_risk_areas(self, latitude, longitude, radius_km=25):
        """Generate dynamic risk areas around the given coordinates"""
        nearest_city, distance = self.find_nearest_city(latitude, longitude)
        
        # Base risk areas from the nearest city
        base_areas_raw = self.risk_zones.get(nearest_city, {}).get('high_risk_areas', [])
        
        # Convert base areas to match dynamic areas format
        base_areas = []
        for area in base_areas_raw:
            base_areas.append({
                'latitude': area['lat'],
                'longitude': area['lon'],
                'risk_score': area['risk'],
                'risk_type': area['type'],
                'description': area['description'],
                'distance_km': round(self.calculate_distance(latitude, longitude, area['lat'], area['lon']), 1),
                'severity': self.get_severity_level(area['risk']),
                'color': self.get_risk_color(area['risk']),
                'last_updated': datetime.now().isoformat()
            })
        
        # Generate additional dynamic risk areas
        dynamic_areas = []
        
        # Generate 8-12 random risk areas around the coordinates
        num_areas = random.randint(8, 12)
        
        for i in range(num_areas):
            # Random offset within radius
            angle = (i * 360 / num_areas) + random.uniform(-15, 15)
            distance_km = random.uniform(2, radius_km)
            
            # Convert to lat/lon offset
            lat_offset = (distance_km / 111.32) * math.cos(math.radians(angle))
            lon_offset = (distance_km / (111.32 * math.cos(math.radians(latitude)))) * math.sin(math.radians(angle))
            
            new_lat = latitude + lat_offset
            new_lon = longitude + lon_offset
            
            # Generate realistic risk data
            risk_level = random.uniform(0.3, 0.95)
            
            # Risk types based on distance from center
            if distance_km < 5:
                risk_type = random.choice(['Traffic Junction', 'School Zone', 'Market Area', 'Hospital Zone'])
                description = f'High traffic area within {distance_km:.1f}km'
            elif distance_km < 15:
                risk_type = random.choice(['Arterial Road', 'Collector Road', 'Industrial Zone', 'Residential Area'])
                description = f'Medium risk zone at {distance_km:.1f}km'
            else:
                risk_type = random.choice(['Highway', 'Expressway', 'Rural Road', 'Suburban Area'])
                description = f'Lower risk area at {distance_km:.1f}km'
            
            # Adjust risk based on time of day
            current_hour = datetime.now().hour
            if current_hour in [7, 8, 17, 18, 19]:  # Rush hours
                risk_level *= 1.2
            elif current_hour in [6, 9, 16, 20]:  # Near rush hours
                risk_level *= 1.1
            
            risk_level = min(risk_level, 1.0)
            
            dynamic_areas.append({
                'latitude': round(new_lat, 6),
                'longitude': round(new_lon, 6),
                'risk_score': round(risk_level, 3),
                'risk_type': risk_type,
                'description': description,
                'distance_km': round(distance_km, 1),
                'severity': self.get_severity_level(risk_level),
                'color': self.get_risk_color(risk_level),
                'last_updated': datetime.now().isoformat()
            })
        
        # Combine base areas with dynamic areas
        all_areas = base_areas + dynamic_areas
        
        # Sort by risk score (highest first)
        all_areas.sort(key=lambda x: x['risk_score'], reverse=True)
        
        return all_areas
    
    def get_severity_level(self, risk_score):
        """Convert risk score to severity level"""
        if risk_score > 0.8:
            return 'FATAL'
        elif risk_score > 0.6:
            return 'SERIOUS'
        elif risk_score > 0.4:
            return 'MODERATE'
        else:
            return 'MINOR'
    
    def get_risk_color(self, risk_score):
        """Get color based on risk score"""
        if risk_score > 0.8:
            return '#d32f2f'  # Red
        elif risk_score > 0.6:
            return '#f57c00'  # Orange
        elif risk_score > 0.4:
            return '#fbc02d'  # Yellow
        else:
            return '#388e3c'  # Green
    
    def get_safety_recommendations(self, risk_areas):
        """Generate safety recommendations based on risk areas"""
        recommendations = []
        
        high_risk_count = len([area for area in risk_areas if area['risk_score'] > 0.7])
        moderate_risk_count = len([area for area in risk_areas if 0.4 < area['risk_score'] <= 0.7])
        
        if high_risk_count > 5:
            recommendations.append({
                'type': 'warning',
                'title': 'High Risk Zone Detected',
                'message': f'Found {high_risk_count} high-risk areas. Consider alternative routes.',
                'icon': '⚠️'
            })
        
        if moderate_risk_count > 8:
            recommendations.append({
                'type': 'info',
                'title': 'Moderate Risk Areas',
                'message': f'Multiple moderate risk zones detected. Drive with extra caution.',
                'icon': 'ℹ️'
            })
        
        # Specific recommendations based on risk types
        risk_types = [area['risk_type'] for area in risk_areas[:5]]
        
        if 'School Zone' in risk_types:
            recommendations.append({
                'type': 'info',
                'title': 'School Zone Alert',
                'message': 'Reduce speed and watch for children crossing.',
                'icon': '🏫'
            })
        
        if 'Construction Zone' in risk_types:
            recommendations.append({
                'type': 'warning',
                'title': 'Construction Area',
                'message': 'Expect delays and lane closures.',
                'icon': '🚧'
            })
        
        if 'Hospital Zone' in risk_types:
            recommendations.append({
                'type': 'info',
                'title': 'Hospital Zone',
                'message': 'Emergency vehicles may have priority. Stay alert.',
                'icon': '🏥'
            })
        
        # General safety tips
        recommendations.append({
            'type': 'success',
            'title': 'General Safety Tips',
            'message': 'Maintain safe distance, avoid distractions, and follow traffic rules.',
            'icon': '✅'
        })
        
        return recommendations
    
    def get_risk_statistics(self, risk_areas):
        """Generate statistics for the risk areas"""
        if not risk_areas:
            return {}
        
        total_areas = len(risk_areas)
        high_risk = len([area for area in risk_areas if area['risk_score'] > 0.7])
        moderate_risk = len([area for area in risk_areas if 0.4 < area['risk_score'] <= 0.7])
        low_risk = len([area for area in risk_areas if area['risk_score'] <= 0.4])
        
        avg_risk = sum(area['risk_score'] for area in risk_areas) / total_areas
        max_risk = max(area['risk_score'] for area in risk_areas)
        min_risk = min(area['risk_score'] for area in risk_areas)
        
        # Risk distribution by type
        risk_by_type = {}
        for area in risk_areas:
            risk_type = area['risk_type']
            if risk_type not in risk_by_type:
                risk_by_type[risk_type] = []
            risk_by_type[risk_type].append(area['risk_score'])
        
        type_avg_risk = {risk_type: sum(scores)/len(scores) for risk_type, scores in risk_by_type.items()}
        
        return {
            'total_areas': total_areas,
            'high_risk_count': high_risk,
            'moderate_risk_count': moderate_risk,
            'low_risk_count': low_risk,
            'average_risk': round(avg_risk, 3),
            'max_risk': round(max_risk, 3),
            'min_risk': round(min_risk, 3),
            'risk_by_type': type_avg_risk,
            'last_updated': datetime.now().isoformat()
        }

# Global analyzer instance
risk_analyzer = RiskAreaAnalyzer()
