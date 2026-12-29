import customtkinter as ctk
import serial
import numpy as np
from scipy import signal
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import threading
import time
import os

# ==========================================
# 1. SYSTEM & HARDWARE CONFIG
# ==========================================
COM_PORT = 'COM5'  
BAUD_RATE = 9600
FS = 200
DATA_POINTS = 1000

# ==========================================
# 2. FILE SYSTEM ARCHITECTURE (THE VAULT)
# ==========================================
# Define the path to the Desktop
DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop")
VAULT_PATH = os.path.join(DESKTOP_PATH, "AEGIS_SECURE_VAULT")
SYSTEM_DATA_PATH = os.path.join(VAULT_PATH, "System_Data")

# Automatically build the secure folder structure if it doesn't exist
if not os.path.exists(VAULT_PATH):
    os.makedirs(VAULT_PATH)
if not os.path.exists(SYSTEM_DATA_PATH):
    os.makedirs(SYSTEM_DATA_PATH)

# The exact location where your Master Key will be saved
MASTER_KEY_FILE = os.path.join(SYSTEM_DATA_PATH, "Main_Person.npy")

# ==========================================
# 3. UI STYLING
# ==========================================
ctk.set_appearance_mode("Dark")
BG_COLOR = "#0a0a0a"       
NEON_CYAN = "#00ffcc"      
NEON_GREEN = "#39ff14"     
NEON_RED = "#ff0033"

class MasterEnrollmentApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("A.E.G.I.S. - MASTER KEY GENERATOR")
        self.geometry("800x650")
        self.configure(fg_color=BG_COLOR)
        
        # --- UI LAYOUT ---
        self.header = ctk.CTkLabel(self, text="ADMIN ENROLLMENT PROTOCOL", font=("Courier New", 28, "bold"), text_color=NEON_CYAN)
        self.header.pack(pady=20)

        self.warning_label = ctk.CTkLabel(self, text="WARNING: THIS WILL OVERWRITE ANY EXISTING MASTER KEY", font=("Courier New", 12), text_color=NEON_RED)
        self.warning_label.pack(pady=(0, 10))

        # Graph Area
        self.fig, self.ax = plt.subplots(figsize=(7, 3), dpi=100)
        self.fig.patch.set_facecolor(BG_COLOR)
        self.ax.set_facecolor('#111111')
        self.ax.tick_params(colors=NEON_CYAN, labelsize=8)
        self.ax.spines['bottom'].set_color(NEON_CYAN)
        self.ax.spines['left'].set_color(NEON_CYAN)
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.grid(color=NEON_CYAN, linestyle=':', linewidth=0.5, alpha=0.3) 
        
        self.line, = self.ax.plot([], [], color=NEON_CYAN, linewidth=1.5)
        self.ax.set_xlim(0, DATA_POINTS)
        self.ax.set_ylim(-500, 500)
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(pady=5)

        # Status HUD
        self.status_box = ctk.CTkFrame(self, fg_color="#1a1a1a", border_width=2, border_color=NEON_CYAN)
        self.status_box.pack(pady=15, padx=20, fill="x")
        
        self.status_label = ctk.CTkLabel(self.status_box, text="SYSTEM READY. GRIP SENSORS FIRMLY.", font=("Courier New", 18, "bold"), text_color="white")
        self.status_label.pack(pady=15)
        
        self.progress = ctk.CTkProgressBar(self, width=500, progress_color=NEON_CYAN, fg_color="#222222")
        self.progress.pack(pady=10)
        self.progress.set(0)

        # The Single Action Button
        self.btn_enroll = ctk.CTkButton(self, text="GENERATE MASTER KEY", font=("Courier New", 18, "bold"), 
                                        fg_color=NEON_CYAN, hover_color="#00cca3", text_color="black", 
                                        width=300, height=50, command=self.start_enrollment)
        self.btn_enroll.pack(pady=20)

    # ==========================================
    # 4. HARDWARE COMMUNICATION
    # ==========================================
    def read_arduino(self):
        try:
            self.status_label.configure(text="ESTABLISHING SENSOR LINK...", text_color=NEON_CYAN)
            ard = serial.Serial(COM_PORT, BAUD_RATE)
            time.sleep(2)
            ard.reset_input_buffer()
            
            raw_data = np.zeros(DATA_POINTS)
            self.status_label.configure(text="ACQUIRING ADMIN BIO-SIGNATURE...", text_color="yellow")
            
            for i in range(DATA_POINTS):
                line = ard.readline().decode('utf-8', errors='ignore').strip()
                try:
                    raw_data[i] = float(line)
                except ValueError:
                    raw_data[i] = 0
                
                if i % 20 == 0:
                    self.progress.set(i / DATA_POINTS)
                    self.update_idletasks()
            
            ard.close()
            self.progress.set(1)
            self.status_label.configure(text="ENCRYPTING FILE...", text_color="white")
            self.after(500, lambda: self.process_and_save(raw_data))
            
        except Exception as e:
            self.status_label.configure(text="HARDWARE ERROR. CHECK COM PORT.", text_color=NEON_RED)
            self.btn_enroll.configure(state="normal")
            self.progress.set(0)

    # ==========================================
    # 5. DSP & SECURE STORAGE
    # ==========================================
    def process_and_save(self, raw_data):
        # Butterworth Filter
        nyq = 0.5 * FS
        b, a = signal.butter(2, [0.5 / nyq, 40 / nyq], btype='band')
        clean_data = signal.filtfilt(b, a, raw_data)

        # Display the perfect wave
        self.line.set_ydata(clean_data)
        self.line.set_xdata(range(DATA_POINTS))
        self.ax.set_ylim(min(clean_data)-50, max(clean_data)+50)
        self.line.set_color(NEON_GREEN)
        self.canvas.draw()

        # Save to the hidden System_Data folder
        np.save(MASTER_KEY_FILE, clean_data)
        
        self.status_box.configure(border_color=NEON_GREEN)
        self.status_label.configure(text=f"MASTER KEY SECURED IN SYSTEM_DATA FOLDER", text_color=NEON_GREEN)
        self.btn_enroll.configure(state="normal", text="KEY GENERATED SUCCESSFULLY")

    def start_enrollment(self):
        self.btn_enroll.configure(state="disabled", text="SCANNING...")
        self.line.set_color(NEON_CYAN)
        threading.Thread(target=self.read_arduino, daemon=True).start()

if __name__ == "__main__":
    app = MasterEnrollmentApp()
    app.mainloop()
