# -*- coding: utf-8 -*-
"""缓存层：优先 Redis，不可用时降级为进程内内存缓存"""
import pickle
import threading
import time


class MemoryCache:
    def __init__(self):
        self._store = {}
        self._lock = threading.RLock()

    def get(self, key):
        with self._lock:
            item = self._store.get(key)
            if not item:
                return None
            value, expire = item
            if expire and time.time() > expire:
                self._store.pop(key, None)
                return None
            return value

    def set(self, key, value, ttl=3600):
        with self._lock:
            self._store[key] = (value, time.time() + ttl if ttl else None)

    def delete(self, key):
        with self._lock:
            self._store.pop(key, None)

    def clear(self):
        with self._lock:
            self._store.clear()


class RedisCache:
    def __init__(self, url):
        import redis
        self.client = redis.from_url(url, socket_connect_timeout=2, socket_timeout=2)
        self.client.ping()

    def get(self, key):
        raw = self.client.get(key)
        return pickle.loads(raw) if raw else None

    def set(self, key, value, ttl=3600):
        self.client.setex(key, int(ttl), pickle.dumps(value))

    def delete(self, key):
        self.client.delete(key)

    def clear(self):
        self.client.flushdb()


def create_cache(config):
    if config.get("CACHE_ENABLED"):
        try:
            return RedisCache(config["REDIS_URL"])
        except Exception as e:
            print(f"[cache] Redis 不可用，降级为内存缓存: {e}")
    return MemoryCache()
