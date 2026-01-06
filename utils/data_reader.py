import yaml
import os
from typing import Dict, List, Any
import threading

class DataReader:
    """Class untuk membaca data dari file YAML dan mendistribusikan ke setiap VU"""
    
    def __init__(self, yaml_file_path: str):
        self.yaml_file_path = yaml_file_path
        self._data = None
        self._user_index = 0
        self._lock = threading.Lock()
        self.load_data()
    
    def load_data(self) -> None:
        """Load data dari file YAML"""
        try:
            with open(self.yaml_file_path, 'r', encoding='utf-8') as file:
                self._data = yaml.safe_load(file)
        except FileNotFoundError:
            raise FileNotFoundError(f"File {self.yaml_file_path} tidak ditemukan")
        except yaml.YAMLError as e:
            raise ValueError(f"Error parsing YAML: {e}")
    
    def get_user_data(self) -> Dict[str, Any]:
        """
        Mendapatkan data user untuk VU saat ini
        Setiap VU akan mendapat 1 data user secara berurutan
        """
        with self._lock:
            if not self._data or 'users' not in self._data:
                raise ValueError("Data users tidak ditemukan dalam file YAML")
            
            users = self._data['users']
            if not users:
                raise ValueError("List users kosong")
            
            # Ambil user berdasarkan index, reset ke 0 jika sudah mencapai akhir
            user_data = users[self._user_index % len(users)]
            self._user_index += 1
            
            return user_data
    
    def get_endpoints(self) -> Dict[str, str]:
        """Mendapatkan konfigurasi endpoints"""
        if not self._data or 'endpoints' not in self._data:
            raise ValueError("Data endpoints tidak ditemukan dalam file YAML")
        return self._data['endpoints']
    
    def get_config(self) -> Dict[str, Any]:
        """Mendapatkan konfigurasi testing"""
        if not self._data or 'test_config' not in self._data:
            return {
                'delay_min': 1,
                'delay_max': 3,
                'timeout': 30
            }
        return self._data['test_config']
    
    def get_total_users(self) -> int:
        """Mendapatkan total jumlah users dalam data"""
        if not self._data or 'users' not in self._data:
            return 0
        return len(self._data['users'])

# Instance global untuk digunakan di seluruh test
_data_reader_instance = None

def get_data_reader() -> DataReader:
    """Factory function untuk mendapatkan instance DataReader (singleton pattern)"""
    global _data_reader_instance
    if _data_reader_instance is None:
        current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        yaml_path = os.path.join(current_dir, 'data', 'test_data.yaml')
        _data_reader_instance = DataReader(yaml_path)
    return _data_reader_instance