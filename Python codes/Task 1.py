"""
Delivery Route Optimizer - Enhanced Edition with 2-Opt
Professional GUI with Real Street Maps & Advanced Visualization

Features:
- UK Postcode lookup (free, no API key needed)
- Google Maps geocoding for international addresses
- Real OpenStreetMap visualization in browser
- Animated route drawing with moving vehicle marker
- Distance labels on each segment
- THREE-way algorithm comparison maps (NN, BFS, 2-Opt)
- Time complexity visualization in separate tab with explanations
- Space complexity display
- Compare Nearest Neighbour vs Best-First Search vs 2-Opt
- Professional high-fidelity GUI
- Export results
- NO API KEY REQUIRED for maps!

Author: Shabian Jashone Sasikumar
Date: December 2025
"""

import math
import time
import itertools
import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
from typing import List, Tuple, Dict, Optional, Set
from abc import ABC, abstractmethod
import urllib.request
import urllib.parse
import webbrowser
import tempfile
import os
import heapq
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import threading


# ============================================================================
# CONFIGURATION
# ============================================================================

GOOGLE_GEOCODING_API_KEY = os.environ.get("GOOGLE_MAPS_API_KEY", "")
GOOGLE_DISTANCE_MATRIX_API_KEY = os.environ.get("GOOGLE_MAPS_API_KEY", "")

POSTCODES_IO_API = "https://api.postcodes.io/postcodes/"
GOOGLE_GEOCODING_API = "https://maps.googleapis.com/maps/api/geocode/json"
GOOGLE_DISTANCE_MATRIX_API = "https://maps.googleapis.com/maps/api/distancematrix/json"

# Professional color scheme
COLOR_PRIMARY = "#2E86AB"
COLOR_SECONDARY = "#A23B72"
COLOR_TERTIARY = "#F18F01"
COLOR_SUCCESS = "#06A77D"
COLOR_WARNING = "#F18F01"
COLOR_DANGER = "#C73E1D"
COLOR_BG = "#F5F7FA"
COLOR_TEXT = "#2C3E50"


# ============================================================================
# GEOCODING SERVICES
# ============================================================================

class GeocodingService:

    @staticmethod
    def lookup_uk_postcode(postcode: str):
        try:
            clean = postcode.replace(" ", "").upper()
            url = f"{POSTCODES_IO_API}{clean}"

            with urllib.request.urlopen(url, timeout=5) as r:
                data = json.loads(r.read().decode())
                if data.get("status") == 200:
                    d = data["result"]
                    lat = d["latitude"]
                    lon = d["longitude"]
                    pc = d["postcode"]
                    return lat, lon, pc
            return None
        except:
            return None

    @staticmethod
    def lookup_google_address(address: str):
        try:
            params = {"address": address, "key": GOOGLE_GEOCODING_API_KEY}
            url = f"{GOOGLE_GEOCODING_API}?{urllib.parse.urlencode(params)}"

            with urllib.request.urlopen(url, timeout=5) as r:
                data = json.loads(r.read().decode())
                if data.get("status") == "OK":
                    res = data["results"][0]
                    lat = res["geometry"]["location"]["lat"]
                    lon = res["geometry"]["location"]["lng"]
                    formatted = res["formatted_address"]
                    return lat, lon, formatted
            return None
        except:
            return None

    @staticmethod
    def _looks_like_uk_postcode(text):
        t = text.replace(" ", "").upper()
        if 5 <= len(t) <= 7 and any(c.isdigit() for c in t) and any(c.isalpha() for c in t):
            return True
        return False

    @staticmethod
    def lookup_address(addr: str):
        if GeocodingService._looks_like_uk_postcode(addr):
            r = GeocodingService.lookup_uk_postcode(addr)
            if r:
                lat, lon, f = r
                return lat, lon, f, "UK Postcodes"

            r = GeocodingService.lookup_google_address(addr)
            if r:
                lat, lon, f = r
                return lat, lon, f, "Google Maps"
            return None

        # Non-UK → Google
        r = GeocodingService.lookup_google_address(addr)
        if r:
            lat, lon, f = r
            return lat, lon, f, "Google Maps"

        # fallback
        r = GeocodingService.lookup_uk_postcode(addr)
        if r:
            lat, lon, f = r
            return lat, lon, f, "UK Postcodes"

        return None


# ============================================================================
# DISTANCE SERVICES
# ============================================================================

class DistanceService:

    @staticmethod
    def haversine_distance(c1, c2):
        lat1, lon1 = c1
        lat2, lon2 = c2

        R = 6371.0
        a_lat = math.radians(lat1)
        a_lon = math.radians(lon1)
        b_lat = math.radians(lat2)
        b_lon = math.radians(lon2)

        dlat = b_lat - a_lat
        dlon = b_lon - a_lon

        a = math.sin(dlat/2)**2 + math.cos(a_lat)*math.cos(b_lat)*math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        return R * c

    @staticmethod
    def google_driving_distance(c1, c2):
        try:
            o = f"{c1[0]},{c1[1]}"
            d = f"{c2[0]},{c2[1]}"

            params = {
                "origins": o,
                "destinations": d,
                "units": "metric",
                "key": GOOGLE_DISTANCE_MATRIX_API_KEY
            }
            url = f"{GOOGLE_DISTANCE_MATRIX_API}?{urllib.parse.urlencode(params)}"

            with urllib.request.urlopen(url, timeout=5) as r:
                data = json.loads(r.read().decode())
                if data.get("status") == "OK":
                    e = data["rows"][0]["elements"][0]
                    if e["status"] == "OK":
                        return e["distance"]["value"] / 1000
        except:
            return None

        return None


# ============================================================================
# LONDON LANDMARKS
# ============================================================================

LONDON_LOCATIONS = {
    'Buckingham Palace': (51.5014, -0.1419),
    'Tower of London': (51.5081, -0.0759),
    'Big Ben': (51.5007, -0.1246),
    'London Eye': (51.5033, -0.1195),
    'St Pauls Cathedral': (51.5138, -0.0984),
    'Trafalgar Square': (51.5080, -0.1281),
    'Piccadilly Circus': (51.5100, -0.1340),
    'Covent Garden': (51.5117, -0.1234),
    'British Museum': (51.5194, -0.1270),
    'Oxford Circus': (51.5152, -0.1419),
    'Kings Cross Station': (51.5308, -0.1238),
    'Liverpool Street Station': (51.5179, -0.0817),
    'Paddington Station': (51.5154, -0.1755),
    'Victoria Station': (51.4952, -0.1441),
    'Waterloo Station': (51.5031, -0.1132),
    'Canary Wharf': (51.5054, -0.0235),
    'Bank of England': (51.5142, -0.0886),
    'The Shard': (51.5045, -0.0865),
    'Harrods': (51.4994, -0.1634),
    'Selfridges': (51.5145, -0.1527),
    'Camden Market': (51.5413, -0.1460),
}


