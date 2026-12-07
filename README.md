# Python Projects

Three desktop applications built in Python by **Shabian Jashone Sasikumar**, a BSc (Hons) Computing Science student at Coventry University London. Each one has a full graphical interface and makes the algorithms behind it visible, with charts, animations and complexity analysis.

| Project | What it is | File |
|---|---|---|
| [Delivery Route Optimizer](#1-delivery-route-optimizer) | Finds the shortest round trip through several delivery stops | `Python codes/Task 1.py` |
| [CPU Scheduling System](#2-cpu-scheduling-system) | Simulates how an operating system decides which job runs next | `Python codes/Task 2.py` |
| [Divine Health System](#3-divine-health-system) | NHS-style system for booking doctor appointments | `Python codes/Task 3.py` |

---

## 1. Delivery Route Optimizer

![Route optimizer comparing three algorithms](screenshots/route-compare.webp)

A tool that works out the shortest round trip for a delivery driver with several stops to visit.

- Add stops by UK postcode (looked up free through postcodes.io) or choose from London landmarks
- Solve the route three ways, **Nearest Neighbour**, **Best-First Search** and **2-Opt local search**, then compare distance and speed
- See each route drawn on a real OpenStreetMap street map, with an animated vehicle and the distance of every leg
- A complexity tab explains each algorithm's time and space cost in plain language, with charts
- Export results to JSON

![Complexity analysis tab](screenshots/route-complexity.webp)

**Built with:** Python, Tkinter, Matplotlib, Leaflet / OpenStreetMap

---

## 2. CPU Scheduling System

![Round Robin Gantt chart](screenshots/cpu-gantt.webp)

A visual simulator showing how a computer decides which task to run next.

- Add jobs with their run times and set the Round Robin time slice
- Run **First Come First Served**, **Shortest Job First** and **Round Robin** side by side
- Watch an animated Gantt chart of which job runs when, including idle time
- Compare waiting and turnaround times on a chart
- A system benchmark tab reports CPU cores, memory and a real execution test

![Performance comparison chart](screenshots/cpu-chart.webp)

**Built with:** Python, PyQt6, Matplotlib, NumPy, psutil

---

## 3. Divine Health System

![Dashboard](screenshots/dhs-dashboard.webp)

An NHS-style appointment booking system with a dashboard for staff.

- Register patients and book appointments from a calendar with available time slots
- Match a patient's symptoms to the right kind of specialist, for example heart palpitations to cardiology
- Detect double bookings automatically, using **binary search** compared with linear search
- Use the dashboard to see totals and upcoming appointments, and search for patients
- Complexity analysis, performance graphs and a live algorithm comparison test

| Booking | Search performance |
|---|---|
| ![Booking screen](screenshots/dhs-booking.webp) | ![Performance graph](screenshots/dhs-graph.webp) |

**Built with:** Python, PyQt6, Matplotlib, object-oriented design (inheritance, mixins, encapsulation)

---

## Running the projects

You'll need Python 3.11 or later. The route optimizer also needs Tkinter, which is included with most Python installs.

```bash
pip install -r requirements.txt
python "Python codes/Task 1.py"   # Delivery Route Optimizer
python "Python codes/Task 2.py"   # CPU Scheduling System
python "Python codes/Task 3.py"   # Divine Health System
```

### Optional: Google Maps features

The route optimizer can use Google to look up addresses outside the UK and to get real driving distances. Everything else works without it. To turn it on, set your own key as an environment variable before running:

```bash
export GOOGLE_MAPS_API_KEY="your-key-here"     # macOS / Linux
setx GOOGLE_MAPS_API_KEY "your-key-here"       # Windows
```

Keys are never stored in the code.
