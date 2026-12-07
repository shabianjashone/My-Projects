#!/usr/bin/env python3
"""
DHS - Divine Health System (Premium HiFi Edition - Fully Fixed)
NHS-style healthcare appointment booking with animations and performance graphs
Features: Fixed fonts, working graphs, patient registration, modern HiFi design
Author: Shabian Jashone Sasikumar
"""

import os
import sys
import time
import random
import math
from datetime import datetime, timedelta
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
import re

import matplotlib

matplotlib.use('qtagg')  # Use Qt-agnostic backend
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQT as FigureCanvas
from matplotlib.figure import Figure

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QLineEdit, QMessageBox, QFrame, QSpinBox, QDateEdit,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget,
    QScrollArea, QGridLayout, QTimeEdit, QDialog, QProgressBar, QListWidget,
    QListWidgetItem, QDoubleSpinBox, QCheckBox, QCalendarWidget, QTextEdit,
    QGraphicsDropShadowEffect, QStackedWidget, QInputDialog
)
from PyQt6.QtGui import (QFont, QColor, QPalette, QLinearGradient, QBrush,
                         QPainter, QPen, QIcon, QPainterPath)
from PyQt6.QtCore import Qt, QTimer, QSize, QPropertyAnimation, QRect, QPoint, QEasingCurve, QDate, QTime


# ============================================================================
# APP CONFIGURATION
# ============================================================================

# ============================================================================
# BASE CLASSES & MIXINS (OOP MULTIPLE INHERITANCE)
# ============================================================================

class Identifiable:
    """Mixin for objects that have a unique ID."""

    def __init__(self, id: int):
        self._id = id

    @property
    def id(self) -> int:
        return self._id

    def __eq__(self, other):
        return isinstance(other, Identifiable) and self.id == other.id

    def __hash__(self):
        return hash(self.id)


class Contactable:
    """Mixin for objects that have contact details."""

    def __init__(self, email: str, phone: str):
        self._email = email
        self._phone = phone

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str):
        if "@" not in value:
            raise ValueError("Invalid email format")
        self._email = value

    @property
    def phone(self) -> str:
        return self._phone

    @phone.setter
    def phone(self, value: str):
        self._phone = value


class Person(Contactable, Identifiable):
    """Base class for all people in the system.
    Demonstrates Multiple Inheritance from Contactable and Identifiable.
    """

    def __init__(self, id: int, name: str, email: str, phone: str, age: int):
        # Initialize mixins explicitly to ensure proper setup
        Identifiable.__init__(self, id)
        Contactable.__init__(self, email, phone)
        self._name = name
        self._age = age

    @property
    def name(self) -> str:
        return self._name

    @property
    def age(self) -> int:
        return self._age

    def __str__(self):
        return f"{self.name} (ID: {self.id})"


class AppConfig:
    """Configuration constants for the application."""

    # API Keys & Endpoints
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

    # London Landmarks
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
    BORDER_GREY = "#D1D5DB"


# ============================================================================
# PREMIUM THEME - MODERN & HiFi
# ============================================================================

class PremiumTheme:
    """Premium modern healthcare theme with excellent contrast"""
    # Primary Colors
    NHS_BLUE = "#005EB8"
    NHS_DARK_BLUE = "#003087"
    NHS_BRIGHT_BLUE = "#0072CE"
    NHS_AQUA = "#00A9CE"
    NHS_GREEN = "#009639"
    NHS_RED = "#DA291C"
    NHS_ORANGE = "#FF6B35"
    NHS_PURPLE = "#7B2CBF"

    # Background & Text
    BG_PRIMARY = "#FAFBFC"
    BG_SECONDARY = "#FFFFFF"
    BG_TERTIARY = "#F0F4F8"
    TEXT_DARK = "#0F1419"
    TEXT_GREY = "#3D4452"
    TEXT_LIGHT = "#6B7280"
    BORDER_GREY = "#D1D5DB"

    @staticmethod
    def apply_stylesheet(app):
        """Apply premium modern theme"""
        stylesheet = f"""
            QWidget {{
                background-color: {PremiumTheme.BG_PRIMARY};
                color: {PremiumTheme.TEXT_DARK};
                font-family: 'Arial', 'Helvetica Neue', 'Arial', Arial;
                font-size: 12px;
            }}
            QMainWindow {{
                background-color: {PremiumTheme.BG_PRIMARY};
            }}
            QFrame#Card {{
                background-color: {PremiumTheme.BG_SECONDARY};
                border: 1px solid {PremiumTheme.BORDER_GREY};
                border-radius: 12px;
            }}
            QFrame#Header {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {PremiumTheme.NHS_BLUE}, stop:1 {PremiumTheme.NHS_DARK_BLUE});
                border: none;
            }}
            QFrame#Header QLabel {{
                background-color: transparent;
            }}
            QPushButton {{
                background-color: {PremiumTheme.NHS_BLUE};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: 600;
                font-size: 12px;
            }}
            QPushButton:hover {{
                background-color: {PremiumTheme.NHS_DARK_BLUE};
            }}
            QPushButton#Success {{
                background-color: {PremiumTheme.NHS_GREEN};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: bold;
            }}
            QPushButton#Success:hover {{
                background-color: #007A2E;
            }}
            QPushButton#Secondary {{
                background-color: {PremiumTheme.BG_TERTIARY};
                color: {PremiumTheme.TEXT_DARK};
                border: 1px solid {PremiumTheme.BORDER_GREY};
            }}
            QPushButton#Secondary:hover {{
                background-color: {PremiumTheme.BORDER_GREY};
            }}
            QPushButton#RunBtn {{
                background-color: {PremiumTheme.NHS_BLUE};
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: bold;
            }}
            QPushButton#RunBtn:hover {{
                background-color: {PremiumTheme.NHS_DARK_BLUE};
            }}
            QPushButton#SidebarBtn {{
                background-color: transparent;
                color: {PremiumTheme.BG_SECONDARY};
                border: none;
                text-align: left;
                padding: 12px 20px;
                border-radius: 8px;
            }}
            QPushButton#SidebarBtn:hover {{
                background-color: rgba(255, 255, 255, 0.1);
            }}
            QPushButton#SidebarBtn:checked {{
                background-color: {PremiumTheme.NHS_BLUE};
                color: white;
                font-weight: bold;
            }}
            QLineEdit, QSpinBox, QDoubleSpinBox, QDateEdit, QTimeEdit, QComboBox {{
                padding: 10px 12px;
                border: 1px solid {PremiumTheme.BORDER_GREY};
                border-radius: 8px;
                background-color: {PremiumTheme.BG_SECONDARY};
                color: {PremiumTheme.TEXT_DARK};
                font-size: 12px;
            }}
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {{
                border: 2px solid {PremiumTheme.NHS_BLUE};
                outline: none;
            }}
            QTableWidget {{
                background-color: {PremiumTheme.BG_SECONDARY};
                border: 1px solid {PremiumTheme.BORDER_GREY};
                gridline-color: {PremiumTheme.BORDER_GREY};
                color: {PremiumTheme.TEXT_DARK};
            }}
            QTableWidget::item {{
                padding: 8px;
                color: {PremiumTheme.TEXT_DARK};
            }}
            QHeaderView::section {{
                background-color: {PremiumTheme.BG_TERTIARY};
                color: {PremiumTheme.TEXT_DARK};
                padding: 10px;
                border: none;
                border-bottom: 2px solid {PremiumTheme.BORDER_GREY};
                font-weight: 700;
            }}
            QTabBar::tab {{
                background-color: {PremiumTheme.BG_TERTIARY};
                color: {PremiumTheme.TEXT_GREY};
                padding: 10px 20px;
                border: none;
                border-bottom: 3px solid transparent;
            }}
            QTabBar::tab:selected {{
                color: {PremiumTheme.NHS_BLUE};
                border-bottom: 3px solid {PremiumTheme.NHS_BLUE};
            }}
            QTabWidget::pane {{
                border: 1px solid {PremiumTheme.BORDER_GREY};
            }}
            QCalendarWidget {{
                background-color: {PremiumTheme.BG_SECONDARY};
            }}
            QCalendarWidget QAbstractItemView {{
                selection-background-color: {PremiumTheme.NHS_BLUE};
                color: {PremiumTheme.TEXT_DARK};
            }}
            QTextEdit {{
                border: 1px solid {PremiumTheme.BORDER_GREY};
                border-radius: 8px;
                background-color: {PremiumTheme.BG_SECONDARY};
                color: {PremiumTheme.TEXT_DARK};
                padding: 10px;
            }}
            QDialog {{
                background-color: {PremiumTheme.BG_PRIMARY};
            }}
        """
        app.setStyle("Fusion")
        app.setStyleSheet(stylesheet)