# ============================================================================
# GRAPH STRUCTURE
# ============================================================================

class Graph:
    def __init__(self):
        self.vertices: List[str] = []
        self.coords: Dict[str, Tuple[float, float]] = {}
        self.adj: List[List[float]] = []

    def add_vertex(self, vid: str, c: Tuple[float, float]):
        self.vertices.append(vid)
        self.coords[vid] = c

        # Expand adjacency matrix
        n = len(self.vertices)
        for row in self.adj:
            row.append(float("inf"))
        self.adj.append([float("inf")] * n)
        self.adj[-1][-1] = 0

    def get_distance(self, A, B):
        i = self.vertices.index(A)
        j = self.vertices.index(B)
        return self.adj[i][j]

    def build_from_coordinates(self, use_google=False):
        N = len(self.vertices)
        for i in range(N):
            for j in range(N):
                if i == j:
                    self.adj[i][j] = 0
                else:
                    a = self.coords[self.vertices[i]]
                    b = self.coords[self.vertices[j]]
                    if use_google:
                        d = DistanceService.google_driving_distance(a, b)
                        if d is None:
                            d = DistanceService.haversine_distance(a, b)
                    else:
                        d = DistanceService.haversine_distance(a, b)
                    self.adj[i][j] = d


# ============================================================================
# TOUR CLASS
# ============================================================================

class Tour:
    def __init__(self, vertices_sequence: List[str], total_distance: float,
                 algorithm_used: str, execution_time: float,
                 time_complexity: str, space_complexity: str):
        self.vertices_sequence = vertices_sequence
        self.total_distance = total_distance
        self.algorithm_used = algorithm_used
        self.execution_time = execution_time
        self.time_complexity = time_complexity
        self.space_complexity = space_complexity


# ============================================================================
# TSP SOLVERS BASE CLASS
# ============================================================================

class TSPSolver(ABC):
    def __init__(self, graph: Graph, start_vertex: str):
        self.graph = graph
        self.start = start_vertex

    def calculate_length(self, seq: List[str]):
        d = 0
        for i in range(len(seq) - 1):
            d += self.graph.get_distance(seq[i], seq[i + 1])
        return d

    @abstractmethod
    def solve(self):
        pass


# ============================================================================
# NEAREST NEIGHBOUR (NN) ALGORITHM
# Time Complexity:   O(n²)
# Space Complexity:  O(n)
# ============================================================================

class NearestNeighbourSolver(TSPSolver):

    def solve(self):
        t0 = time.time()
        visited = set()
        path = [self.start]
        visited.add(self.start)

        while len(visited) < len(self.graph.vertices):
            current = path[-1]
            best_v = None
            best_d = float("inf")

            for v in self.graph.vertices:
                if v not in visited:
                    d = self.graph.get_distance(current, v)
                    if d < best_d:
                        best_d = d
                        best_v = v

            path.append(best_v)
            visited.add(best_v)

        path.append(self.start)
        t1 = time.time()

        dist = self.calculate_length(path)

        return Tour(
            path,
            dist,
            "Nearest Neighbour",
            t1 - t0,
            "O(n²)",
            "O(n)"
        )


# ============================================================================
# GREEDY BEST-FIRST SEARCH (HEURISTIC)
# Time Complexity:   O(n² log n)
# Space Complexity:  O(n)
# ============================================================================

class BestFirstSearchSolver(TSPSolver):

    def solve(self):
        t0 = time.time()
        visited = set([self.start])
        path = [self.start]

        pq = []  # priority queue: (distance, from, to)
        current = self.start

        # push edges from start
        for v in self.graph.vertices:
            if v != current:
                heapq.heappush(pq, (self.graph.get_distance(current, v), current, v))

        while len(visited) < len(self.graph.vertices):
            dist, a, b = heapq.heappop(pq)

            if b in visited:
                continue

            visited.add(b)
            path.append(b)

            # push new outgoing edges
            for v in self.graph.vertices:
                if v not in visited:
                    heapq.heappush(pq, (self.graph.get_distance(b, v), b, v))

        path.append(self.start)
        t1 = time.time()

        total = self.calculate_length(path)

        return Tour(
            path,
            total,
            "Best First Search",
            t1 - t0,
            "O(n² log n)",
            "O(n)"
        )


# ============================================================================
# 2-OPT LOCAL SEARCH ALGORITHM
# Time Complexity:   O(n²) per iteration, typically O(n²) to O(n³) total
# Space Complexity:  O(n)
# ============================================================================

class TwoOptSolver(TSPSolver):

    def solve(self):
        t0 = time.time()

        # Start with nearest neighbour solution
        nn_solver = NearestNeighbourSolver(self.graph, self.start)
        nn_tour = nn_solver.solve()
        path = nn_tour.vertices_sequence[:-1]  # Remove return to start

        improved = True
        iterations = 0

        while improved:
            improved = False
            iterations += 1

            for i in range(1, len(path) - 2):
                for j in range(i + 1, len(path)):
                    if j - i == 1:
                        continue

                    # Calculate change in distance
                    a, b = path[i - 1], path[i]
                    c, d = path[j], path[(j + 1) % len(path)]

                    current_dist = self.graph.get_distance(a, b) + self.graph.get_distance(c, d)
                    new_dist = self.graph.get_distance(a, c) + self.graph.get_distance(b, d)

                    if new_dist < current_dist:
                        # Reverse the segment between i and j
                        path[i:j + 1] = reversed(path[i:j + 1])
                        improved = True
                        break

                if improved:
                    break

        path.append(self.start)
        t1 = time.time()

        dist = self.calculate_length(path)

        return Tour(
            path,
            dist,
            "2-Opt Local Search",
            t1 - t0,
            "O(n²) to O(n³)",
            "O(n)"
        )


# ============================================================================
# COMPARISON RESULT HOLDER
# ============================================================================

class ComparisonResult:
    def __init__(self, nn: Tour, bfs: Tour, opt2: Tour):
        self.nn = nn
        self.bfs = bfs
        self.opt2 = opt2


# ============================================================================
# GUI APPLICATION - ENHANCED WITH PROFESSIONAL STYLING & TABS
# ============================================================================

class DeliveryRouteOptimizerGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Delivery Route Optimizer - Professional Edition with 2-Opt")
        self.root.geometry("1400x850")
        self.root.configure(bg=COLOR_BG)

        # Configure style
        self.setup_styles()

        self.locations = {}
        self.location_source = {}
        self.graph = None

        self.current_tour = None
        self.current_comparison = None

        self.use_google = tk.BooleanVar(value=False)
        self.algorithm_var = tk.StringVar(value="nn")

        self.setup_ui()

    # --------------------------------------------------------
    def setup_styles(self):
        """Configure professional styling for the GUI"""
        style = ttk.Style()
        style.theme_use("clam")

        # Configure colors
        style.configure("TFrame", background=COLOR_BG)
        style.configure("TLabelFrame", background=COLOR_BG, foreground=COLOR_TEXT)
        style.configure("TLabel", background=COLOR_BG, foreground=COLOR_TEXT)
        style.configure("TButton", font=("Segoe UI", 9))
        style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"), background=COLOR_BG, foreground=COLOR_PRIMARY)
        style.configure("Subtitle.TLabel", font=("Segoe UI", 10, "bold"), background=COLOR_BG, foreground=COLOR_TEXT)
        style.configure("TCheckbutton", background=COLOR_BG, foreground=COLOR_TEXT)
        style.configure("TRadiobutton", background=COLOR_BG, foreground=COLOR_TEXT)
        style.configure("TNotebook", background=COLOR_BG)
        style.configure("TNotebook.Tab", background=COLOR_BG, foreground=COLOR_TEXT)

    # --------------------------------------------------------
    def setup_ui(self):
        """Setup the main UI layout"""
        container = ttk.Frame(self.root, padding=0)
        container.pack(fill="both", expand=True)

        # Header
        self.setup_header(container)

        # Main content: Notebook with tabs
        content = ttk.Frame(container)
        content.pack(fill="both", expand=True, padx=0, pady=0)
        content.columnconfigure(0, weight=1)
        content.rowconfigure(0, weight=1)

        # Create notebook
        self.notebook = ttk.Notebook(content)
        self.notebook.pack(fill="both", expand=True, padx=6, pady=6)

        # Tab 1: Main controls
        tab1 = ttk.Frame(self.notebook)
        self.notebook.add(tab1, text="📍 Controls & Log")
        self.setup_controls_tab(tab1)

        # Tab 2: Complexity analysis
        tab2 = ttk.Frame(self.notebook)
        self.notebook.add(tab2, text="📈 Complexity Analysis")
        self.setup_complexity_tab(tab2)

    # --------------------------------------------------------
    def setup_header(self, parent):
        """Setup professional header"""
        header = ttk.Frame(parent)
        header.pack(fill="x", padx=0, pady=0)

        header_bg = tk.Frame(header, bg=COLOR_PRIMARY, height=60)
        header_bg.pack(fill="x")
        header_bg.pack_propagate(False)

        title_label = tk.Label(
            header_bg,
            text="🚚 Delivery Route Optimizer - Professional Edition with 2-Opt",
            font=("Segoe UI", 16, "bold"),
            bg=COLOR_PRIMARY,
            fg="white"
        )
        title_label.pack(side="left", padx=20, pady=12)

        subtitle = tk.Label(
            header_bg,
            text="Compare Nearest Neighbour vs Best First Search vs 2-Opt Algorithms",
            font=("Segoe UI", 9),
            bg=COLOR_PRIMARY,
            fg="white"
        )
        subtitle.pack(side="left", padx=20, pady=0)

    # --------------------------------------------------------
    def setup_controls_tab(self, parent):
        """Setup controls and log in main tab"""
        parent.columnconfigure(0, weight=1)
        parent.columnconfigure(1, weight=1)
        parent.rowconfigure(0, weight=1)

        self.setup_left_panel(parent)
        self.setup_right_panel(parent)

    # --------------------------------------------------------
    def setup_left_panel(self, parent):
        """Setup left control panel"""
        left = ttk.LabelFrame(parent, text="📍 Location Management", padding=12)
        left.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        left.columnconfigure(0, weight=1)
        left.rowconfigure(4, weight=1)

        # Address input
        f = ttk.LabelFrame(left, text="Add Location", padding=8)
        f.grid(row=0, column=0, sticky="ew", pady=5)
        f.columnconfigure(1, weight=1)

        ttk.Label(f, text="Address/Postcode:").grid(row=0, column=0, sticky="w")
        self.addr_entry = ttk.Entry(f, width=25)
        self.addr_entry.grid(row=0, column=1, sticky="ew")
        self.addr_entry.bind("<Return>", lambda e: self.add_location())

        ttk.Label(f, text="Name (optional):").grid(row=1, column=0, sticky="w")
        self.addr_name = ttk.Entry(f, width=25)
        self.addr_name.grid(row=1, column=1, sticky="ew")

        ttk.Button(f, text="➕ Add Location", command=self.add_location).grid(row=2, column=0, columnspan=2, pady=6, sticky="ew")

        # Landmarks quick add
        ff = ttk.LabelFrame(left, text="London Landmarks", padding=8)
        ff.grid(row=1, column=0, sticky="ew", pady=5)
        ff.columnconfigure(0, weight=1)

        self.landmark_var = tk.StringVar()
        lm = ttk.Combobox(ff, textvariable=self.landmark_var, state="readonly", width=22)
        lm["values"] = sorted(LONDON_LOCATIONS.keys())
        lm.grid(row=0, column=0, sticky="ew")

        ttk.Button(ff, text="⭐ Add Landmark", command=self.add_landmark).grid(row=1, column=0, sticky="ew", pady=4)

        # Algorithm selection
        f2 = ttk.LabelFrame(left, text="Algorithm Selection", padding=8)
        f2.grid(row=2, column=0, sticky="ew", pady=5)

        ttk.Radiobutton(f2, text="Nearest Neighbour (O(n²))", value="nn", variable=self.algorithm_var).pack(anchor="w", pady=2)
        ttk.Radiobutton(f2, text="Best First Search (O(n² log n))", value="bfs", variable=self.algorithm_var).pack(anchor="w", pady=2)
        ttk.Radiobutton(f2, text="2-Opt Local Search (O(n²-n³))", value="2opt", variable=self.algorithm_var).pack(anchor="w", pady=2)

        ttk.Checkbutton(f2, text="Use Google Driving Distances", variable=self.use_google).pack(anchor="w", pady=4)

        # List of locations
        f3 = ttk.LabelFrame(left, text="Current Locations", padding=8)
        f3.grid(row=4, column=0, sticky="nsew", pady=5)
        f3.columnconfigure(0, weight=1)
        f3.rowconfigure(0, weight=1)

        scrollbar = ttk.Scrollbar(f3)
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.loc_list = tk.Listbox(f3, yscrollcommand=scrollbar.set, height=8, font=("Segoe UI", 9))
        self.loc_list.grid(row=0, column=0, sticky="nsew")
        scrollbar.config(command=self.loc_list.yview)

        # Buttons for list
        bframe = ttk.Frame(f3)
        bframe.grid(row=1, column=0, columnspan=2, sticky="ew", pady=4)
        bframe.columnconfigure(0, weight=1)
        bframe.columnconfigure(1, weight=1)

        ttk.Button(bframe, text="🗑️ Remove", command=self.remove_location).grid(row=0, column=0, sticky="ew", padx=(0, 2))
        ttk.Button(bframe, text="🔄 Clear All", command=self.clear_locations).grid(row=0, column=1, sticky="ew", padx=(2, 0))

        # Solve + Compare buttons
        ttk.Button(left, text="🗺️ Solve & Show Map", command=self.solve).grid(row=5, column=0, sticky="ew", pady=6)
        ttk.Button(left, text="⚖️ Compare All (NN vs BFS vs 2-Opt)", command=self.compare).grid(row=6, column=0, sticky="ew", pady=3)
        ttk.Button(left, text="📊 Load Example", command=self.load_example).grid(row=7, column=0, sticky="ew", pady=3)

    # --------------------------------------------------------
    def setup_right_panel(self, parent):
        """Setup right panel with log"""
        right = ttk.LabelFrame(parent, text="📋 Execution Log", padding=12)
        right.grid(row=0, column=1, sticky="nsew", padx=6, pady=6)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)

        self.log_t = scrolledtext.ScrolledText(right, font=("Courier", 9), height=30)
        self.log_t.grid(row=0, column=0, sticky="nsew")

        # Configure text tags for styling
        self.log_t.tag_configure("header", foreground=COLOR_PRIMARY, font=("Courier", 9, "bold"))
        self.log_t.tag_configure("success", foreground=COLOR_SUCCESS, font=("Courier", 9, "bold"))
        self.log_t.tag_configure("warning", foreground=COLOR_WARNING, font=("Courier", 9, "bold"))
        self.log_t.tag_configure("info", foreground=COLOR_TEXT, font=("Courier", 9))

        ttk.Button(right, text="💾 Export Results", command=self.export_results).grid(row=1, column=0, sticky="e", pady=6)

    # --------------------------------------------------------
    def setup_complexity_tab(self, parent):
        """Setup complexity analysis tab"""
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=0)
        parent.rowconfigure(1, weight=1)

        # Explanations
        explanation_frame = ttk.LabelFrame(parent, text="📚 What Do These Complexities Mean?", padding=12)
        explanation_frame.grid(row=0, column=0, sticky="ew", padx=12, pady=12)
        explanation_frame.columnconfigure(0, weight=1)

        explanation_text = """
🔵 NEAREST NEIGHBOUR (O(n²) Time, O(n) Space):
   • Time Complexity: For each of n nodes, we check all remaining nodes → n × n = O(n²) operations
   • Space Complexity: We store visited nodes and the path → O(n) memory
   • How it works: Always picks the closest unvisited node. Fast but not always optimal.

🔴 BEST FIRST SEARCH (O(n² log n) Time, O(n) Space):
   • Time Complexity: Similar to NN, but uses a priority queue (heap) → n × n × log n operations
   • Space Complexity: Stores visited nodes and priority queue → O(n) memory
   • How it works: Uses a priority queue to explore nodes in best-first order. More sophisticated.

🟠 2-OPT LOCAL SEARCH (O(n²) to O(n³) Time, O(n) Space):
   • Time Complexity: O(n²) per iteration, multiple iterations → typically O(n²) to O(n³) total
   • Space Complexity: Stores path and temporary variables → O(n) memory
   • How it works: Starts with NN solution, iteratively improves by swapping edge pairs. Often finds better solutions!

📊 COMPARISON:
   • With n=4 nodes: NN does 16 ops, BFS does ~32 ops, 2-Opt does ~16-64 ops (depending on iterations)
   • With n=10 nodes: NN does 100 ops, BFS does ~332 ops, 2-Opt does ~100-1000 ops
   • 2-Opt usually finds the best route but takes more time than NN
        """

        exp_label = ttk.Label(explanation_frame, text=explanation_text, justify="left", font=("Courier", 9))
        exp_label.pack(fill="both", expand=False)

        # Chart frame
        chart_frame = ttk.LabelFrame(parent, text="📈 Time Complexity Visualization", padding=12)
        chart_frame.grid(row=1, column=0, sticky="nsew", padx=12, pady=12)
        chart_frame.columnconfigure(0, weight=1)
        chart_frame.rowconfigure(0, weight=1)

        self.chart_frame = ttk.Frame(chart_frame)
        self.chart_frame.grid(row=0, column=0, sticky="nsew")
        self.chart_frame.columnconfigure(0, weight=1)
        self.chart_frame.rowconfigure(0, weight=1)

        # Initial empty chart
        self.create_complexity_chart()

    # --------------------------------------------------------
    def create_complexity_chart(self):
        """Create time complexity visualization"""
        # Clear previous chart
        for widget in self.chart_frame.winfo_children():
            widget.destroy()

        if len(self.locations) < 2:
            # Show placeholder
            label = ttk.Label(self.chart_frame, text="Add locations to see complexity analysis")
            label.pack(pady=100)
            return

        n = len(self.locations)

        # Create figure
        fig = Figure(figsize=(10, 5), dpi=100, facecolor=COLOR_BG)
        ax = fig.add_subplot(111)

        # Data for all three algorithms
        algorithms = ["Nearest Neighbour\nO(n²)", "Best First Search\nO(n² log n)", "2-Opt Local Search\nO(n²-n³)"]
        time_complexities = [
            n**2,
            n**2 * math.log2(n) if n > 1 else 1,
            n**2 * 2  # Typical case: 2 iterations
        ]
        colors = [COLOR_PRIMARY, COLOR_SECONDARY, COLOR_TERTIARY]

        # Create bar chart
        bars = ax.bar(algorithms, time_complexities, color=colors, alpha=0.8, edgecolor=COLOR_TEXT, linewidth=2, width=0.6)

        # Add value labels on bars
        for bar, val in zip(bars, time_complexities):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{val:.0f}\noperations',
                   ha='center', va='bottom', fontweight='bold', fontsize=10)

        ax.set_ylabel('Number of Operations', fontsize=12, fontweight='bold')
        ax.set_title(f'Time Complexity Comparison (n={n} nodes)', fontsize=14, fontweight='bold', pad=20)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_facecolor(COLOR_BG)
        ax.set_ylim(0, max(time_complexities) * 1.15)

        fig.tight_layout()

        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # --------------------------------------------------------
    def log(self, msg, tag="info"):
        """Log message with optional styling"""
        self.log_t.insert("end", msg + "\n", tag)
        self.log_t.see("end")

    # ============================================================================
    # LOCATION MANAGEMENT
    # ============================================================================

    def add_location(self):
        """Add a new location"""
        addr = self.addr_entry.get().strip()
        name = self.addr_name.get().strip()

        if not addr:
            messagebox.showwarning("Error", "Enter an address.")
            return

        if not name:
            name = addr[:30]

        if name in self.locations:
            messagebox.showwarning("Duplicate", f"'{name}' already exists.")
            return

        self.log(f"🔍 Looking up '{addr}' ...", "info")
        r = GeocodingService.lookup_address(addr)

        if not r:
            messagebox.showerror("Not Found", f"Could not locate '{addr}'.")
            self.log("❌ FAILED\n", "warning")
            return

        lat, lon, formatted, source = r

        self.locations[name] = (lat, lon)
        self.location_source[name] = source
        self.loc_list.insert("end", f"{name} [{source}]")

        self.addr_entry.delete(0, "end")
        self.addr_name.delete(0, "end")

        self.log(f"✅ Added {name} ({lat:.6f}, {lon:.6f})", "success")
        self.create_complexity_chart()

    def add_landmark(self):
        """Add a London landmark"""
        lm = self.landmark_var.get()
        if lm == "":
            messagebox.showwarning("Select", "Choose a landmark.")
            return

        if lm in self.locations:
            messagebox.showwarning("Duplicate", f"{lm} already added.")
            return

        self.locations[lm] = LONDON_LOCATIONS[lm]
        self.location_source[lm] = "Landmark"
        self.loc_list.insert("end", f"{lm} [Landmark]")

        self.log(f"⭐ Added landmark: {lm}", "success")
        self.create_complexity_chart()

    def remove_location(self):
        """Remove selected location"""
        sel = self.loc_list.curselection()
        if not sel:
            return
        idx = sel[0]
        text = self.loc_list.get(idx)
        name = text.split("[")[0].strip()

        del self.locations[name]
        del self.location_source[name]
        self.loc_list.delete(idx)
        self.create_complexity_chart()

    def clear_locations(self):
        """Clear all locations"""
        self.locations.clear()
        self.location_source.clear()
        self.loc_list.delete(0, "end")
        self.create_complexity_chart()

    def load_example(self):
        """Load example London landmarks"""
        self.clear_locations()

        for k in list(LONDON_LOCATIONS.keys())[:6]:
            self.locations[k] = LONDON_LOCATIONS[k]
            self.location_source[k] = "Landmark"
            self.loc_list.insert("end", f"{k} [Landmark]")

        self.log("📚 Loaded Example (6 central London landmarks).", "success")
        self.create_complexity_chart()

    # ============================================================================
    # SOLVING & COMPARISON
    # ============================================================================

    def build_graph(self):
        """Build graph from locations"""
        g = Graph()
        for name, coords in self.locations.items():
            g.add_vertex(name, coords)
        g.build_from_coordinates(use_google=self.use_google.get())
        return g

    # --------------------------------------------------------
    def solve(self):
        """Solve using selected algorithm"""
        if len(self.locations) < 3:
            messagebox.showwarning("Too few", "Add at least 3 locations.")
            return

        start = next(iter(self.locations.keys()))
        algo = self.algorithm_var.get()

        self.graph = self.build_graph()

        if algo == "nn":
            solver = NearestNeighbourSolver(self.graph, start)
            self.log("🔄 Solving with Nearest Neighbour (O(n²))...", "header")
        elif algo == "bfs":
            solver = BestFirstSearchSolver(self.graph, start)
            self.log("🔄 Solving with Best First Search (O(n² log n))...", "header")
        else:  # 2opt
            solver = TwoOptSolver(self.graph, start)
            self.log("🔄 Solving with 2-Opt Local Search (O(n²-n³))...", "header")

        tour = solver.solve()
        self.current_tour = tour
        self.current_comparison = None

        self.log_results(tour)

        # Run map generation in background thread
        def open_map():
            html = OpenStreetMapGenerator.generate_map_html(
                self.locations,
                nn=tour if algo == "nn" else None,
                bfs=tour if algo == "bfs" else None,
                opt2=tour if algo == "2opt" else None,
                comparison=False
            )
            OpenStreetMapGenerator.open_map_in_browser(html)

        thread = threading.Thread(target=open_map, daemon=True)
        thread.start()

        self.log("🌐 Opening animated map in browser...\n", "success")

    # --------------------------------------------------------
    def compare(self):
        """Compare all three algorithms"""
        if len(self.locations) < 3:
            messagebox.showwarning("Too few", "Add at least 3 locations.")
            return

        start = next(iter(self.locations.keys()))

        self.graph = self.build_graph()

        self.log("⚖️ COMPARING ALL ALGORITHMS", "header")
        self.log("=" * 60, "header")

        nn_solver = NearestNeighbourSolver(self.graph, start)
        bfs_solver = BestFirstSearchSolver(self.graph, start)
        opt2_solver = TwoOptSolver(self.graph, start)

        self.log("🔄 Running Nearest Neighbour (O(n²))...", "info")
        nn_tour = nn_solver.solve()

        self.log("🔄 Running Best First Search (O(n² log n))...", "info")
        bfs_tour = bfs_solver.solve()

        self.log("🔄 Running 2-Opt Local Search (O(n²-n³))...", "info")
        opt2_tour = opt2_solver.solve()

        self.current_comparison = ComparisonResult(nn_tour, bfs_tour, opt2_tour)
        self.current_tour = None

        # log all three
        self.log("\n📊 NEAREST NEIGHBOUR RESULTS", "header")
        self.log_results(nn_tour)

        self.log("📊 BEST FIRST SEARCH RESULTS", "header")
        self.log_results(bfs_tour)

        self.log("📊 2-OPT LOCAL SEARCH RESULTS", "header")
        self.log_results(opt2_tour)

        # Comparison analysis
        self.log("=" * 60, "header")
        self.log("📈 ALGORITHM COMPARISON", "header")
        self.log("=" * 60, "header")

        distances = [nn_tour.total_distance, bfs_tour.total_distance, opt2_tour.total_distance]
        min_dist = min(distances)
        best_algo = ["Nearest Neighbour", "Best First Search", "2-Opt"][distances.index(min_dist)]

        self.log(f"Best Route: {best_algo} ({min_dist:.2f} km)", "success")
        self.log(f"NN vs BFS Difference: {abs(nn_tour.total_distance - bfs_tour.total_distance):.2f} km", "info")
        self.log(f"NN vs 2-Opt Difference: {abs(nn_tour.total_distance - opt2_tour.total_distance):.2f} km", "info")
        self.log(f"BFS vs 2-Opt Difference: {abs(bfs_tour.total_distance - opt2_tour.total_distance):.2f} km", "info")
        self.log("=" * 60 + "\n", "header")

        # Run map generation in background thread
        def open_map():
            html = OpenStreetMapGenerator.generate_map_html(
                self.locations,
                nn=nn_tour,
                bfs=bfs_tour,
                opt2=opt2_tour,
                comparison=True
            )
            OpenStreetMapGenerator.open_map_in_browser(html)

        thread = threading.Thread(target=open_map, daemon=True)
        thread.start()

        self.log("🌐 Opening three-way comparison maps in browser...\n", "success")

    # --------------------------------------------------------
    def log_results(self, tour: Tour):
        """Log detailed tour results"""
        self.log(f"Algorithm:        {tour.algorithm_used}", "info")
        self.log(f"Distance:         {tour.total_distance:.2f} km", "info")
        self.log(f"Execution Time:   {tour.execution_time:.6f} s", "info")
        self.log(f"Time Complexity:  {tour.time_complexity}", "success")
        self.log(f"Space Complexity: {tour.space_complexity}", "success")
        self.log("Route:", "info")
        for i, v in enumerate(tour.vertices_sequence):
            if i < len(tour.vertices_sequence)-1:
                self.log(f"  {i+1}. {v}", "info")
            else:
                self.log("   ↳ return to start", "info")
                self.log(f"  {i+1}. {v}", "info")

    # ============================================================================
    # EXPORT RESULTS
    # ============================================================================

    def export_results(self):
        """Export results to JSON"""
        if not self.current_tour and not self.current_comparison:
            messagebox.showwarning("Nothing", "Solve or Compare first.")
            return

        fn = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json"), ("All", "*.*")]
        )
        if not fn:
            return

        try:
            if self.current_tour:
                data = {
                    "algorithm": self.current_tour.algorithm_used,
                    "distance_km": self.current_tour.total_distance,
                    "execution_time": self.current_tour.execution_time,
                    "route": self.current_tour.vertices_sequence,
                    "complexity": {
                        "time": self.current_tour.time_complexity,
                        "space": self.current_tour.space_complexity
                    },
                    "locations": {
                        name: {
                            "lat": c[0], "lon": c[1],
                            "source": self.location_source.get(name, "?")
                        }
                        for name, c in self.locations.items()
                    }
                }

            else:  # comparison
                data = {
                    "comparison": {
                        "Nearest Neighbour": {
                            "distance": self.current_comparison.nn.total_distance,
                            "execution_time": self.current_comparison.nn.execution_time,
                            "time_complexity": self.current_comparison.nn.time_complexity,
                            "space_complexity": self.current_comparison.nn.space_complexity,
                            "route": self.current_comparison.nn.vertices_sequence
                        },
                        "Best First Search": {
                            "distance": self.current_comparison.bfs.total_distance,
                            "execution_time": self.current_comparison.bfs.execution_time,
                            "time_complexity": self.current_comparison.bfs.time_complexity,
                            "space_complexity": self.current_comparison.bfs.space_complexity,
                            "route": self.current_comparison.bfs.vertices_sequence
                        },
                        "2-Opt Local Search": {
                            "distance": self.current_comparison.opt2.total_distance,
                            "execution_time": self.current_comparison.opt2.execution_time,
                            "time_complexity": self.current_comparison.opt2.time_complexity,
                            "space_complexity": self.current_comparison.opt2.space_complexity,
                            "route": self.current_comparison.opt2.vertices_sequence
                        }
                    },
                    "locations": {
                        name: {
                            "lat": c[0], "lon": c[1],
                            "source": self.location_source.get(name, "?")
                        }
                        for name, c in self.locations.items()
                    }
                }

            with open(fn, "w") as f:
                json.dump(data, f, indent=2)

            messagebox.showinfo("Saved", f"Exported to {fn}")
            self.log(f"💾 Results exported to {fn}", "success")

        except Exception as e:
            messagebox.showerror("Error", str(e))


