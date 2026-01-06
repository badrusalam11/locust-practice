#!/usr/bin/env python3
"""
Quick test script untuk menjalankan Locust dengan konfigurasi sederhana
"""

import sys
import os

# Tambahkan current directory ke Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

def run_quick_test():
    """Jalankan quick test dengan 1 VU selama 30 detik"""
    print("🚀 Menjalankan quick test Locust...")
    print("📊 Konfigurasi: 1 VU, 30 detik, headless mode")
    print("🎯 Target: JSONPlaceholder API")
    print("=" * 50)
    
    # Import setelah path setup
    from locust.main import main
    
    # Setup arguments untuk Locust
    sys.argv = [
        "locust",
        "--headless",           # Tanpa web UI
        "--users", "1",         # 1 Virtual User
        "--spawn-rate", "1",    # Spawn 1 user per detik  
        "--run-time", "30s",    # Run selama 30 detik
        "--host", "https://jsonplaceholder.typicode.com",
        "--loglevel", "INFO"
    ]
    
    # Jalankan Locust
    main()

if __name__ == "__main__":
    run_quick_test()