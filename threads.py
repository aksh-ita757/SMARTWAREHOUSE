import os
import threading
import time
import random
from datetime import datetime

# Limits protect a publicly hosted instance from being flooded with threads.
MAX_PRODUCERS = int(os.environ.get('MAX_PRODUCERS', '10'))
MAX_CONSUMERS = int(os.environ.get('MAX_CONSUMERS', '10'))
MIN_RATE = 0.5
MAX_RATE = 30


def clamp_rate(value, default):
    """Seconds between operations, kept within [MIN_RATE, MAX_RATE]."""
    try:
        return min(max(float(value), MIN_RATE), MAX_RATE)
    except (TypeError, ValueError):
        return default


class ProducerThread(threading.Thread):
    def __init__(self, thread_id, warehouse, sync, logger, socketio, rate=2):
        super().__init__()
        self.thread_id = thread_id
        self.warehouse = warehouse
        self.sync = sync
        self.logger = logger
        self.socketio = socketio
        self.rate = rate
        self.running = True
        self.paused = False
        self.daemon = True
        
        self.categories = ['Electronics', 'Furniture', 'Clothing', 'Food', 'Books', 'Toys']
        self.item_names = {
            'Electronics': ['Laptop', 'Phone', 'Tablet', 'Monitor', 'Keyboard'],
            'Furniture': ['Chair', 'Desk', 'Sofa', 'Table', 'Cabinet'],
            'Clothing': ['Shirt', 'Pants', 'Jacket', 'Shoes', 'Hat'],
            'Food': ['Rice', 'Wheat', 'Sugar', 'Oil', 'Spices'],
            'Books': ['Novel', 'Textbook', 'Magazine', 'Comic', 'Encyclopedia'],
            'Toys': ['Doll', 'Car', 'Puzzle', 'Ball', 'Robot']
        }
    
    def run(self):
        while self.running:
            if self.paused:
                time.sleep(0.5)
                continue
            
            if self.sync.acquire_empty_slot(timeout=1):
                try:
                    category = random.choice(self.categories)
                    item_name = random.choice(self.item_names[category])
                    
                    item_data = {
                        'name': item_name,
                        'category': category,
                        'quantity': random.randint(1, 10),
                        'supplier': f'Supplier-{self.thread_id}'
                    }
                    
                    item, error = self.warehouse.add_item(item_data)
                    
                    if item:
                        self.logger.log_transaction('ADD', item, f'Producer-{self.thread_id}')
                        self.socketio.emit('item_added', {
                            'item': item,
                            'producer': f'Producer-{self.thread_id}',
                            'stats': self.warehouse.get_stats()
                        })
                        self.sync.release_full_slot()
                    else:
                        self.sync.release_empty_slot()
                        
                except Exception as e:
                    print(f"Producer {self.thread_id} error: {e}")
                    self.sync.release_empty_slot()
            
            time.sleep(self.rate)
    
    def stop(self):
        self.running = False
    
    def pause(self):
        self.paused = True
    
    def resume(self):
        self.paused = False
    
    def set_rate(self, rate):
        self.rate = rate


class ConsumerThread(threading.Thread):
    def __init__(self, thread_id, warehouse, sync, logger, socketio, rate=3):
        super().__init__()
        self.thread_id = thread_id
        self.warehouse = warehouse
        self.sync = sync
        self.logger = logger
        self.socketio = socketio
        self.rate = rate
        self.running = True
        self.paused = False
        self.daemon = True
    
    def run(self):
        while self.running:
            if self.paused:
                time.sleep(0.5)
                continue
            
            if self.sync.acquire_full_slot(timeout=1):
                try:
                    item, error = self.warehouse.remove_item()
                    
                    if item:
                        self.logger.log_transaction('REMOVE', item, f'Consumer-{self.thread_id}')
                        self.socketio.emit('item_removed', {
                            'item': item,
                            'consumer': f'Consumer-{self.thread_id}',
                            'stats': self.warehouse.get_stats()
                        })
                        self.sync.release_empty_slot()
                    else:
                        self.sync.release_full_slot()
                        
                except Exception as e:
                    print(f"Consumer {self.thread_id} error: {e}")
                    self.sync.release_full_slot()
            
            time.sleep(self.rate)
    
    def stop(self):
        self.running = False
    
    def pause(self):
        self.paused = True
    
    def resume(self):
        self.paused = False
    
    def set_rate(self, rate):
        self.rate = rate


class ThreadManager:
    def __init__(self, warehouse, sync, logger, socketio):
        self.warehouse = warehouse
        self.sync = sync
        self.logger = logger
        self.socketio = socketio
        self.producers = []
        self.consumers = []
        self.producer_counter = 1
        self.consumer_counter = 1
        self.lock = threading.Lock()

    def add_producer(self, rate=2):
        """Start a producer. Returns its id, or None if the limit is reached."""
        with self.lock:
            if len(self.producers) >= MAX_PRODUCERS:
                return None
            producer = ProducerThread(
                self.producer_counter,
                self.warehouse,
                self.sync,
                self.logger,
                self.socketio,
                rate
            )
            self.producers.append(producer)
            producer.start()
            self.producer_counter += 1
            return producer.thread_id

    def add_consumer(self, rate=3):
        """Start a consumer. Returns its id, or None if the limit is reached."""
        with self.lock:
            if len(self.consumers) >= MAX_CONSUMERS:
                return None
            consumer = ConsumerThread(
                self.consumer_counter,
                self.warehouse,
                self.sync,
                self.logger,
                self.socketio,
                rate
            )
            self.consumers.append(consumer)
            consumer.start()
            self.consumer_counter += 1
            return consumer.thread_id

    def remove_producer(self):
        with self.lock:
            if self.producers:
                producer = self.producers.pop()
                producer.stop()
                return True
            return False

    def remove_consumer(self):
        with self.lock:
            if self.consumers:
                consumer = self.consumers.pop()
                consumer.stop()
                return True
            return False
    
    def pause_all(self):
        for producer in self.producers:
            producer.pause()
        for consumer in self.consumers:
            consumer.pause()
    
    def resume_all(self):
        for producer in self.producers:
            producer.resume()
        for consumer in self.consumers:
            consumer.resume()
    
    def set_producer_rate(self, rate):
        for producer in self.producers:
            producer.set_rate(rate)
    
    def set_consumer_rate(self, rate):
        for consumer in self.consumers:
            consumer.set_rate(rate)
    
    def stop_all(self):
        with self.lock:
            for producer in self.producers:
                producer.stop()
            for consumer in self.consumers:
                consumer.stop()
            # Forget stopped threads so a later start doesn't double-count them.
            self.producers = []
            self.consumers = []
    
    def get_status(self):
        return {
            'producers': len(self.producers),
            'consumers': len(self.consumers),
            'producer_ids': [p.thread_id for p in self.producers],
            'consumer_ids': [c.thread_id for c in self.consumers]
        }