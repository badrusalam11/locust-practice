"""
Test script untuk memverifikasi bahwa setiap VU mendapatkan data yang berbeda
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.data_reader import get_data_reader

def test_data_distribution():
    """Test untuk memastikan setiap VU mendapat data yang berbeda"""
    print("Testing data distribution untuk multiple VUs...")
    
    # Simulasi 5 VU yang meminta data
    data_reader = get_data_reader()
    
    print(f"Total users dalam data: {data_reader.get_total_users()}")
    print("\nData yang akan didistribusikan ke setiap VU:")
    
    for i in range(5):
        user_data = data_reader.get_user_data()
        print(f"VU {i+1}: User {user_data['username']} (ID: {user_data['id']}) dari {user_data['profile']['city']}")
    
    print("\nEndpoints configuration:")
    endpoints = data_reader.get_endpoints()
    for key, value in endpoints.items():
        print(f"  {key}: {value}")
    
    print("\nTest configuration:")
    config = data_reader.get_config()
    for key, value in config.items():
        print(f"  {key}: {value}")

if __name__ == "__main__":
    test_data_distribution()