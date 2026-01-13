import os
import pickle
import mmap
import re
import gc
import orjson
from rapidfuzz import fuzz

class GameSearch:
    # Use slots to minimize memory overhead for the engine instance
    __slots__ = ['cache_path', 'names', 'ids', 'lookup_map', 'prefix_index', 'is_ready']

    def __init__(self, db_path="data/app_list.json"):
        self.cache_path = db_path + ".bin"
        self.names = []
        self.ids = []
        self.lookup_map = {}
        self.prefix_index = {}
        self.is_ready = False
        
        # Load logic: Try binary cache first, fallback to JSON bootstrap
        if not self._load_binary_cache():
            self._bootstrap_from_json(db_path)
        
        self._build_fast_index()
        self.is_ready = True

    def _load_binary_cache(self):
        """Loads data using pickle/mmap for high speed."""
        if not os.path.exists(self.cache_path):
            return False
        try:
            with open(self.cache_path, "rb") as f:
                # Memory map the file to read it as if it's in RAM
                with mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as mm:
                    self.names, self.ids = pickle.loads(mm)
            return True
        except Exception:
            return False

    def _bootstrap_from_json(self, path):
        """Converts raw Steam JSON to optimized binary format."""
        if not os.path.exists(path):
            self.names, self.ids = [], []
            return

        with open(path, "rb") as f:
            data = orjson.loads(f.read())
        
        # Steam API usually nests apps under ['applist']['apps'] or ['response']['apps']
        raw = data if isinstance(data, list) else (
            data.get('response', {}).get('apps') or 
            data.get('applist', {}).get('apps') or []
        )

        # Store as tuples for immutability and memory speed
        self.names = tuple(str(app['name']) for app in raw if app.get('name'))
        self.ids = tuple(int(app['appid']) for app in raw if app.get('name'))

        # Save to binary cache for future instant boots
        os.makedirs(os.path.dirname(self.cache_path), exist_ok=True)
        with open(self.cache_path, "wb") as f:
            pickle.dump((self.names, self.ids), f, protocol=pickle.HIGHEST_PROTOCOL)
        
        gc.collect()

    def _build_fast_index(self):
        """Creates an O(1) lookup map and a prefix-based substring index."""
        self.lookup_map = dict(zip(self.ids, self.names))
        
        # Prefix index: Maps the first 3 letters of every word to its list indices
        for i, name in enumerate(self.names):
            clean = name.lower()
            words = clean.split()
            for word in words:
                prefix = word[:3]
                if len(prefix) >= 2:
                    self.prefix_index.setdefault(prefix, []).append(i)

    def search(self, query: str, exclude_set: set = None, limit=15, threshold=60):
        """
        High-speed hybrid search: 
        1. Direct AppID lookup
        2. Prefix-filtered fuzzy matching
        """
        if not query: return []
        q = query.strip().lower()
        exclude_set = exclude_set or set()

        # Strategy A: Instant AppID Match
        if q.isdigit():
            aid = int(q)
            if aid in self.lookup_map and aid not in exclude_set:
                return [{"name": self.lookup_map[aid], "id": aid}]

        # Strategy B: Prefix Filtered Fuzzy Search
        # We only run fuzzy math on games that share the same first 3 letters
        results = []
        prefix = q[:3]
        candidate_indices = self.prefix_index.get(prefix, [])
        
        # If prefix yields nothing, fallback to a subset of the full list
        if not candidate_indices and len(q) > 3:
            candidate_indices = range(len(self.names))

        for idx in candidate_indices:
            name = self.names[idx]
            name_low = name.lower()
            
            # Substring check is extremely fast
            if q in name_low:
                aid = self.ids[idx]
                if aid not in exclude_set:
                    # Score the match using RapidFuzz
                    score = fuzz.ratio(q, name_low)
                    if score >= threshold:
                        results.append((score, name, aid))
            
            # Optimization: Stop early if we have enough high-quality matches
            if len(results) > 50: break

        # Sort by score and format for GUI
        results.sort(key=lambda x: x[0], reverse=True)
        return [{"name": n, "id": a} for _, n, a in results[:limit]]