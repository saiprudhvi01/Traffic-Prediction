#!/usr/bin/env python3
"""
Test script to verify ML models are working correctly
"""

import os
import sys
import joblib
import numpy as np

def test_ml_models():
    """Test if ML models can be loaded and used"""
    print("Testing ML Models...")
    print("=" * 50)
    
    # Get the absolute path to the dataset directory
    current_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_dir = os.path.join(current_dir, 'new_app', 'dataset')
    
    print(f"Looking for models in: {dataset_dir}")
    
    # Check if directory exists
    if not os.path.exists(dataset_dir):
        print(f"❌ Dataset directory not found: {dataset_dir}")
        return False
    
    # List contents of dataset directory
    print(f"Contents of dataset directory:")
    try:
        files = os.listdir(dataset_dir)
        for file in files:
            print(f"  - {file}")
    except Exception as e:
        print(f"❌ Error listing directory: {e}")
        return False
    
    # Check for required model files
    kmeans_path = os.path.join(dataset_dir, 'kmeans_model_cldtst.pkl')
    scaler_path = os.path.join(dataset_dir, 'kmeans_scaler_cldtst.pkl')
    
    if not os.path.exists(kmeans_path):
        print(f"❌ KMeans model not found: {kmeans_path}")
        return False
    
    if not os.path.exists(scaler_path):
        print(f"❌ Scaler model not found: {scaler_path}")
        return False
    
    print(f"✅ All model files found!")
    
    # Try to load the models
    try:
        print("Loading KMeans model...")
        kmeans = joblib.load(kmeans_path)
        print(f"✅ KMeans model loaded successfully")
        print(f"   - Number of clusters: {kmeans.n_clusters}")
        print(f"   - Model type: {type(kmeans).__name__}")
        
        print("Loading Scaler model...")
        scaler = joblib.load(scaler_path)
        print(f"✅ Scaler model loaded successfully")
        print(f"   - Scaler type: {type(scaler).__name__}")
        
    except Exception as e:
        print(f"❌ Error loading models: {e}")
        return False
    
    # Test prediction with sample data
    try:
        print("\nTesting prediction with sample data...")
        
        # Sample input data: [latitude, longitude, vehicles, road_type]
        sample_data = np.array([[12.9716, 77.5946, 5, 0]])  # Bengaluru coordinates
        
        print(f"Sample input: {sample_data}")
        
        # Scale the data
        scaled_data = scaler.transform(sample_data)
        print(f"Scaled data: {scaled_data}")
        
        # Make prediction
        predicted_cluster = kmeans.predict(scaled_data)[0]
        print(f"✅ Prediction successful!")
        print(f"   - Predicted cluster: {predicted_cluster}")
        
        # Get cluster centers
        cluster_centers = kmeans.cluster_centers_
        print(f"   - Number of cluster centers: {len(cluster_centers)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during prediction: {e}")
        return False

def test_weather_api():
    """Test if weather API is accessible"""
    print("\nTesting Weather API...")
    print("=" * 50)
    
    try:
        import requests
        
        # Test coordinates (Delhi)
        lat, lon = 28.7041, 77.1025
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m"
        
        print(f"Testing API call to: {url}")
        
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            temp = data.get('current', {}).get('temperature_2m', 'N/A')
            print(f"✅ Weather API working!")
            print(f"   - Temperature in Delhi: {temp}°C")
            return True
        else:
            print(f"❌ Weather API returned status: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing weather API: {e}")
        return False

def main():
    """Main test function"""
    print("Traffic Accident Prediction System - ML Model Test")
    print("=" * 60)
    
    # Test ML models
    ml_success = test_ml_models()
    
    # Test weather API
    weather_success = test_weather_api()
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"ML Models: {'✅ PASS' if ml_success else '❌ FAIL'}")
    print(f"Weather API: {'✅ PASS' if weather_success else '❌ FAIL'}")
    
    if ml_success and weather_success:
        print("\n🎉 All tests passed! The system should work correctly.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