# ============================================================================
# DATA MODELS
# ============================================================================

class Patient(Person):
    """Patient model with OOP principles"""

    def __init__(self, id: int, name: str, email: str, phone: str, age: int, medical_history: str = ""):
        super().__init__(id, name, email, phone, age)
        self._medical_history = medical_history

    @property
    def medical_history(self) -> str:
        return self._medical_history

    @medical_history.setter
    def medical_history(self, value: str):
        self._medical_history = value


class Doctor(Person):
    """Doctor model with OOP principles"""

    def __init__(self, id: int, name: str, specialty: str, qualifications: str,
                 available_slots: List[Tuple[QTime, QTime]] = None):
        # Doctors might not have email/phone/age in this simple model, so we pass defaults
        super().__init__(id, name, "doctor@dhs.com", "N/A", 0)
        self._specialty = specialty
        self._qualifications = qualifications
        if available_slots is None:
            self._available_slots = [
                (QTime(9, 0), QTime(12, 0)),
                (QTime(14, 0), QTime(17, 0))
            ]
        else:
            self._available_slots = available_slots

    @property
    def specialty(self) -> str:
        return self._specialty

    @property
    def qualifications(self) -> str:
        return self._qualifications

    @property
    def available_slots(self) -> List[Tuple[QTime, QTime]]:
        return self._available_slots


class Appointment(Identifiable):
    """Appointment model with OOP principles"""

    def __init__(self, id: int, patient_id: int, doctor_id: int, date: QDate, start_time: QTime, end_time: QTime,
                 symptoms: str, status: str = "Scheduled", notes: str = ""):
        super().__init__(id)
        self._patient_id = patient_id
        self._doctor_id = doctor_id
        self._date = date
        self._start_time = start_time
        self._end_time = end_time
        self._symptoms = symptoms
        self._status = status
        self._notes = notes

    @property
    def patient_id(self) -> int:
        return self._patient_id

    @property
    def doctor_id(self) -> int:
        return self._doctor_id

    @property
    def date(self) -> QDate:
        return self._date

    @property
    def start_time(self) -> QTime:
        return self._start_time

    @property
    def end_time(self) -> QTime:
        return self._end_time

    @property
    def symptoms(self) -> str:
        return self._symptoms

    @property
    def status(self) -> str:
        return self._status

    @property
    def notes(self) -> str:
        return self._notes

    def conflicts_with(self, other: 'Appointment') -> bool:
        """Check if appointment conflicts with another"""
        if self.date != other.date or self.doctor_id != other.doctor_id:
            return False
        return max(self.start_time, other.start_time) < min(self.end_time, other.end_time)

    def __lt__(self, other: 'Appointment') -> bool:
        """Comparison for sorting"""
        if self.date != other.date:
            return self.date < other.date
        return self.start_time < other.start_time


class SymptomSpecialtyMapping:
    """Map symptoms to medical specialties"""
    MAPPING = {
        "heart": "Cardiology", "chest": "Cardiology", "cardiac": "Cardiology",
        "head": "Neurology", "headache": "Neurology", "migraine": "Neurology",
        "skin": "Dermatology", "rash": "Dermatology", "acne": "Dermatology",
        "bone": "Orthopedics", "fracture": "Orthopedics", "joint": "Orthopedics",
        "eye": "Ophthalmology", "vision": "Ophthalmology",
        "ear": "ENT", "nose": "ENT", "throat": "ENT",
        "stomach": "Gastroenterology", "digestive": "Gastroenterology",
        "lung": "Pulmonology", "respiratory": "Pulmonology", "cough": "Pulmonology",
        "mental": "Psychiatry", "anxiety": "Psychiatry", "depression": "Psychiatry",
    }

    @staticmethod
    def get_specialty(symptoms: str) -> str:
        """Get specialty based on symptoms"""
        symptoms_lower = symptoms.lower()
        for keyword, specialty in SymptomSpecialtyMapping.MAPPING.items():
            if keyword in symptoms_lower:
                return specialty
        return "General Practice"


# ============================================================================
# ALGORITHM METRICS & SEARCH
# ============================================================================

class AlgorithmMetrics:
    """Track algorithm performance"""

    def __init__(self):
        self.comparisons = 0
        self.iterations = 0
        self.execution_time = 0.0

    def reset(self):
        self.comparisons = 0
        self.iterations = 0
        self.execution_time = 0.0


class AppointmentSearchAlgorithms:
    """Search algorithms for appointments"""

    @staticmethod
    def binary_search_conflict(appointments: List[Appointment], new_appointment: Appointment,
                               metrics: AlgorithmMetrics) -> Tuple[bool, int]:
        """Binary search - O(log n)"""
        metrics.reset()
        start_time = time.perf_counter()

        sorted_apps = sorted(appointments)
        left, right = 0, len(sorted_apps) - 1

        while left <= right:
            metrics.iterations += 1
            mid = (left + right) // 2
            metrics.comparisons += 1

            if sorted_apps[mid].date < new_appointment.date:
                left = mid + 1
            elif sorted_apps[mid].date > new_appointment.date:
                right = mid - 1
            else:
                # Found a matching date, check all appointments on this date
                # Expand search window to cover reasonable daily volume
                for i in range(max(0, mid - 20), min(len(sorted_apps), mid + 20)):
                    metrics.comparisons += 1
                    if sorted_apps[i].conflicts_with(new_appointment):
                        metrics.execution_time = time.perf_counter() - start_time
                        return True, i
                break

        metrics.execution_time = time.perf_counter() - start_time
        return False, -1

    @staticmethod
    def linear_search_conflict(appointments: List[Appointment], new_appointment: Appointment,
                               metrics: AlgorithmMetrics) -> Tuple[bool, int]:
        """Linear search - O(n)"""
        metrics.reset()
        start_time = time.perf_counter()

        for idx, appointment in enumerate(appointments):
            metrics.iterations += 1
            metrics.comparisons += 1
            if appointment.conflicts_with(new_appointment):
                metrics.execution_time = time.perf_counter() - start_time
                return True, idx

        metrics.execution_time = time.perf_counter() - start_time
        return False, -1

    @staticmethod
    def binary_search_patient(patients: List[Patient], target_id: int, metrics: AlgorithmMetrics) -> Optional[Patient]:
        """Binary search for patient - O(log n)"""
        metrics.reset()
        start_time = time.perf_counter()

        # Assume patients list is sorted by ID (which we maintain)
        left, right = 0, len(patients) - 1

        while left <= right:
            metrics.iterations += 1
            mid = (left + right) // 2
            mid_val = patients[mid].id
            metrics.comparisons += 1

            if mid_val == target_id:
                metrics.execution_time = time.perf_counter() - start_time
                return patients[mid]
            elif mid_val < target_id:
                left = mid + 1
            else:
                right = mid - 1

        metrics.execution_time = time.perf_counter() - start_time
        return None

    @staticmethod
    def linear_search_patient(patients: List[Patient], target_id: int, metrics: AlgorithmMetrics) -> Optional[Patient]:
        """Linear search for patient - O(n)"""
        metrics.reset()
        start_time = time.perf_counter()

        for p in patients:
            metrics.iterations += 1
            metrics.comparisons += 1
            if p.id == target_id:
                metrics.execution_time = time.perf_counter() - start_time
                return p

        metrics.execution_time = time.perf_counter() - start_time
        return None


# ============================================================================
# DHS MANAGER
# ============================================================================

