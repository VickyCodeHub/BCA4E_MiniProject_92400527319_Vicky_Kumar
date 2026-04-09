import tkinter as tk
from tkinter import messagebox, Toplevel
import requests
from PIL import Image, ImageTk
from io import BytesIO
from datetime import datetime, timezone
import math
import sqlite3

API_KEY = "bc53efb069fe3df19468d24417aef102"


# ========== COMPLETE DATABASE CLASS ==========
class Database:
    def __init__(self):
        self.conn = sqlite3.connect('weather_app.db')
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def create_tables(self):
        # Table 1: Saved Cities
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS saved_cities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_name TEXT UNIQUE,
                added_date TEXT
            )
        ''')
        
        # Table 2: Weather Data (City + Temperature + All Weather Info)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS weather_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_name TEXT NOT NULL,
                temperature REAL,
                feels_like REAL,
                humidity INTEGER,
                wind_speed REAL,
                weather_condition TEXT,
                last_updated TEXT
            )
        ''')
        
        # Table 3: Search History (Full History)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_name TEXT NOT NULL,
                temperature REAL,
                feels_like REAL,
                humidity INTEGER,
                wind_speed REAL,
                weather_condition TEXT,
                search_date TEXT
            )
        ''')
        
        self.conn.commit()
        print("✅ Complete Database Ready!")
    
    # ========== Saved Cities Functions ==========
    def save_city(self, city_name):
        try:
            self.cursor.execute('''
                INSERT OR IGNORE INTO saved_cities (city_name, added_date)
                VALUES (?, ?)
            ''', (city_name.title(), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            self.conn.commit()
            return True
        except:
            return False
    
    def get_all_cities(self):
        try:
            self.cursor.execute('SELECT city_name FROM saved_cities ORDER BY added_date DESC')
            return [row[0] for row in self.cursor.fetchall()]
        except:
            return []
    
    def delete_city(self, city_name):
        try:
            self.cursor.execute('DELETE FROM saved_cities WHERE city_name = ?', (city_name,))
            self.conn.commit()
            return True
        except:
            return False
    
    # ========== Weather Data Functions ==========
    def save_weather_data(self, city_name, temp, feels_like, humidity, wind, condition):
        try:
            self.cursor.execute('''
                INSERT OR REPLACE INTO weather_data 
                (city_name, temperature, feels_like, humidity, wind_speed, weather_condition, last_updated)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (city_name.title(), temp, feels_like, humidity, wind, condition,
                  datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            self.conn.commit()
            return True
        except:
            return False
    
    # ========== Search History Functions ==========
    def save_search_history(self, city_name, temp, feels_like, humidity, wind, condition):
        try:
            self.cursor.execute('''
                INSERT INTO search_history 
                (city_name, temperature, feels_like, humidity, wind_speed, weather_condition, search_date)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (city_name.title(), temp, feels_like, humidity, wind, condition,
                  datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            self.conn.commit()
            return True
        except:
            return False
    
    def get_search_history(self, limit=30):
        try:
            self.cursor.execute('''
                SELECT * FROM search_history 
                ORDER BY search_date DESC LIMIT ?
            ''', (limit,))
            return self.cursor.fetchall()
        except:
            return []
    
    def close(self):
        if self.conn:
            self.conn.close()


class SplashScreen:

    def __init__(self, root, on_get_started):
        self.root = root
        self.root.title("Weather")
        self.root.geometry("1000x680")
        self.on_get_started = on_get_started
        self.canvas = tk.Canvas(root, width=1000, height=680, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self._draw()
        self._add_widgets()

    def _draw(self):
        self.canvas.delete("bg")
        gradient = ["#87CEEB", "#87CEEB", "#89D0ED", "#8BD2EF", "#8DD4F1", "#8FD6F3", 
                    "#91D8F5", "#93DAF7", "#95DCF9", "#97DEFB", "#99E0FD", "#9BE2FF"]
        step = 680 // len(gradient)
        for i, c in enumerate(gradient):
            self.canvas.create_rectangle(0, i * step, 1000, (i + 1) * step + 4, fill=c, outline="", tags="bg")

    def _add_widgets(self):
        self.canvas.create_text(500, 150, text="🌤️", font=("Segoe UI", 72), tags="ui")
        self.canvas.create_text(500, 250, text="Weather", font=("Segoe UI", 48, "bold"), fill="#1A237E", tags="ui")
        self.canvas.create_text(500, 315, text="Get accurate weather updates", font=("Segoe UI", 14), fill="#37474F", tags="ui")
        self.canvas.create_line(370, 340, 630, 340, fill="#1A237E", width=2, tags="ui")
        
        get_started_btn = tk.Button(self.root, text="✨ GET STARTED →", font=("Segoe UI", 15, "bold"),
            bg="#1A237E", fg="white", activebackground="#283593", bd=0, padx=40, pady=14,
            cursor="hand2", relief="raised", command=self.on_get_started)
        self.canvas.create_window(500, 430, window=get_started_btn, tags="ui")
        
        self.canvas.create_line(350, 550, 650, 550, fill="#90A4AE", width=1, tags="ui")
        self.canvas.create_text(500, 575, text="Powered by OpenWeatherMap", font=("Segoe UI", 10), fill="#546E7A", tags="ui")
        self.canvas.create_text(500, 595, text="Version 2.0", font=("Segoe UI", 9), fill="#78909C", tags="ui")

    def destroy(self):
        for w in self.root.winfo_children():
            w.destroy()


class LocationDialog:
    def __init__(self, parent, on_location_selected):
        self.parent = parent
        self.on_location_selected = on_location_selected
        self.dialog = Toplevel(parent)
        self.dialog.title("Set Your Location")
        self.dialog.geometry("500x420")
        self.dialog.configure(bg="#E3F2FD")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self._create_widgets()
        
    def _create_widgets(self):
        main_frame = tk.Frame(self.dialog, bg="#E3F2FD")
        main_frame.pack(expand=True, fill="both", padx=30, pady=30)
        
        tk.Label(main_frame, text="🌍", font=("Segoe UI", 48), bg="#E3F2FD").pack(pady=(0, 10))
        tk.Label(main_frame, text="Where are you?", font=("Segoe UI", 20, "bold"), fg="#1A237E", bg="#E3F2FD").pack(pady=(0, 5))
        tk.Label(main_frame, text="Enter your city to get weather updates", font=("Segoe UI", 10), fg="#546E7A", bg="#E3F2FD").pack(pady=(0, 20))
        
        entry_frame = tk.Frame(main_frame, bg="#E3F2FD")
        entry_frame.pack(pady=10)
        
        self.city_entry = tk.Entry(entry_frame, font=("Segoe UI", 14), width=25, bg="white", fg="#1A237E",
                                   relief="solid", insertbackground="#1A237E", bd=2, highlightcolor="#1A237E")
        self.city_entry.pack(side="left", padx=(0, 10))
        self.city_entry.bind("<Return>", lambda e: self.confirm_location())
        
        confirm_btn = tk.Button(entry_frame, text="✓ CONFIRM", font=("Segoe UI", 12, "bold"),
            bg="#1A237E", fg="white", activebackground="#283593", relief="flat", cursor="hand2",
            padx=20, pady=8, command=self.confirm_location)
        confirm_btn.pack(side="left")
        
        tk.Label(main_frame, text="- OR -", font=("Segoe UI", 9), fg="#90A4AE", bg="#E3F2FD").pack(pady=(15, 5))
        
        auto_btn = tk.Button(main_frame, text="📍 USE MY CURRENT LOCATION", font=("Segoe UI", 11, "bold"),
            bg="#1A237E", fg="white", activebackground="#283593", relief="flat", cursor="hand2",
            padx=25, pady=10, command=self.use_current_location)
        auto_btn.pack(pady=5)
        
        self.city_entry.focus()
        
    def confirm_location(self):
        city = self.city_entry.get().strip()
        if city:
            self.dialog.destroy()
            self.on_location_selected(city)
        else:
            messagebox.showwarning("Warning", "Please enter a city name!")
    
    def use_current_location(self):
        try:
            data = requests.get("http://ip-api.com/json").json()
            lat = data["lat"]
            lon = data["lon"]
            weather_url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
            weather = requests.get(weather_url).json()
            city = weather["name"]
            self.dialog.destroy()
            self.on_location_selected(city)
        except Exception as e:
            messagebox.showerror("Error", f"Could not detect location\n{str(e)}")


class WeatherApp:

    def __init__(self, root):
        self.db = Database()
        self.root = root
        self.splash = SplashScreen(root, on_get_started=self._show_location_dialog)

    def _show_location_dialog(self):
        self.splash.destroy()
        LocationDialog(self.root, self._init_dashboard)
    
    def _init_dashboard(self, initial_city):
        self._build_dashboard()
        self.show_weather(initial_city)
        self.db.save_city(initial_city)
        self.load_saved_cities()
    
    def load_saved_cities(self):
        cities = self.db.get_all_cities()
        self.city_list.delete(0, tk.END)
        for city in cities:
            self.city_list.insert(tk.END, city)
    
    def go_back_to_splash(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.splash = SplashScreen(self.root, on_get_started=self._show_location_dialog)

    def _build_dashboard(self):
        self.root.title("Weather")
        self.root.geometry("1000x680")
        self.root.configure(bg="#0f0f13")
        self.sidebar_visible = True

        main = tk.Frame(self.root, bg="#0f0f13")
        main.pack(fill="both", expand=True)

        # Sidebar
        self.sidebar = tk.Frame(main, bg="#1a1a22", width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        back_btn = tk.Button(self.sidebar, text="← BACK", font=("Segoe UI", 12, "bold"),
            bg="#c0392b", fg="white", activebackground="#e74c3c", bd=0, padx=15, pady=8,
            cursor="hand2", relief="flat", command=self.go_back_to_splash)
        back_btn.pack(pady=(15, 5), padx=18, fill="x")

        tk.Label(self.sidebar, text="📌 SAVED CITIES", bg="#1a1a22", fg="#888899", 
                font=("Segoe UI", 10, "bold")).pack(pady=(28, 6), padx=18, anchor="w")
        tk.Frame(self.sidebar, bg="#2e2e3e", height=1).pack(fill="x", padx=18)

        self.city_list = tk.Listbox(self.sidebar, font=("Segoe UI", 13), width=18, height=22,
            bg="#1a1a22", fg="#aaaacc", selectbackground="#3a3a55", selectforeground="white",
            bd=0, highlightthickness=0, activestyle="none", relief="flat")
        self.city_list.pack(pady=10, padx=10, fill="both", expand=True)
        self.city_list.bind("<<ListboxSelect>>", self.open_city)
        
    
        # Create context menu for right-click delete
        self.context_menu = tk.Menu(self.city_list, tearoff=0, bg="#1a1a22", fg="white",
            activebackground="#c0392b", activeforeground="white", font=("Segoe UI", 12))
        self.context_menu.add_command(label="🗑️ Delete City", command=self.delete_selected_city)
        
    
        # Also bind <Control-Button-1> for Mac users who use Ctrl+Click
        self.city_list.bind("<Button-2>", self.show_context_menu)  # Some Mac mouses
        self.city_list.bind("<Button-3>", self.show_context_menu)  # Standard right-click
        self.city_list.bind("<Control-Button-1>", self.show_context_menu)  # Mac Ctrl+Click
        # ===================================================

        tk.Frame(self.sidebar, bg="#2e2e3e", height=1).pack(fill="x", padx=18)
        
        # ========== NO DELETE BUTTON, NO HISTORY BUTTON ==========
        # Only database info label
        tk.Label(self.sidebar, text="💾 Complete Data Saved:\n✓ Cities\n✓ Temperature\n✓ Weather Info\n✓ Search History",
            bg="#1a1a22", fg="#555566", font=("Segoe UI", 8), justify="center").pack(pady=10)
        # ========================================================

        # Right Panel
        self.right_panel = tk.Frame(main, bg="#4facfe")
        self.right_panel.pack(side="right", fill="both", expand=True)

        top_bar = tk.Frame(self.right_panel, bg="#1a3a55", height=60)
        top_bar.pack(fill="x")
        top_bar.pack_propagate(False)

        toggle_btn = tk.Button(top_bar, text="☰", font=("Segoe UI", 16), bg="#e0e0e0", fg="#1a1a22",
            activebackground="#ffffff", bd=0, padx=10, pady=4, cursor="hand2", relief="flat", command=self.toggle_sidebar)
        toggle_btn.place(x=12, y=12)

        self.search_entry = tk.Entry(top_bar, font=("Segoe UI", 13), width=25, bg="#2a5070", fg="white",
            insertbackground="white", relief="flat", bd=6)
        self.search_entry.place(relx=0.5, rely=0.5, anchor="center")
        self.search_entry.bind("<Return>", lambda e: self.search_city())

        search_btn = tk.Button(top_bar, text="🔍 SEARCH", font=("Segoe UI", 11, "bold"),
            bg="#1A237E", fg="white", activebackground="#283593", bd=0, padx=15, pady=5,
            cursor="hand2", relief="flat", command=self.search_city)
        search_btn.place(relx=0.78, rely=0.5, anchor="center")

        self.city_label = tk.Label(self.right_panel, font=("Segoe UI", 32, "bold"), bg="#4facfe", fg="white")
        self.city_label.pack(pady=(30, 4))
        self.datetime_label = tk.Label(self.right_panel, font=("Segoe UI", 11), bg="#4facfe", fg="#ccddee")
        self.datetime_label.pack()
        self.icon = tk.Label(self.right_panel, bg="#4facfe")
        self.icon.pack(pady=(10, 0))
        self.temp = tk.Label(self.right_panel, font=("Segoe UI", 64, "bold"), bg="#4facfe", fg="white")
        self.temp.pack()
        self.condition = tk.Label(self.right_panel, font=("Segoe UI", 20), bg="#4facfe", fg="white")
        self.condition.pack()

        self.stats_frame = tk.Frame(self.right_panel, bg="#4facfe")
        self.stats_frame.pack(pady=14)

        self.humidity_card = self._stat_card(self.stats_frame, "💧 Humidity", "--")
        self.humidity_card.pack(side="left", padx=8)
        self.wind_card = self._stat_card(self.stats_frame, "💨 Wind", "--")
        self.wind_card.pack(side="left", padx=8)
        self.feels_card = self._stat_card(self.stats_frame, "🌡️ Feels Like", "--")
        self.feels_card.pack(side="left", padx=8)

        tk.Frame(self.right_panel, bg="#3a6080", height=1).pack(fill="x", padx=30, pady=(4, 0))
        forecast_title = tk.Label(self.right_panel, text="📅 5 Day Forecast", font=("Segoe UI", 13, "bold"), bg="#4facfe", fg="#ddeeff")
        forecast_title.pack(pady=(10, 4))
        self.forecast = tk.Frame(self.right_panel, bg="#4facfe")
        self.forecast.pack(fill="x", padx=30)

    def _stat_card(self, parent, title, value):
        card = tk.Frame(parent, bg="#3a6080", padx=16, pady=10)
        tk.Label(card, text=title, font=("Segoe UI", 10), bg="#3a6080", fg="#aaccee").pack()
        val_label = tk.Label(card, text=value, font=("Segoe UI", 16, "bold"), bg="#3a6080", fg="white")
        val_label.pack()
        card._val_label = val_label
        return card

    def _update_stat_card(self, card, value, bg):
        card.config(bg=bg)
        for widget in card.winfo_children():
            widget.config(bg=bg)
        card._val_label.config(text=value)

    def search_city(self):
        city = self.search_entry.get().strip()
        if not city:
            messagebox.showwarning("Warning", "Please enter a city name!")
            return
        
        test_url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        try:
            response = requests.get(test_url)
            if response.status_code == 200:
                data = response.json()
                temp = data["main"]["temp"]
                feels_like = data["main"]["feels_like"]
                humidity = data["main"]["humidity"]
                wind = data["wind"]["speed"]
                condition = data["weather"][0]["description"]
                
                self.show_weather(city)
                
                # Save to ALL databases
                self.db.save_city(city)
                self.db.save_weather_data(city, temp, feels_like, humidity, wind, condition)
                self.db.save_search_history(city, temp, feels_like, humidity, wind, condition)
                
                self.load_saved_cities()
                self.search_entry.delete(0, tk.END)
                
                messagebox.showinfo("Saved!", 
                    f"Weather for {city.title()} saved!\n"
                    f"🌡️ Temperature: {temp}°C\n"
                    f"💨 Wind: {wind} km/h\n"
                    f"💧 Humidity: {humidity}%\n"
                    f"📝 Condition: {condition}")
            else:
                messagebox.showerror("Error", f"City '{city}' not found!")
        except Exception as e:
            messagebox.showerror("Error", f"Could not fetch weather data\n{str(e)}")

    def open_city(self, event):
        index = self.city_list.curselection()
        if index:
            city = self.city_list.get(index)
            self.show_weather(city)

    # ========== RIGHT-CLICK CONTEXT MENU FUNCTION (MAC COMPATIBLE) ==========
    def show_context_menu(self, event):
        """Show context menu on right-click (works on Mac with two-finger tap or Ctrl+Click)"""
        # Get the index of the item clicked
        index = self.city_list.nearest(event.y)
        if index:
            # Select the item
            self.city_list.selection_clear(0, tk.END)
            self.city_list.selection_set(index)
            self.city_list.activate(index)
            # Show context menu at mouse position
            self.context_menu.tk_popup(event.x_root, event.y_root)
        return "break"  # Prevents default behavior
    # =====================================================

    # ========== DELETE SELECTED CITY FUNCTION ==========
    def delete_selected_city(self):
        """Delete selected city from listbox and database"""
        index = self.city_list.curselection()
        if index:
            city = self.city_list.get(index)
            # Ask for confirmation
            if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete {city} from saved cities?"):
                # Delete from database
                self.db.delete_city(city)
                # Delete from listbox
                self.city_list.delete(index)
                messagebox.showinfo("Success", f"{city} removed from saved cities!")
        else:
            messagebox.showwarning("Warning", "Please select a city to delete!")
    # =====================================================

    def show_weather(self, city):
        weather_url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"

        try:
            weather = requests.get(weather_url).json()
            temp = weather["main"]["temp"]
            feels_like = weather["main"]["feels_like"]
            humidity = weather["main"]["humidity"]
            wind = weather["wind"]["speed"]
            condition = weather["weather"][0]["description"]

            current_time = weather["dt"]
            sunrise = weather["sys"]["sunrise"]
            sunset = weather["sys"]["sunset"]

            if current_time > sunset or current_time < sunrise:
                bg_color = "#0f2027"
                card_bg = "#1a3a4a"
                sep_color = "#2a4a5a"
            else:
                bg_color = "#2980b9"
                card_bg = "#3a6080"
                sep_color = "#4a7090"

            for w in [self.right_panel, self.city_label, self.temp, self.condition, 
                      self.forecast, self.stats_frame, self.datetime_label, self.icon]:
                w.config(bg=bg_color)

            self._update_stat_card(self.humidity_card, f"{humidity}%", card_bg)
            self._update_stat_card(self.wind_card, f"{wind} km/h", card_bg)
            self._update_stat_card(self.feels_card, f"{feels_like:.1f}°C", card_bg)

            for child in self.right_panel.winfo_children():
                if isinstance(child, tk.Frame) and child.cget("bg") in ("#3a6080", "#4a7090", "#2a4a5a"):
                    child.config(bg=sep_color)

            icon_code = weather["weather"][0]["icon"]
            icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
            img = Image.open(BytesIO(requests.get(icon_url).content))
            img = img.resize((100, 100), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.icon.config(image=photo, bg=bg_color)
            self.icon.image = photo

            self.city_label.config(text=city.title())
            self.temp.config(text=f"{temp:.1f}°C")
            self.condition.config(text=condition.title())

            tz_offset = weather.get("timezone", 0)
            local_epoch = weather["dt"] + tz_offset
            local_dt = datetime.fromtimestamp(local_epoch, tz=timezone.utc).replace(tzinfo=None)
            self.datetime_label.config(text=local_dt.strftime("%A, %d %B %Y  •  %H:%M local time"))

            for w in self.forecast.winfo_children():
                w.destroy()

            forecast_list = requests.get(forecast_url).json()["list"]
            for i in range(0, min(40, len(forecast_list)), 8):
                day = forecast_list[i]
                date = day["dt_txt"].split()[0]
                day_name = datetime.strptime(date, "%Y-%m-%d").strftime("%A")
                t = day["main"]["temp"]
                c = day["weather"][0]["description"].title()

                row = tk.Frame(self.forecast, bg=card_bg, padx=14, pady=6)
                row.pack(fill="x", pady=3)
                tk.Label(row, text=day_name, font=("Segoe UI", 13, "bold"), bg=card_bg, fg="white", width=12, anchor="w").pack(side="left")
                tk.Label(row, text=f"{t:.1f}°C", font=("Segoe UI", 13, "bold"), bg=card_bg, fg="white", width=8).pack(side="left")
                tk.Label(row, text=c, font=("Segoe UI", 12), bg=card_bg, fg="#aaccee").pack(side="left", padx=8)

        except Exception as e:
            messagebox.showerror("Error", f"City not found\n{e}")

    def toggle_sidebar(self):
        if self.sidebar_visible:
            self.sidebar.pack_forget()
            self.sidebar_visible = False
        else:
            self.sidebar.pack(side="left", fill="y", before=self.right_panel)
            self.sidebar_visible = True


root = tk.Tk()
app = WeatherApp(root)
root.mainloop()