# ============================================================================
# OPENSTREETMAP HTML GENERATOR - THREE-WAY COMPARISON
# ============================================================================

class OpenStreetMapGenerator:

    @staticmethod
    def _build_segment_js(locations, route):
        """Build JS label list for each segment."""
        segs = []
        for i in range(len(route)-1):
            a = route[i]
            b = route[i+1]
            latA, lonA = locations[a]
            latB, lonB = locations[b]

            dist = DistanceService.haversine_distance((latA, lonA), (latB, lonB))
            segs.append(
                f"{{ 'a':[{latA},{lonA}], 'b':[{latB},{lonB}], 'label':'{dist:.2f} km' }}"
            )
        return "[" + ",".join(segs) + "]"

    # ----------------------------------------------------------------------
    @staticmethod
    def generate_map_html(locations: dict, nn: Tour, bfs: Tour, opt2: Tour, comparison: bool):

        # Center map
        lats = [c[0] for c in locations.values()]
        lons = [c[1] for c in locations.values()]
        center_lat = sum(lats)/len(lats)
        center_lon = sum(lons)/len(lons)

        # Helper: convert route -> JS coords array
        def coords_js(route):
            return "[" + ",".join(f"[{locations[n][0]},{locations[n][1]}]" for n in route) + "]"

        nn_coords = coords_js(nn.vertices_sequence) if nn else "null"
        bfs_coords = coords_js(bfs.vertices_sequence) if bfs else "null"
        opt2_coords = coords_js(opt2.vertices_sequence) if opt2 else "null"

        nn_segs = OpenStreetMapGenerator._build_segment_js(locations, nn.vertices_sequence) if nn else "[]"
        bfs_segs = OpenStreetMapGenerator._build_segment_js(locations, bfs.vertices_sequence) if bfs else "[]"
        opt2_segs = OpenStreetMapGenerator._build_segment_js(locations, opt2.vertices_sequence) if opt2 else "[]"

        # Locations JSON for comparison
        locations_json = json.dumps({name: list(coord) for name, coord in locations.items()})

        # ------------------------------------------------------------------
        # Animation JS with moving vehicle marker
        # ------------------------------------------------------------------
        anim_js = ""
        if not comparison:
            anim_js = """
            let movingMarker = null;
            let animationSpeed = 300;

            function animateRoute(coords, routeName){
                if(!coords || coords.length < 2) return;

                let line = L.polyline([], { color:'#2E86AB', weight:5, opacity:0.8 }).addTo(map);
                let i = 0;

                function step(){
                    if(i >= coords.length) return;

                    line.addLatLng(coords[i]);

                    if(!movingMarker){
                        movingMarker = L.marker(coords[i], {
                            icon: L.divIcon({
                                className: 'vehicle-marker',
                                html: '<div style="font-size:24px;">🚚</div>',
                                iconSize: [30, 30],
                                iconAnchor: [15, 15]
                            })
                        }).addTo(map);
                    } else {
                        movingMarker.setLatLng(coords[i]);
                    }

                    i++;
                    if(i < coords.length){
                        setTimeout(step, animationSpeed);
                    } else {
                        if(movingMarker) {
                            movingMarker.setIcon(L.divIcon({
                                className: 'vehicle-marker',
                                html: '<div style="font-size:24px;">✅</div>',
                                iconSize: [30, 30],
                                iconAnchor: [15, 15]
                            }));
                        }
                    }
                }
                step();
            }
            """

        # ------------------------------------------------------------------
        # Comparison JavaScript - Three-way maps
        # ------------------------------------------------------------------
        compare_js = ""
        if comparison:
            compare_js = f"""
            let mapNN = null;
            let mapBFS = null;
            let mapOpt2 = null;
            let animationSpeed = 200;

            function initComparison(){{
                // Initialize NN map
                mapNN = L.map('map-nn').setView([{center_lat},{center_lon}], 13);
                L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                    maxZoom: 19,
                    attribution: "© OpenStreetMap"
                }}).addTo(mapNN);

                // Initialize BFS map
                mapBFS = L.map('map-bfs').setView([{center_lat},{center_lon}], 13);
                L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                    maxZoom: 19,
                    attribution: "© OpenStreetMap"
                }}).addTo(mapBFS);

                // Initialize 2-Opt map
                mapOpt2 = L.map('map-2opt').setView([{center_lat},{center_lon}], 13);
                L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                    maxZoom: 19,
                    attribution: "© OpenStreetMap"
                }}).addTo(mapOpt2);

                // Add markers to all maps
                let locations = {locations_json};
                for(let name in locations){{
                    let coord = locations[name];
                    L.marker(coord).addTo(mapNN).bindPopup(name);
                    L.marker(coord).addTo(mapBFS).bindPopup(name);
                    L.marker(coord).addTo(mapOpt2).bindPopup(name);
                }}

                // Animate all routes
                setTimeout(()=>animateComparison(), 500);
            }}

            function animateComparison(){{
                let nnCoords = {nn_coords};
                let bfsCoords = {bfs_coords};
                let opt2Coords = {opt2_coords};
                let nnSegs = {nn_segs};
                let bfsSegs = {bfs_segs};
                let opt2Segs = {opt2_segs};

                // Animate NN
                animateRouteOnMap(mapNN, nnCoords, nnSegs);
                
                // Animate BFS
                animateRouteOnMap(mapBFS, bfsCoords, bfsSegs);

                // Animate 2-Opt
                animateRouteOnMap(mapOpt2, opt2Coords, opt2Segs);
            }}

            function animateRouteOnMap(map, coords, segs){{
                if(!coords || coords.length < 2) return;

                let line = L.polyline([], {{ color:'#2E86AB', weight:5, opacity:0.8 }}).addTo(map);
                let i = 0;
                let marker = null;

                function step(){{
                    if(i >= coords.length) return;

                    line.addLatLng(coords[i]);

                    if(!marker){{
                        marker = L.marker(coords[i], {{
                            icon: L.divIcon({{
                                className: 'vehicle-marker',
                                html: '<div style="font-size:24px;">🚚</div>',
                                iconSize: [30, 30],
                                iconAnchor: [15, 15]
                            }})
                        }}).addTo(map);
                    }} else {{
                        marker.setLatLng(coords[i]);
                    }}

                    i++;
                    if(i < coords.length){{
                        setTimeout(step, animationSpeed);
                    }} else {{
                        if(marker){{
                            marker.setIcon(L.divIcon({{
                                className: 'vehicle-marker',
                                html: '<div style="font-size:24px;">✅</div>',
                                iconSize: [30, 30],
                                iconAnchor: [15, 15]
                            }}));
                        }}
                    }}
                }}
                step();

                // Add distance labels
                let labelGroup = L.layerGroup().addTo(map);
                for(let s of segs){{
                    let mid = [(s.a[0] + s.b[0]) / 2, (s.a[1] + s.b[1]) / 2];
                    L.marker(mid, {{
                        icon: L.divIcon({{
                            className:'dist-label',
                            html:'<div class="dist-box">'+s.label+'</div>'
                        }})
                    }}).addTo(labelGroup);
                }}
            }}

            window.addEventListener('load', initComparison);
            """

        # ------------------------------------------------------------------
        # Info Panel HTML
        # ------------------------------------------------------------------
        if not comparison:
            t = nn if nn else (bfs if bfs else opt2)
            info_html = f"""
                <div style="font-family: 'Segoe UI', Arial; color: #2C3E50;">
                    <h3 style="margin: 0 0 10px 0; color: #2E86AB;">Algorithm Results</h3>
                    <p style="margin: 5px 0;"><b>Algorithm:</b> {t.algorithm_used}</p>
                    <p style="margin: 5px 0;"><b>Distance:</b> {t.total_distance:.2f} km</p>
                    <p style="margin: 5px 0;"><b>Execution Time:</b> {t.execution_time:.4f} s</p>
                    <p style="margin: 5px 0;"><b>Time Complexity:</b> <span style="color: #06A77D; font-weight: bold;">{t.time_complexity}</span></p>
                    <p style="margin: 5px 0;"><b>Space Complexity:</b> <span style="color: #06A77D; font-weight: bold;">{t.space_complexity}</span></p>
                    <p style="margin: 10px 0 0 0; font-size: 12px; color: #666;"><i>🚚 Vehicle animates along the route</i></p>
                </div>
            """
        else:
            info_html = f"""
                <div style="font-family: 'Segoe UI', Arial; color: #2C3E50; font-size: 11px;">
                    <h3 style="margin: 0 0 8px 0; color: #2E86AB; font-size: 13px;">Three-Way Comparison</h3>
                    <div style="background: #F5F7FA; padding: 8px; border-radius: 4px; margin-bottom: 8px;">
                        <p style="margin: 3px 0;"><b>🔵 Nearest Neighbour</b></p>
                        <p style="margin: 1px 0; font-size: 10px;">Distance: {nn.total_distance:.2f} km</p>
                        <p style="margin: 1px 0; font-size: 10px;">Time: {nn.execution_time:.4f} s</p>
                        <p style="margin: 1px 0; font-size: 10px;">Complexity: <span style="color: #2E86AB; font-weight: bold;">{nn.time_complexity}</span></p>
                    </div>
                    <div style="background: #FFF5F0; padding: 8px; border-radius: 4px; margin-bottom: 8px;">
                        <p style="margin: 3px 0;"><b>🔴 Best First Search</b></p>
                        <p style="margin: 1px 0; font-size: 10px;">Distance: {bfs.total_distance:.2f} km</p>
                        <p style="margin: 1px 0; font-size: 10px;">Time: {bfs.execution_time:.4f} s</p>
                        <p style="margin: 1px 0; font-size: 10px;">Complexity: <span style="color: #A23B72; font-weight: bold;">{bfs.time_complexity}</span></p>
                    </div>
                    <div style="background: #FFF9F0; padding: 8px; border-radius: 4px;">
                        <p style="margin: 3px 0;"><b>🟠 2-Opt Local Search</b></p>
                        <p style="margin: 1px 0; font-size: 10px;">Distance: {opt2.total_distance:.2f} km</p>
                        <p style="margin: 1px 0; font-size: 10px;">Time: {opt2.execution_time:.4f} s</p>
                        <p style="margin: 1px 0; font-size: 10px;">Complexity: <span style="color: #F18F01; font-weight: bold;">{opt2.time_complexity}</span></p>
                    </div>
                    <p style="margin: 8px 0 0 0; font-size: 10px; color: #666;"><i>All routes animate with vehicle markers</i></p>
                </div>
            """

        # ------------------------------------------------------------------
        # Markers for all locations
        # ------------------------------------------------------------------
        markers_js = ""
        if not comparison:
            for name, (lat, lon) in locations.items():
                markers_js += f"L.marker([{lat},{lon}]).addTo(map).bindPopup('{name}');\n"

        # ------------------------------------------------------------------
        # Final HTML - Single or Three-way
        # ------------------------------------------------------------------
        if not comparison:
            html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Route Visualization</title>