class DHSManager:
    """Divine Health System Manager"""

    def __init__(self):
        self.patients: Dict[int, Patient] = {}
        self.doctors: Dict[int, Doctor] = {}
        self.appointments: List[Appointment] = []
        self.patient_counter = 1
        self.appointment_counter = 1
        self._initialize_data()

    def _initialize_data(self):
        """Initialize with sample data"""
        self.patients[1] = Patient(1, "John Smith", "john@email.com", "07700900001", 45, "Hypertension")
        self.patients[2] = Patient(2, "Emma Johnson", "emma@email.com", "07700900002", 32, "Asthma")
        self.patients[3] = Patient(3, "Michael Brown", "michael@email.com", "07700900003", 58, "Diabetes")
        self.patient_counter = 4

        self.doctors[101] = Doctor(101, "Dr. James Wilson", "Cardiology", "MBBS, MD Cardiology")
        self.doctors[102] = Doctor(102, "Dr. Emily Chen", "Neurology", "MBBS, MD Neurology")
        self.doctors[103] = Doctor(103, "Dr. Robert Taylor", "General Practice", "MBBS, GP")
        self.doctors[104] = Doctor(104, "Dr. Lisa Anderson", "Pulmonology", "MBBS, MD Pulmonology")
        self.doctors[105] = Doctor(105, "Dr. David Kumar", "Orthopedics", "MBBS, MD Orthopedics")
        self.doctors[106] = Doctor(106, "Dr. Sophie Martin", "Dermatology", "MBBS, MD Dermatology")

        today = QDate.currentDate()
        self.appointments = [
            Appointment(1, 1, 101, today, QTime(9, 0), QTime(9, 30), "Heart palpitations", "Scheduled"),
            Appointment(2, 2, 104, today, QTime(10, 0), QTime(10, 30), "Persistent cough", "Scheduled"),
            Appointment(3, 3, 103, today, QTime(14, 0), QTime(14, 30), "General checkup", "Scheduled"),
        ]

    def add_patient(self, name: str, email: str, phone: str, age: int, medical_history: str = "") -> Patient:
        """Add new patient"""
        patient = Patient(self.patient_counter, name, email, phone, age, medical_history)
        self.patients[self.patient_counter] = patient
        self.patient_counter += 1
        return patient

    def generate_patients(self, count: int):
        """Generate dummy patients for testing"""
        names = ["Alice", "Bob", "Charlie", "David", "Eve", "Frank", "Grace", "Heidi", "Ivan", "Judy"]
        for i in range(count):
            name = f"{random.choice(names)} {self.patient_counter}"
            self.add_patient(name, f"user{self.patient_counter}@dhs.com", "07700000000", random.randint(18, 90))
        return len(self.patients)

    def find_suitable_doctors(self, symptoms: str) -> List[Doctor]:
        """Find doctors based on symptoms"""
        specialty = SymptomSpecialtyMapping.get_specialty(symptoms)
        matching_doctors = [d for d in self.doctors.values() if d.specialty == specialty]

        if not matching_doctors:
            matching_doctors = [d for d in self.doctors.values() if d.specialty == "General Practice"]

        return matching_doctors

    def get_available_slots(self, doctor_id: int, date: QDate, include_conflicts: bool = False) -> List[
        Tuple[QTime, QTime]]:
        """Get available time slots (optionally include conflicts for simulation)"""
        doctor = self.doctors.get(doctor_id)
        if not doctor:
            return []

        doctor_appointments = [a for a in self.appointments
                               if a.doctor_id == doctor_id and a.date == date and a.status != "Cancelled"]

        available_slots = []
        for slot_start, slot_end in doctor.available_slots:
            slot_start_min = slot_start.hour() * 60 + slot_start.minute()
            slot_end_min = slot_end.hour() * 60 + slot_end.minute()

            current_min = slot_start_min
            while current_min + 30 <= slot_end_min:
                current_time = QTime(current_min // 60, current_min % 60)
                end_time = QTime((current_min + 30) // 60, (current_min + 30) % 60)

                is_free = True
                if not include_conflicts:
                    for apt in doctor_appointments:
                        apt_start_min = apt.start_time.hour() * 60 + apt.start_time.minute()
                        apt_end_min = apt.end_time.hour() * 60 + apt.end_time.minute()

                        if not (end_time.hour() * 60 + end_time.minute() <= apt_start_min or
                                current_min >= apt_end_min):
                            is_free = False
                            break

                if is_free or include_conflicts:
                    available_slots.append((current_time, end_time))

                current_min += 30

        return available_slots

    def book_appointment(self, patient_id: int, doctor_id: int, date: QDate,
                         start_time: QTime, end_time: QTime, symptoms: str) -> Tuple[bool, str]:
        """Book an appointment"""
        new_apt = Appointment(
            self.appointment_counter,
            patient_id,
            doctor_id,
            date,
            start_time,
            end_time,
            symptoms
        )
        self.appointment_counter += 1

        metrics = AlgorithmMetrics()
        has_conflict, _ = AppointmentSearchAlgorithms.binary_search_conflict(
            self.appointments, new_apt, metrics
        )

        if has_conflict:
            return False, "Time slot not available."

        self.appointments.append(new_apt)
        return True, f"Appointment booked! ID: {new_apt.id}"

    def get_patient_appointments(self, patient_id: int) -> List[Appointment]:
        """Get all appointments for a patient"""
        return sorted([a for a in self.appointments if a.patient_id == patient_id])

    def get_doctor_appointments(self, doctor_id: int) -> List[Appointment]:
        """Get all appointments for a doctor"""
        return sorted([a for a in self.appointments if a.doctor_id == doctor_id])


# ============================================================================
# PERFORMANCE GRAPH WIDGET
# ============================================================================

class PerformanceGraphWidget(QWidget):
    """High-fidelity performance comparison graph"""

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("📊 Algorithm Performance Analysis")
        f = QFont()
        f.setPointSize(14)
        f.setBold(True)
        title.setFont(f)
        title.setStyleSheet(f"color: black;")
        layout.addWidget(title)

        # Graph Container
        self.graph_canvas = GraphCanvas()
        layout.addWidget(self.graph_canvas)

        # Legend
        legend_layout = QHBoxLayout()
        legend_layout.setContentsMargins(15, 10, 15, 10)  # Apply contents margins to the layout itself

        l1 = QLabel("■ Binary Search O(log n)")
        l1.setStyleSheet(f"color: {PremiumTheme.NHS_GREEN}; font-weight: bold; font-size: 14px;")
        l2 = QLabel("■ Linear Search O(n)")
        l2.setStyleSheet(f"color: {PremiumTheme.NHS_ORANGE}; font-weight: bold; font-size: 14px;")

        legend_layout.addWidget(l1)
        legend_layout.addSpacing(20)
        legend_layout.addWidget(l2)
        legend_layout.addStretch()

        layout.addLayout(legend_layout)


class GraphCanvas(QWidget):
    """Custom painted graph widget"""

    def __init__(self):
        super().__init__()
        self.setStyleSheet(
            f"background-color: {PremiumTheme.BG_SECONDARY}; border: 1px solid {PremiumTheme.BORDER_GREY}; border-radius: 8px;")
        self.setMinimumHeight(400)
        self.max_n = 100

    def set_max_n(self, n):
        self.max_n = max(100, n)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()
        padding_left = 60
        padding_bottom = 50
        padding_top = 20
        padding_right = 30

        # Background
        painter.fillRect(self.rect(), QColor("white"))

        # Draw Grid
        painter.setPen(QPen(QColor("#E2E8F0"), 1, Qt.PenStyle.DashLine))

        graph_w = w - padding_left - padding_right
        graph_h = h - padding_top - padding_bottom
        origin_x = padding_left
        origin_y = h - padding_bottom

        # Scale factors
        max_n = self.max_n
        max_ops = max_n  # Linear scales with N

        # Horizontal lines & Y-axis labels
        painter.setFont(QFont("Arial", 10))
        for i in range(11):
            y_ratio = i / 10
            y = origin_y - (y_ratio * graph_h)
            painter.setPen(QPen(QColor("#E2E8F0"), 1, Qt.PenStyle.DashLine))
            painter.drawLine(origin_x, int(y), w - padding_right, int(y))

            # Label
            val = int(y_ratio * max_ops)
            painter.setPen(QPen(Qt.GlobalColor.black))
            painter.drawText(QRect(0, int(y) - 10, padding_left - 10, 20),
                             Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, str(val))

        # Vertical lines & X-axis labels
        for i in range(11):
            x_ratio = i / 10
            x = origin_x + (x_ratio * graph_w)
            painter.setPen(QPen(QColor("#E2E8F0"), 1, Qt.PenStyle.DashLine))
            painter.drawLine(int(x), origin_y, int(x), padding_top)

            # Label
            val = int(x_ratio * max_n)
            painter.setPen(QPen(Qt.GlobalColor.black))
            painter.drawText(QRect(int(x) - 20, h - padding_bottom + 5, 40, 20), Qt.AlignmentFlag.AlignCenter, str(val))

        # Draw Axes (Thicker Black Lines)
        painter.setPen(QPen(Qt.GlobalColor.black, 2))
        painter.drawLine(origin_x, origin_y, w - padding_right, origin_y)  # X
        painter.drawLine(origin_x, origin_top := padding_top, origin_x, origin_y)  # Y

        # Axis Titles
        font_title = QFont("Arial", 11, QFont.Weight.Bold)
        painter.setFont(font_title)

        # X-Axis Title
        painter.drawText(QRect(padding_left, h - 25, graph_w, 25), Qt.AlignmentFlag.AlignCenter,
                         "Input Size (N) - Number of Appointments")

        # Y-Axis Title (Rotated)
        painter.save()
        painter.translate(15, h / 2)
        painter.rotate(-90)
        painter.drawText(QRect(-100, -15, 200, 30), Qt.AlignmentFlag.AlignCenter, "Operations (Time Complexity)")
        painter.restore()

        # Plot Data

        # Linear path (O(n))
        path_linear = QPainterPath()
        path_linear.moveTo(origin_x, origin_y)

        # Binary path (O(log n))
        path_binary = QPainterPath()
        path_binary.moveTo(origin_x, origin_y)

        for n in range(1, max_n + 1):
            x = origin_x + (n / max_n) * graph_w

            # Linear y (y = x)
            y_lin_val = n
            y_lin = origin_y - (y_lin_val / max_ops) * graph_h
            if n == 1:
                path_linear.moveTo(x, y_lin)
            else:
                path_linear.lineTo(x, y_lin)

            # Binary y (y = log2(x)) -> SCALED for visibility
            y_bin_val = math.log2(n) * 5
            if y_bin_val > max_ops: y_bin_val = max_ops

            y_bin = origin_y - (y_bin_val / max_ops) * graph_h
            if n == 1:
                path_binary.moveTo(x, y_bin)
            else:
                path_binary.lineTo(x, y_bin)

        # Draw Linear
        painter.setPen(QPen(QColor(PremiumTheme.NHS_ORANGE), 4))  # Thicker
        painter.drawPath(path_linear)

        # Draw Binary
        painter.setPen(QPen(QColor(PremiumTheme.NHS_GREEN), 4))  # Thicker
        painter.drawPath(path_binary)


# ============================================================================
# STAT CARD
# ============================================================================

class StatCard(QFrame):
    """Stat card with modern design"""

    def __init__(self, title: str, value: str, icon: str = "", color: str = PremiumTheme.NHS_BLUE):
        super().__init__()
        self.setObjectName("Card")
        self.setFixedHeight(110)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(8)

        # Header with icon
        header_layout = QHBoxLayout()
        if icon:
            icon_label = QLabel(icon)
            icon_label.setStyleSheet(f"font-size: 22px;")
            header_layout.addWidget(icon_label)

        title_label = QLabel(title)
        title_font = QFont()
        title_font.setPointSize(10)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {PremiumTheme.TEXT_GREY}; font-weight: 500;")
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        layout.addLayout(header_layout)

        # Value
        value_label = QLabel(value)
        value_font = QFont()
        value_font.setPointSize(22)
        value_font.setBold(True)
        value_label.setFont(value_font)
        value_label.setStyleSheet(f"color: {color};")
        layout.addWidget(value_label)

        layout.addStretch()

        # Shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(12)
        shadow.setColor(QColor(0, 0, 0, 20))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)


# ============================================================================
# APPOINTMENT CARD
# ============================================================================

class AppointmentCard(QFrame):
    """Appointment card"""

    def __init__(self, appointment: Appointment, manager: 'DHSManager'):
        super().__init__()
        self.setObjectName("Card")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(8)

        # Header
        header_layout = QHBoxLayout()

        patient = manager.patients.get(appointment.patient_id)
        doctor = manager.doctors.get(appointment.doctor_id)

        patient_name = QLabel(f"👤 {patient.name if patient else 'Unknown'}")
        patient_name_font = QFont()
        patient_name_font.setBold(True)
        patient_name.setFont(patient_name_font)
        patient_name.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        header_layout.addWidget(patient_name)

        status_label = QLabel(appointment.status)
        status_color = PremiumTheme.NHS_GREEN if appointment.status == "Scheduled" else PremiumTheme.NHS_RED
        status_label.setStyleSheet(f"color: {status_color}; font-weight: bold;")
        header_layout.addStretch()
        header_layout.addWidget(status_label)

        layout.addLayout(header_layout)

        # Doctor
        doctor_text = f"👨‍⚕️ {doctor.name if doctor else 'Unknown'} ({doctor.specialty if doctor else 'N/A'})"
        doctor_label = QLabel(doctor_text)
        doctor_label.setStyleSheet(f"color: {PremiumTheme.TEXT_GREY}; font-weight: 500;")
        layout.addWidget(doctor_label)

        # Date and Time
        date_time_text = f"📅 {appointment.date.toString('ddd, dd MMM')} | 🕐 {appointment.start_time.toString('HH:mm')} - {appointment.end_time.toString('HH:mm')}"
        date_time_label = QLabel(date_time_text)
        date_time_label.setStyleSheet(f"color: {PremiumTheme.TEXT_GREY}; font-size: 11px;")
        layout.addWidget(date_time_label)

        # Symptoms
        symptoms_label = QLabel(f"🔍 {appointment.symptoms}")
        symptoms_label.setStyleSheet(f"color: {PremiumTheme.TEXT_GREY}; font-size: 11px;")
        layout.addWidget(symptoms_label)

        # Shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(8)
        shadow.setColor(QColor(0, 0, 0, 15))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)


