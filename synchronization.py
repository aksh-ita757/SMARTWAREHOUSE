import threading

class WarehouseSynchronization:
    def __init__(self, capacity):
        self.capacity = capacity
        self.empty_slots = threading.Semaphore(capacity)
        self.full_slots = threading.Semaphore(0)
        self.mutex = threading.Lock()
        
    def acquire_empty_slot(self, timeout=None):
        return self.empty_slots.acquire(timeout=timeout)
    
    def release_empty_slot(self):
        self.empty_slots.release()
    
    def acquire_full_slot(self, timeout=None):
        return self.full_slots.acquire(timeout=timeout)
    
    def release_full_slot(self):
        self.full_slots.release()
    
    def acquire_mutex(self):
        self.mutex.acquire()
    
    def release_mutex(self):
        self.mutex.release()