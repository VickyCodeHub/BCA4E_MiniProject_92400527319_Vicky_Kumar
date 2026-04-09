# Weather App

Real-time Weather Desktop Application | BCA Semester 4 Python Mini Project

---

## Overview

Weather App is a desktop application that provides real-time weather information for any city worldwide. It fetches live data from OpenWeatherMap API and displays temperature, humidity, wind speed, weather conditions, and a 5-day forecast.

---

## Features

| Feature | Description |
|---------|-------------|
| Live Weather Search | Search any city worldwide |
| Temperature | Current temperature in Celsius |
| Humidity | Humidity percentage |
| Wind Speed | Wind speed in km/h |
| 5-Day Forecast | Weather prediction for next 5 days |
| Saved Cities | Save unlimited favorite cities |
| Search History | Automatic search log with timestamps |
| Day/Night Mode | Automatic theme switching |
| Delete Option | Right-click to remove saved cities |

---

## Technologies Used

- Python 3.11+ -> Core Programming
- Tkinter -> GUI Framework
- SQLite3 -> Database Management
- OpenWeatherMap API -> Weather Data Source
- PyInstaller -> App Packaging

---

## Project Structure
BCA4E_MiniProject_92400527319_Vicky_Kumar/
│
├── Code/
│ └── weatherApp.py 
├── Database/
│ └── weather_app.db 
│
└── README.md 

## Database Schema

### Table 1: saved_cities

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary Key |
| city_name | TEXT | City name (unique) |
| added_date | TEXT | Timestamp |

### Table 2: weather_data

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary Key |
| city_name | TEXT | City name |
| temperature | REAL | Celsius |
| humidity | INTEGER | Percentage |
| wind_speed | REAL | km/h |
| weather_condition | TEXT | Sunny, Rainy, etc. |
| last_updated | TEXT | Timestamp |

### Table 3: search_history

| Column | Type | Description |
|--------|------|-------------|
| id | INTEGER | Primary Key |
| city_name | TEXT | Searched city |
| temperature | REAL | Celsius |
| humidity | INTEGER | Percentage |
| wind_speed | REAL | km/h |
| weather_condition | TEXT | Weather description |
| search_date | TEXT | Timestamp |


## Project Info

| Field | Information |
| Course | BCA Semester 4 |
| Subject | Python Programming |
| Academic Year | 2025-26 |
| Guide | Prof. Tirth Bhadeshiya |

---

## Submission Date

09 April 2026