# ============================================================================
# APPOINTMENT TABLE
# ============================================================================

class AppointmentTable(QTableWidget):
    """Professional appointment table"""

    def __init__(self):
        super().__init__()
        self.setColumnCount(7)
        self.setHorizontalHeaderLabels(["ID", "Patient", "Doctor", "Date", "Start", "End", "Status"])
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.setAlternatingRowColors(True)
        self.setMaximumHeight(300)

    def load_appointments(self, appointments: List[Appointment], manager: 'DHSManager'):
        """Load appointments into table"""
        self.setRowCount(0)
        for apt in appointments:
            row = self.rowCount()
            self.insertRow(row)

            self.setItem(row, 0, QTableWidgetItem(str(apt.id)))

            patient = manager.patients.get(apt.patient_id)
            self.setItem(row, 1, QTableWidgetItem(patient.name if patient else "Unknown"))

            doctor = manager.doctors.get(apt.doctor_id)
            self.setItem(row, 2, QTableWidgetItem(doctor.name if doctor else "Unknown"))

            self.setItem(row, 3, QTableWidgetItem(apt.date.toString("yyyy-MM-dd")))
            self.setItem(row, 4, QTableWidgetItem(apt.start_time.toString("HH:mm")))
            self.setItem(row, 5, QTableWidgetItem(apt.end_time.toString("HH:mm")))
            self.setItem(row, 6, QTableWidgetItem(apt.status))


# ============================================================================
# PREMIUM HEADER
# ============================================================================