<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

<style>
body {{ margin:0; padding:0; font-family: 'Segoe UI', Arial; }}
#map {{ height:100vh; width:100%; }}

.info-panel {{
    position:absolute;
    top:10px;
    left:10px;
    background:white;
    padding:15px;
    border-radius:8px;
    box-shadow:0 4px 12px rgba(0,0,0,0.15);
    max-width:320px;
    z-index:1000;
    border-left: 4px solid #2E86AB;
}}

.dist-box {{
    background:white;
    border:1px solid #2E86AB;
    padding:4px 8px;
    border-radius:4px;
    font-size:11px;
    font-weight: bold;
    color: #2E86AB;
}}

.vehicle-marker {{
    filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2));
}}
</style>

</head>
<body>

<div id="map"></div>

<div class="info-panel">
{info_html}
</div>

<script>
var map = L.map('map').setView([{center_lat},{center_lon}], 13);

L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
    maxZoom: 19,
    attribution: "© OpenStreetMap"
}}).addTo(map);

{markers_js}

{anim_js}

// Auto-animate single-mode
{"setTimeout(()=>animateRoute(" + nn_coords + ", 'Nearest Neighbour'), 600);" if nn and not comparison else ""}
{"setTimeout(()=>animateRoute(" + bfs_coords + ", 'Best First Search'), 600);" if bfs and not comparison else ""}
{"setTimeout(()=>animateRoute(" + opt2_coords + ", '2-Opt Local Search'), 600);" if opt2 and not comparison else ""}

