from collections import deque
from datetime import datetime
import threading

class WarehouseBuffer:
    def __init__(self, capacity=50):
        self.capacity = capacity
        self.inventory = deque()
        self.item_counter = 1
        self.lock = threading.Lock()
        
    def get_current_stock(self):
        with self.lock:
            return len(self.inventory)
    
    def get_available_space(self):
        with self.lock:
            return self.capacity - len(self.inventory)
    
    def is_full(self):
        with self.lock:
            return len(self.inventory) >= self.capacity
    
    def is_empty(self):
        with self.lock:
            return len(self.inventory) == 0
    
    def add_item(self, item_data):
        with self.lock:
            if len(self.inventory) >= self.capacity:
                return None, "Warehouse is full"
            
            item = {
                'id': f'ITEM-{self.item_counter:04d}',
                'name': item_data.get('name', 'Generic Item'),
                'category': item_data.get('category', 'General'),
                'quantity': item_data.get('quantity', 1),
                'timestamp': datetime.now().isoformat(),
                'supplier': item_data.get('supplier', 'Unknown')
            }
            self.item_counter += 1
            self.inventory.append(item)
            return item, None
    
    def remove_item(self):
        with self.lock:
            if len(self.inventory) == 0:
                return None, "Warehouse is empty"
            
            item = self.inventory.popleft()
            return item, None
    
    def get_inventory_list(self):
        with self.lock:
            return list(self.inventory)
    
    def get_stats(self):
        with self.lock:
            return {
                'current_stock': len(self.inventory),
                'capacity': self.capacity,
                'available_space': self.capacity - len(self.inventory),
                'utilization': (len(self.inventory) / self.capacity) * 100
            }