class PremiumHeader(QFrame):
    """Premium header"""

    def __init__(self):
        super().__init__()
        self.setObjectName("Header")
        self.setFixedHeight(100)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(20)

        # Logo/Title
        title = QLabel("DHS")
        title_font = QFont()
        title_font.setPointSize(28)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: black;")

        subtitle = QLabel("Divine Health System")
        subtitle_font = QFont()
        subtitle_font.setPointSize(11)
        subtitle.setFont(subtitle_font)
        subtitle.setStyleSheet("color: black;")

        title_layout = QVBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(3)
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        layout.addLayout(title_layout)
        layout.addStretch()

        # Info
        info = QLabel("🏥 Professional Healthcare Appointment System")
        info.setStyleSheet("color: #E6F0F9; font-size: 11px;")
        layout.addWidget(info)


# ============================================================================
# PATIENT REGISTRATION DIALOG
# ============================================================================

class PatientRegistrationDialog(QDialog):
    """Dialog for registering new patient"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Register New Patient")
        self.setGeometry(100, 100, 500, 400)
        self.patient = None

        PremiumTheme.apply_stylesheet(QApplication.instance())

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Title
        title = QLabel("📋 New Patient Registration")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        layout.addWidget(title)

        # Form
        form_layout = QGridLayout()
        form_layout.setSpacing(12)

        # Name
        form_layout.addWidget(QLabel("Full Name:"), 0, 0)
        self.name_input = QLineEdit()
        self.name_input.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        form_layout.addWidget(self.name_input, 0, 1)

        # Email
        form_layout.addWidget(QLabel("Email:"), 1, 0)
        self.email_input = QLineEdit()
        self.email_input.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        form_layout.addWidget(self.email_input, 1, 1)

        # Phone
        form_layout.addWidget(QLabel("Phone:"), 2, 0)
        self.phone_input = QLineEdit()
        self.phone_input.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        form_layout.addWidget(self.phone_input, 2, 1)

        # Age
        form_layout.addWidget(QLabel("Age:"), 3, 0)
        self.age_input = QSpinBox()
        self.age_input.setRange(1, 120)
        self.age_input.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        form_layout.addWidget(self.age_input, 3, 1)

        # Medical History
        form_layout.addWidget(QLabel("Medical History:"), 4, 0)
        self.history_input = QTextEdit()
        self.history_input.setMaximumHeight(80)
        self.history_input.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        form_layout.addWidget(self.history_input, 4, 1)

        layout.addLayout(form_layout)

        # Buttons
        button_layout = QHBoxLayout()

        register_btn = QPushButton("✓ Register Patient")
        register_btn.setObjectName("Success")
        register_btn.clicked.connect(self.register)
        button_layout.addWidget(register_btn)

        cancel_btn = QPushButton("✕ Cancel")
        cancel_btn.setObjectName("Secondary")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        layout.addLayout(button_layout)

    def register(self):
        """Register patient"""
        if not self.name_input.text():
            QMessageBox.warning(self, "Error", "Please enter patient name")
            return

        if not self.email_input.text():
            QMessageBox.warning(self, "Error", "Please enter email")
            return

        # Basic email validation
        if not re.match(r"[^@]+@[^@]+\.[^@]+", self.email_input.text()):
            QMessageBox.warning(self, "Error", "Please enter a valid email address")
            return

        if not self.phone_input.text():
            QMessageBox.warning(self, "Error", "Please enter phone")
            return

        # Basic phone validation (digits only, at least 10)
        phone = self.phone_input.text()
        if not phone.isdigit() or len(phone) < 10:
            QMessageBox.warning(self, "Error", "Please enter a valid phone number (digits only, min 10)")
            return

        self.patient = {
            'name': self.name_input.text(),
            'email': self.email_input.text(),
            'phone': self.phone_input.text(),
            'age': self.age_input.value(),
            'medical_history': self.history_input.toPlainText()
        }

        self.accept()


# ============================================================================
# MAIN APPLICATION
# ============================================================================

class DHSApplication(QMainWindow):
    """Premium HiFi DHS Application"""

    def __init__(self):
        super().__init__()
        self.manager = DHSManager()
        self.current_patient_id = 1
        self.init_ui()

    def init_ui(self):
        """Initialize user interface"""
        self.setWindowTitle("DHS - Divine Health System (Premium HiFi Edition)")
        self.setGeometry(30, 30, 1600, 1000)

        PremiumTheme.apply_stylesheet(QApplication.instance())

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header
        header = PremiumHeader()
        main_layout.addWidget(header)

        # Tabs
        tabs = QTabWidget()
        tabs.setStyleSheet(f"background-color: {PremiumTheme.BG_PRIMARY};")

        dashboard = self.create_dashboard()
        tabs.addTab(dashboard, "🏠 Dashboard")

        book_apt = self.create_book_appointment()
        tabs.addTab(book_apt, "📅 Book Appointment")

        all_apt = self.create_all_appointments()
        tabs.addTab(all_apt, "👥 All Appointments")

        complexity = self.create_complexity_analysis()
        tabs.addTab(complexity, "📊 Complexity Analysis")

        self.graph_widget = PerformanceGraphWidget()
        tabs.addTab(self.graph_widget, "📈 Performance Graph")

        comparison = self.create_algorithm_comparison()
        tabs.addTab(comparison, "⚡ Algorithm Comparison")

        patient_search = self.create_patient_search()
        tabs.addTab(patient_search, "🔍 Patient Search")

        main_layout.addWidget(tabs)

    def shake_widget(self, widget):
        """Apply a shake animation to a widget"""
        animation = QPropertyAnimation(widget, b"pos")
        animation.setDuration(400)
        animation.setLoopCount(2)

        # Calculate key positions directly
        pos = widget.pos()
        x, y = pos.x(), pos.y()

        animation.setKeyValueAt(0, QPoint(x, y))
        animation.setKeyValueAt(0.2, QPoint(x - 10, y))
        animation.setKeyValueAt(0.4, QPoint(x + 10, y))
        animation.setKeyValueAt(0.6, QPoint(x - 10, y))
        animation.setKeyValueAt(0.8, QPoint(x + 10, y))
        animation.setKeyValueAt(1, QPoint(x, y))

        animation.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        # Store animation reference to prevent garbage collection
        setattr(widget, "_shake_animation", animation)

    def create_dashboard(self) -> QWidget:
        """Create dashboard tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Stats
        stats_layout = QGridLayout()
        stats_layout.setSpacing(15)

        stat_data = [
            ("Total Appointments", str(len(self.manager.appointments)), "📅", PremiumTheme.NHS_BLUE),
            ("Available Doctors", str(len(self.manager.doctors)), "👨‍⚕️", PremiumTheme.NHS_GREEN),
            ("Registered Patients", str(len(self.manager.patients)), "👥", PremiumTheme.NHS_ORANGE),
            ("Scheduled Today", "3", "✓", PremiumTheme.NHS_AQUA),
        ]

        for idx, (title, value, icon, color) in enumerate(stat_data):
            card = StatCard(title, value, icon, color)
            stats_layout.addWidget(card, 0, idx)

        layout.addLayout(stats_layout)

        # Recent appointments
        label = QLabel("Recent Appointments")
        label_font = QFont()
        label_font.setBold(True)
        label_font.setPointSize(12)
        label.setFont(label_font)
        label.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        layout.addWidget(label)

        self.dashboard_table = AppointmentTable()
        self.dashboard_table.load_appointments(self.manager.appointments[-5:], self.manager)
        layout.addWidget(self.dashboard_table)

        # Appointment cards
        cards_label = QLabel("Upcoming Appointments")
        cards_label_font = QFont()
        cards_label_font.setBold(True)
        cards_label_font.setPointSize(12)
        cards_label.setFont(cards_label_font)
        cards_label.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        layout.addWidget(cards_label)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(10)

        for apt in self.manager.appointments[-3:]:
            card = AppointmentCard(apt, self.manager)
            scroll_layout.addWidget(card)

        scroll_layout.addStretch()
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)

        layout.addStretch()
        return widget

    def create_book_appointment(self) -> QWidget:
        """Create book appointment tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        main_container = QHBoxLayout()
        main_container.setSpacing(20)

        # Left: Calendar
        left_frame = QFrame()
        left_frame.setObjectName("Card")
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(15, 15, 15, 15)
        left_layout.setSpacing(10)

        cal_title = QLabel("📅 Select Date")
        cal_title_font = QFont()
        cal_title_font.setBold(True)
        cal_title.setFont(cal_title_font)
        cal_title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        left_layout.addWidget(cal_title)

        self.calendar = QCalendarWidget()
        self.calendar.setMinimumDate(QDate.currentDate())
        self.calendar.setMaximumDate(QDate.currentDate().addDays(30))
        self.calendar.setGridVisible(True)
        left_layout.addWidget(self.calendar)

        main_container.addWidget(left_frame, 1)

        # Right: Booking Form
        right_frame = QFrame()
        right_frame.setObjectName("Card")
        right_layout = QVBoxLayout(right_frame)
        right_layout.setContentsMargins(15, 15, 15, 15)
        right_layout.setSpacing(12)

        form_title = QLabel("📋 Book Your Appointment")
        form_title_font = QFont()
        form_title_font.setBold(True)
        form_title_font.setPointSize(12)
        form_title.setFont(form_title_font)
        form_title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        right_layout.addWidget(form_title)

        # Patient selection
        patient_label = QLabel("Select Patient:")
        patient_label.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK}; font-weight: 600;")
        right_layout.addWidget(patient_label)

        patient_layout = QHBoxLayout()
        patient_combo = QComboBox()
        for pid, patient in self.manager.patients.items():
            patient_combo.addItem(patient.name, pid)
        patient_combo.currentIndexChanged.connect(
            lambda: setattr(self, 'current_patient_id', patient_combo.currentData()))
        patient_layout.addWidget(patient_combo)

        add_patient_btn = QPushButton("+ Add Patient")
        add_patient_btn.setObjectName("Secondary")
        add_patient_btn.setMaximumWidth(120)
        add_patient_btn.clicked.connect(self.add_new_patient)
        patient_layout.addWidget(add_patient_btn)

        right_layout.addLayout(patient_layout)
        self.patient_combo = patient_combo

        # Symptoms
        symptoms_label = QLabel("Describe Your Symptoms:")
        symptoms_label.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK}; font-weight: 600;")
        right_layout.addWidget(symptoms_label)
        symptoms_text = QTextEdit()
        symptoms_text.setPlaceholderText("e.g., Heart palpitations, chest pain...")
        symptoms_text.setMaximumHeight(80)
        symptoms_text.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        right_layout.addWidget(symptoms_text)

        # Doctor selection
        doctor_label = QLabel("Recommended Doctor:")
        doctor_label.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK}; font-weight: 600;")
        right_layout.addWidget(doctor_label)
        doctor_combo = QComboBox()
        doctor_combo.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        right_layout.addWidget(doctor_combo)

        def update_doctors():
            symptoms = symptoms_text.toPlainText()
            suitable_doctors = self.manager.find_suitable_doctors(symptoms)
            doctor_combo.clear()
            for doctor in suitable_doctors:
                doctor_combo.addItem(f"{doctor.name} - {doctor.specialty}", doctor.id)

        symptoms_text.textChanged.connect(update_doctors)

        # Time slot selection
        time_label = QLabel("Select Time Slot:")
        time_label.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK}; font-weight: 600;")
        right_layout.addWidget(time_label)
        time_combo = QComboBox()
        time_combo.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        right_layout.addWidget(time_combo)

        # Conflict Simulation Toggle
        sim_layout = QHBoxLayout()
        sim_check = QCheckBox("⚠️ Simulation Mode: Allow Conflicting Slots")
        sim_check.setChecked(True)  # Default to True for easy demo
        sim_check.setStyleSheet(f"color: {PremiumTheme.NHS_ORANGE}; font-weight: bold;")
        sim_layout.addWidget(sim_check)
        sim_layout.addStretch()
        right_layout.addLayout(sim_layout)

        def update_time_slots():
            selected_date = self.calendar.selectedDate()
            doctor_id = doctor_combo.currentData()
            if doctor_id:
                # Use simulation mode flag
                include_conflicts = sim_check.isChecked()
                slots = self.manager.get_available_slots(doctor_id, selected_date, include_conflicts)

                time_combo.clear()
                for start, end in slots:
                    slot_text = f"{start.toString('HH:mm')} - {end.toString('HH:mm')}"
                    time_combo.addItem(slot_text, (start, end))

        self.calendar.clicked.connect(update_time_slots)
        doctor_combo.currentIndexChanged.connect(update_time_slots)
        sim_check.stateChanged.connect(update_time_slots)

        # Status label
        status_label = QLabel("")
        status_label.setWordWrap(True)
        status_label.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        right_layout.addWidget(status_label)

        # Book button
        book_btn = QPushButton("✓ Book Appointment")
        book_btn.setObjectName("Success")
        # Inline style to force visibility on stubborn platforms
        book_btn.setStyleSheet(
            f"background-color: {PremiumTheme.NHS_GREEN}; color: white; border-radius: 8px; padding: 12px; font-weight: bold;")
        book_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        book_btn.setFixedHeight(45)
        book_btn_font = QFont()
        book_btn_font.setPointSize(11)
        book_btn_font.setBold(True)
        book_btn.setFont(book_btn_font)

        def on_book():
            symptoms = symptoms_text.toPlainText()
            if not symptoms.strip():
                status_label.setText("❌ Please describe your symptoms")
                status_label.setStyleSheet(f"color: {PremiumTheme.NHS_RED};")
                self.shake_widget(book_btn)  # Shake animation
                return

            doctor_id = doctor_combo.currentData()
            if not doctor_id:
                status_label.setText("❌ Please select a doctor")
                status_label.setStyleSheet(f"color: {PremiumTheme.NHS_RED};")
                return

            time_slot = time_combo.currentData()
            if not time_slot:
                status_label.setText("❌ No available time slots")
                status_label.setStyleSheet(f"color: {PremiumTheme.NHS_RED};")
                return

            start_time, end_time = time_slot
            success, message = self.manager.book_appointment(
                self.current_patient_id,
                doctor_id,
                self.calendar.selectedDate(),
                start_time,
                end_time,
                symptoms
            )

            if success:
                status_label.setText(f"✓ {message}")
                status_label.setStyleSheet(f"color: {PremiumTheme.NHS_GREEN}; font-weight: bold;")
                symptoms_text.clear()
                self.dashboard_table.load_appointments(self.manager.appointments[-5:], self.manager)
                self.refresh_all_appointments()  # <--- Added global update trigger
            else:
                status_label.setText(f"⛔ CONFLICT DETECTED: {message}")
                status_label.setStyleSheet(f"color: {PremiumTheme.NHS_RED}; font-weight: bold;")
                self.shake_widget(book_btn)  # Shake animation

        book_btn.clicked.connect(on_book)
        right_layout.addWidget(book_btn)

        right_layout.addStretch()
        main_container.addWidget(right_frame, 1)

        layout.addLayout(main_container)
        return widget

    def add_new_patient(self):
        """Add new patient"""
        dialog = PatientRegistrationDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            patient_data = dialog.patient
            new_patient = self.manager.add_patient(
                patient_data['name'],
                patient_data['email'],
                patient_data['phone'],
                patient_data['age'],
                patient_data['medical_history']
            )
            self.patient_combo.addItem(new_patient.name, new_patient.id)
            self.patient_combo.setCurrentIndex(self.patient_combo.count() - 1)
            QMessageBox.information(self, "Success", f"Patient {new_patient.name} registered successfully!")

    def create_all_appointments(self) -> QWidget:
        """Create all appointments tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("👥 All Appointments")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(12)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        layout.addWidget(title)

        title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        layout.addWidget(title)

        self.all_appointments_table = AppointmentTable()
        layout.addWidget(self.all_appointments_table)

        self.refresh_all_appointments()

        layout.addStretch()
        return widget

    def refresh_all_appointments(self):
        """Refresh All Appointments tab"""
        if hasattr(self, 'all_appointments_table'):
            self.all_appointments_table.load_appointments(self.manager.appointments, self.manager)

        # Update graph range based on appointment count
        if hasattr(self, 'graph_widget'):
            self.graph_widget.graph_canvas.set_max_n(len(self.manager.appointments))

    def create_complexity_analysis(self) -> QWidget:
        """Create complexity analysis tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("📊 Algorithm Complexity Analysis")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(14)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        layout.addWidget(title)

        # Binary Search
        binary_frame = QFrame()
        binary_frame.setObjectName("Card")
        binary_layout = QVBoxLayout(binary_frame)
        binary_layout.setContentsMargins(20, 20, 20, 20)
        binary_layout.setSpacing(10)

        binary_title = QLabel("🔍 Binary Search (Conflict Detection)")
        binary_title_font = QFont()
        binary_title_font.setBold(True)
        binary_title_font.setPointSize(12)
        binary_title.setFont(binary_title_font)
        binary_title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        binary_layout.addWidget(binary_title)

        binary_time = QLabel("⏱️  Time Complexity: O(log n)")
        binary_time.setStyleSheet(f"color: {PremiumTheme.NHS_GREEN}; font-weight: bold; font-size: 13px;")
        binary_layout.addWidget(binary_time)

        binary_space = QLabel("💾 Space Complexity: O(1)")
        binary_space.setStyleSheet(f"color: {PremiumTheme.NHS_GREEN}; font-weight: bold; font-size: 13px;")
        binary_layout.addWidget(binary_space)

        binary_desc = QLabel(
            "Mathematical Equation:\n"
            "T(n) = T(n/2) + O(1)\n"
            "Solution: T(n) = O(log₂ n)\n\n"
            "Where n = number of appointments\n"
            "✓ Optimal for large appointment databases\n"
            "✓ Requires sorted appointment list"
        )
        binary_desc.setStyleSheet(f"color: {PremiumTheme.TEXT_GREY}; font-size: 11px; line-height: 1.6;")
        binary_layout.addWidget(binary_desc)

        layout.addWidget(binary_frame)

        # Linear Search
        linear_frame = QFrame()
        linear_frame.setObjectName("Card")
        linear_layout = QVBoxLayout(linear_frame)
        linear_layout.setContentsMargins(20, 20, 20, 20)
        linear_layout.setSpacing(10)

        linear_title = QLabel("🔍 Linear Search (Conflict Detection)")
        linear_title_font = QFont()
        linear_title_font.setBold(True)
        linear_title_font.setPointSize(12)
        linear_title.setFont(linear_title_font)
        linear_title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        linear_layout.addWidget(linear_title)

        linear_time = QLabel("⏱️  Time Complexity: O(n)")
        linear_time.setStyleSheet(f"color: {PremiumTheme.NHS_ORANGE}; font-weight: bold; font-size: 13px;")
        linear_layout.addWidget(linear_time)

        linear_space = QLabel("💾 Space Complexity: O(1)")
        linear_space.setStyleSheet(f"color: {PremiumTheme.NHS_ORANGE}; font-weight: bold; font-size: 13px;")
        linear_layout.addWidget(linear_space)

        linear_desc = QLabel(
            "Mathematical Equation:\n"
            "T(n) = n × O(1)\n"
            "Solution: T(n) = O(n)\n\n"
            "Where n = number of appointments\n"
            "✓ Suitable for smaller datasets\n"
            "✓ Works on unsorted data"
        )
        linear_desc.setStyleSheet(f"color: {PremiumTheme.TEXT_GREY}; font-size: 11px; line-height: 1.6;")
        linear_layout.addWidget(linear_desc)

        layout.addWidget(linear_frame)

        # Comparison Table
        comp_frame = QFrame()
        comp_frame.setObjectName("Card")
        comp_layout = QVBoxLayout(comp_frame)
        comp_layout.setContentsMargins(20, 20, 20, 20)
        comp_layout.setSpacing(10)

        comp_title = QLabel("📈 Performance Comparison Table")
        comp_title_font = QFont()
        comp_title_font.setBold(True)
        comp_title.setFont(comp_title_font)
        comp_title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        comp_layout.addWidget(comp_title)

        comp_table = QTableWidget()
        comp_table.setColumnCount(3)
        comp_table.setRowCount(4)
        comp_table.setHorizontalHeaderLabels(["Metric", "Binary Search", "Linear Search"])
        comp_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)

        comp_table.setItem(0, 0, QTableWidgetItem("Best Case"))
        comp_table.setItem(0, 1, QTableWidgetItem("O(1)"))
        comp_table.setItem(0, 2, QTableWidgetItem("O(1)"))

        comp_table.setItem(1, 0, QTableWidgetItem("Average Case"))
        comp_table.setItem(1, 1, QTableWidgetItem("O(log n)"))
        comp_table.setItem(1, 2, QTableWidgetItem("O(n/2)"))

        comp_table.setItem(2, 0, QTableWidgetItem("Worst Case"))
        comp_table.setItem(2, 1, QTableWidgetItem("O(log n)"))
        comp_table.setItem(2, 2, QTableWidgetItem("O(n)"))

        comp_table.setItem(3, 0, QTableWidgetItem("Prerequisite"))
        comp_table.setItem(3, 1, QTableWidgetItem("Sorted Data"))
        comp_table.setItem(3, 2, QTableWidgetItem("Any Order"))

        comp_layout.addWidget(comp_table)
        layout.addWidget(comp_frame)

        layout.addStretch()
        return widget

    def create_patient_search(self) -> QWidget:
        """Create patient search tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("🔍 Patient Search Analysis")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(14)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        layout.addWidget(title)

        # Generator
        gen_frame = QFrame()
        gen_frame.setObjectName("Card")
        gen_layout = QHBoxLayout(gen_frame)
        gen_layout.setContentsMargins(20, 15, 20, 15)

        gen_label = QLabel("Generate Database:")
        gen_label.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK}; font-weight: bold;")
        gen_layout.addWidget(gen_label)

        gen_spin = QSpinBox()
        gen_spin.setRange(100, 50000)
        gen_spin.setValue(1000)
        gen_spin.setSingleStep(1000)
        gen_spin.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        gen_layout.addWidget(gen_spin)

        gen_btn = QPushButton("Generate Patients")
        gen_btn.setStyleSheet(
            f"background-color: {PremiumTheme.NHS_BLUE}; color: white; border-radius: 6px; padding: 8px;")
        gen_layout.addWidget(gen_btn)

        gen_status = QLabel("Current: 3 patients")
        gen_status.setStyleSheet(f"color: {PremiumTheme.TEXT_GREY}; margin-left: 10px;")
        gen_layout.addWidget(gen_status)
        gen_layout.addStretch()

        layout.addWidget(gen_frame)

        # Search Control
        search_frame = QFrame()
        search_frame.setObjectName("Card")
        search_layout = QVBoxLayout(search_frame)
        search_layout.setContentsMargins(20, 20, 20, 20)
        search_layout.setSpacing(15)

        input_layout = QHBoxLayout()
        input_label = QLabel("Patient ID to Search:")
        input_label.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK}; font-weight: bold;")
        input_layout.addWidget(input_label)

        id_input = QSpinBox()
        id_input.setRange(1, 1000000)
        id_input.setValue(1)
        id_input.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        input_layout.addWidget(id_input)

        input_layout.addStretch()
        search_layout.addLayout(input_layout)

        btn_layout = QHBoxLayout()
        linear_btn = QPushButton("Run Linear Search")
        linear_btn.setStyleSheet(
            f"background-color: {PremiumTheme.NHS_ORANGE}; color: white; border-radius: 6px; padding: 10px;")

        binary_btn = QPushButton("Run Binary Search")
        binary_btn.setStyleSheet(
            f"background-color: {PremiumTheme.NHS_GREEN}; color: white; border-radius: 6px; padding: 10px;")

        compare_btn = QPushButton("⚖️ Compare Both")
        compare_btn.setStyleSheet(
            f"background-color: {PremiumTheme.NHS_DARK_BLUE}; color: white; border-radius: 6px; padding: 10px;")

        btn_layout.addWidget(linear_btn)
        btn_layout.addWidget(binary_btn)
        btn_layout.addWidget(compare_btn)
        search_layout.addLayout(btn_layout)

        layout.addWidget(search_frame)

        # Results area
        result_text = QTextEdit()
        result_text.setReadOnly(True)
        result_text.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK}; font-family: Courier New;")
        layout.addWidget(result_text)

        layout.addStretch()

        # LOGIC
        def on_generate():
            count = gen_spin.value()
            total = self.manager.generate_patients(count)
            gen_status.setText(f"Current: {total} patients (Sorted)")
            QMessageBox.information(self, "Success", f"Generated {count} patients. Total: {total}")

        def run_search(mode):
            target_id = id_input.value()
            patients_list = list(self.manager.patients.values())
            # Ensure sorted for binary search correctness
            patients_list.sort(key=lambda x: x.id)

            res_str = ""

            if mode in ["linear", "both"]:
                metrics = AlgorithmMetrics()
                t0 = time.perf_counter()
                found = AppointmentSearchAlgorithms.linear_search_patient(patients_list, target_id, metrics)
                metrics.execution_time = time.perf_counter() - t0  # Double check time

                res_str += f"--- LINEAR SEARCH (ID: {target_id}) ---\n"
                res_str += f"Found: {found.name if found else 'Not Found'}\n"
                res_str += f"Comparisons: {metrics.comparisons}\n"
                res_str += f"Time: {metrics.execution_time * 1000:.4f} ms\n\n"

            if mode in ["binary", "both"]:
                metrics = AlgorithmMetrics()
                t0 = time.perf_counter()
                found = AppointmentSearchAlgorithms.binary_search_patient(patients_list, target_id, metrics)
                metrics.execution_time = time.perf_counter() - t0

                res_str += f"--- BINARY SEARCH (ID: {target_id}) ---\n"
                res_str += f"Found: {found.name if found else 'Not Found'}\n"
                res_str += f"Comparisons: {metrics.comparisons}\n"
                res_str += f"Time: {metrics.execution_time * 1000:.4f} ms\n\n"

            result_text.setPlainText(res_str)

        gen_btn.clicked.connect(on_generate)
        linear_btn.clicked.connect(lambda: run_search("linear"))
        binary_btn.clicked.connect(lambda: run_search("binary"))
        compare_btn.clicked.connect(lambda: run_search("both"))

        return widget

    def create_algorithm_comparison(self) -> QWidget:
        """Create algorithm comparison tab"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("⚡ Algorithm Performance Comparison")
        title_font = QFont()
        title_font.setBold(True)
        title_font.setPointSize(14)
        title.setFont(title_font)
        title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        layout.addWidget(title)

        # Control panel
        control_frame = QFrame()
        control_frame.setObjectName("Card")
        control_layout = QHBoxLayout(control_frame)
        control_layout.setContentsMargins(20, 15, 20, 15)
        control_layout.setSpacing(15)

        test_label = QLabel("Test Size:")
        test_label.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK}; font-weight: 600;")
        control_layout.addWidget(test_label)

        test_spin = QSpinBox()
        test_spin.setRange(10, 1000)
        test_spin.setValue(100)
        test_spin.setSingleStep(50)
        test_spin.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        control_layout.addWidget(test_spin)

        run_btn = QPushButton("▶ Run Comparison Test")
        run_btn.setObjectName("RunBtn")
        run_btn.setFixedWidth(180)
        # Inline style to force visibility on stubborn platforms
        run_btn.setStyleSheet(
            f"background-color: {PremiumTheme.NHS_BLUE}; color: white; border-radius: 8px; padding: 10px; font-weight: bold;")
        run_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        control_layout.addWidget(run_btn)

        control_layout.addStretch()
        layout.addWidget(control_frame)

        # Results table
        results_table = QTableWidget()
        results_table.setColumnCount(5)
        results_table.setHorizontalHeaderLabels(["Algorithm", "Comparisons", "Iterations", "Time (ms)", "Speedup"])
        results_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        results_table.setMaximumHeight(120)
        layout.addWidget(results_table)

        # Analysis
        analysis_frame = QFrame()
        analysis_frame.setObjectName("Card")
        analysis_layout = QVBoxLayout(analysis_frame)
        analysis_layout.setContentsMargins(20, 20, 20, 20)

        analysis_title = QLabel("📊 Detailed Analysis")
        analysis_title_font = QFont()
        analysis_title_font.setBold(True)
        analysis_title.setFont(analysis_title_font)
        analysis_title.setStyleSheet(f"color: {PremiumTheme.TEXT_DARK};")
        analysis_layout.addWidget(analysis_title)

        analysis_text = QLabel("")
        analysis_text.setWordWrap(True)
        analysis_text.setStyleSheet(f"color: {PremiumTheme.TEXT_GREY}; line-height: 1.8; font-size: 11px;")
        analysis_layout.addWidget(analysis_text)

        layout.addWidget(analysis_frame)

        def run_test():
            test_count = test_spin.value()

            test_apts = []
            today = QDate.currentDate()
            for i in range(test_count):
                apt = Appointment(
                    i,
                    random.randint(1, len(self.manager.patients)),
                    random.randint(101, 106),
                    today,
                    QTime(random.randint(9, 16), random.choice([0, 30])),
                    QTime(random.randint(9, 17), random.choice([0, 30])),
                    "Test"
                )
                test_apts.append(apt)

            test_apt = Appointment(
                9999,
                1,
                101,
                today,
                QTime(12, 0),
                QTime(12, 30),
                "Test"
            )

            binary_metrics = AlgorithmMetrics()
            AppointmentSearchAlgorithms.binary_search_conflict(test_apts, test_apt, binary_metrics)

            linear_metrics = AlgorithmMetrics()
            AppointmentSearchAlgorithms.linear_search_conflict(test_apts, test_apt, linear_metrics)

            results_table.setRowCount(0)

            row = results_table.rowCount()
            results_table.insertRow(row)
            results_table.setItem(row, 0, QTableWidgetItem("Binary Search"))
            results_table.setItem(row, 1, QTableWidgetItem(str(binary_metrics.comparisons)))
            results_table.setItem(row, 2, QTableWidgetItem(str(binary_metrics.iterations)))
            results_table.setItem(row, 3, QTableWidgetItem(f"{binary_metrics.execution_time * 1000:.6f}"))
            results_table.setItem(row, 4, QTableWidgetItem("1.0x (baseline)"))

            row = results_table.rowCount()
            results_table.insertRow(row)
            results_table.setItem(row, 0, QTableWidgetItem("Linear Search"))
            results_table.setItem(row, 1, QTableWidgetItem(str(linear_metrics.comparisons)))
            results_table.setItem(row, 2, QTableWidgetItem(str(linear_metrics.iterations)))
            results_table.setItem(row, 3, QTableWidgetItem(f"{linear_metrics.execution_time * 1000:.6f}"))

            speedup = linear_metrics.execution_time / binary_metrics.execution_time if binary_metrics.execution_time > 0 else 1
            results_table.setItem(row, 4, QTableWidgetItem(f"{speedup:.2f}x faster"))

            analysis = (
                f"📊 Test Configuration: {test_count} appointments analyzed\n\n"
                f"🔍 Binary Search Results:\n"
                f"   • Comparisons: {binary_metrics.comparisons}\n"
                f"   • Iterations: {binary_metrics.iterations}\n"
                f"   • Time: {binary_metrics.execution_time * 1000:.6f}ms\n\n"
                f"🔍 Linear Search Results:\n"
                f"   • Comparisons: {linear_metrics.comparisons}\n"
                f"   • Iterations: {linear_metrics.iterations}\n"
                f"   • Time: {linear_metrics.execution_time * 1000:.6f}ms\n\n"
                f"📈 Performance Gain:\n"
                f"   • Speedup: {speedup:.2f}x faster with binary search\n"
                f"   • Efficiency: {((linear_metrics.comparisons - binary_metrics.comparisons) / linear_metrics.comparisons * 100):.1f}% fewer comparisons\n"
                f"   • Recommendation: Binary search is optimal for appointment scheduling"
            )
            analysis_text.setText(analysis)

        run_btn.clicked.connect(run_test)

        layout.addStretch()
        return widget


# ============================================================================
# APPLICATION ENTRY POINT
# ============================================================================

def main():
    """Application entry point"""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # Required for custom colors on macOS
    window = DHSApplication()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