</script>

</body>
</html>
"""
        else:
            # Three-way comparison
            html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Three-Way Algorithm Comparison</title>

<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: 'Segoe UI', Arial; background: #F5F7FA; }}

.container {{
    display: flex;
    height: 100vh;
    gap: 2px;
}}

.map-section {{
    flex: 1;
    position: relative;
    background: white;
}}

.map-section h2 {{
    position: absolute;
    top: 10px;
    left: 10px;
    background: white;
    padding: 10px 15px;
    border-radius: 6px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    z-index: 999;
    font-size: 15px;
    color: #2C3E50;
    margin: 0;
}}

.map-section:nth-child(1) h2 {{
    color: #2E86AB;
    border-left: 4px solid #2E86AB;
}}

.map-section:nth-child(2) h2 {{
    color: #A23B72;
    border-left: 4px solid #A23B72;
}}

.map-section:nth-child(3) h2 {{
    color: #F18F01;
    border-left: 4px solid #F18F01;
}}

#map-nn, #map-bfs, #map-2opt {{
    width: 100%;
    height: 100%;
}}

.info-panel {{
    position:absolute;
    bottom:10px;
    left:10px;
    background:white;
    padding:10px;
    border-radius:6px;
    box-shadow:0 2px 8px rgba(0,0,0,0.1);
    max-width:260px;
    z-index:1000;
    font-size: 11px;
}}

.dist-box {{
    background:white;
    border:1px solid #2E86AB;
    padding:3px 6px;
    border-radius:3px;
    font-size:10px;
    font-weight: bold;
    color: #2E86AB;
}}

.vehicle-marker {{
    filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2));
}}
</style>

</head>
<body>

<div class="container">
    <div class="map-section">
        <h2>🔵 Nearest Neighbour (O(n²))</h2>
        <div id="map-nn"></div>
    </div>
    <div class="map-section">
        <h2>🔴 Best First Search (O(n² log n))</h2>
        <div id="map-bfs"></div>
    </div>
    <div class="map-section">
        <h2>🟠 2-Opt Local Search (O(n²-n³))</h2>
        <div id="map-2opt"></div>
    </div>
</div>

<script>
let locations_json = {locations_json};

{compare_js}

</script>

</body>
</html>
"""

        return html

    # ----------------------------------------------------------------------
    @staticmethod
    def open_map_in_browser(html):
        fp = tempfile.NamedTemporaryFile(delete=False, suffix=".html", mode="w", encoding="utf-8")
        fp.write(html)
        fp.close()
        webbrowser.open("file://" + fp.name)


