from locust import HttpUser, task, between
import json
import random
from utils.data_reader import get_data_reader

class ApiUser(HttpUser):
    """
    Locust User yang menggunakan 1 data user dari YAML file
    Setiap VU (Virtual User) akan mendapatkan 1 data user yang unik
    """
    # Set wait time di class level
    wait_time = between(1, 3)  # Default wait time, akan diupdate di on_start jika ada config
    
    def on_start(self):
        """
        Method yang dipanggil saat VU pertama kali dimulai
        Di sini kita assign 1 data user untuk VU ini
        """
        # Inisialisasi data reader
        self.data_reader = get_data_reader()
        
        # Setiap VU mendapat 1 data user
        self.user_data = self.data_reader.get_user_data()
        self.endpoints = self.data_reader.get_endpoints()
        self.config = self.data_reader.get_config()
        
        # Set base URL
        self.client.base_url = self.endpoints['base_url']
        
        # Set wait time berdasarkan config
        # Note: wait_time harus didefinisikan di class level, bukan instance level
        # Update wait_time jika ada config berbeda
        if hasattr(self.__class__, 'wait_time'):
            self.__class__.wait_time = between(
                self.config['delay_min'], 
                self.config['delay_max']
            )
        
        print(f"VU dimulai dengan user: {self.user_data['username']} (ID: {self.user_data['id']})")
        
        # Login simulation
        self.login()
    
    def login(self):
        """Simulasi login menggunakan data user"""
        login_data = {
            "username": self.user_data['username'],
            "password": self.user_data['password']
        }
        
        with self.client.post(
            self.endpoints['login'],
            json=login_data,
            catch_response=True,
            name="Login"
        ) as response:
            if response.status_code == 404:
                # JSONPlaceholder tidak memiliki endpoint login real
                # Kita simulasikan sukses login
                response.success()
                print(f"Login simulasi berhasil untuk user: {self.user_data['username']}")
            else:
                response.failure(f"Unexpected response: {response.status_code}")
    
    @task(3)
    def get_user_profile(self):
        """Task untuk mengambil profil user (bobot 3)"""
        user_id = self.user_data['id']
        
        with self.client.get(
            f"{self.endpoints['users']}/{user_id}",
            name="Get User Profile",
            headers={"Authorization": f"Bearer {self.user_data['api_key']}"},
            catch_response=True
        ) as response:
            if response.status_code == 200:
                print(f"Berhasil mengambil profil user {self.user_data['username']}")
            else:
                print(f"Gagal mengambil profil user {self.user_data['username']}: {response.status_code}")
    
    @task(2)
    def get_posts(self):
        """Task untuk mengambil posts user (bobot 2)"""
        with self.client.get(
            self.endpoints['posts'],
            params={"userId": self.user_data['id']},
            name="Get User Posts",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                posts = response.json()
                print(f"User {self.user_data['username']} memiliki {len(posts)} posts")
            else:
                print(f"Gagal mengambil posts user {self.user_data['username']}: {response.status_code}")
    
    @task(1)
    def create_post(self):
        """Task untuk membuat post baru (bobot 1)"""
        post_data = {
            "title": f"Post dari {self.user_data['profile']['first_name']} {self.user_data['profile']['last_name']}",
            "body": f"Ini adalah post dari kota {self.user_data['profile']['city']}",
            "userId": self.user_data['id']
        }
        
        with self.client.post(
            self.endpoints['posts'],
            json=post_data,
            name="Create Post",
            catch_response=True
        ) as response:
            if response.status_code == 201:
                print(f"User {self.user_data['username']} berhasil membuat post")
            else:
                print(f"Gagal membuat post untuk user {self.user_data['username']}: {response.status_code}")
    
    @task(1)
    def update_profile(self):
        """Task untuk update profil user (bobot 1)"""
        updated_profile = {
            "id": self.user_data['id'],
            "name": f"{self.user_data['profile']['first_name']} {self.user_data['profile']['last_name']}",
            "username": self.user_data['username'],
            "email": self.user_data['email'],
            "address": {
                "city": self.user_data['profile']['city']
            },
            "website": f"https://{self.user_data['username']}.example.com"
        }
        
        with self.client.put(
            f"{self.endpoints['users']}/{self.user_data['id']}",
            json=updated_profile,
            name="Update Profile",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                print(f"Profile user {self.user_data['username']} berhasil diupdate")
            else:
                print(f"Gagal update profile user {self.user_data['username']}: {response.status_code}")
    
    def on_stop(self):
        """Method yang dipanggil saat VU berhenti"""
        print(f"VU dengan user {self.user_data['username']} telah selesai")

# Konfigurasi untuk menjalankan test
# if __name__ == "__main__":
#     import os
#     from locust.env import Environment
#     from locust.stats import stats_printer, stats_history
#     from locust.log import setup_logging
    
#     # Setup logging
#     setup_logging("INFO", None)
    
#     # Buat environment
#     env = Environment(user_classes=[ApiUser])
    
#     # Start stats printer
#     import gevent
#     gevent.spawn(stats_printer(env.stats))
#     gevent.spawn(stats_history, env.runner)
    
#     # Start runner dengan 1 VU
#     env.runner.start(1, spawn_rate=1)
    
#     # Run untuk 60 detik
#     gevent.spawn_later(60, lambda: env.runner.quit())
    
#     # Start web UI (opsional)
#     env.create_web_ui("127.0.0.1", 8089)
    
#     # Wait
#     env.runner.greenlet.join()