# ============================================================================
# MAIN
# ============================================================================

def main():
    root = tk.Tk()
    app = DeliveryRouteOptimizerGUI(root)

    app.log("=" * 60, "header")
    app.log("🚚 DELIVERY ROUTE OPTIMIZER - WITH 2-OPT ALGORITHM", "header")
    app.log("=" * 60, "header")
    app.log("", "info")
    app.log("✨ Features:", "info")
    app.log("  • Nearest Neighbour Algorithm (O(n²))", "info")
    app.log("  • Best First Search Algorithm (O(n² log n))", "info")
    app.log("  • 2-Opt Local Search Algorithm (O(n²-n³))", "info")
    app.log("  • Time & Space Complexity Visualization", "info")
    app.log("  • Three-Way Algorithm Comparison", "info")
    app.log("  • Animated Vehicle Markers", "info")
    app.log("  • Distance Labels on Routes", "info")
    app.log("  • Real OpenStreetMap (No API Key Required)", "info")
    app.log("  • Professional High-Fidelity GUI", "info")
    app.log("  • Export Results to JSON", "info")
    app.log("", "info")
    app.log("=" * 60, "header")
    app.log("Ready to optimize! Add locations and compare algorithms.", "success")
    app.log("=" * 60 + "\n", "header")

    root.mainloop()


if __name__ == "__main__":
    main()
