import customtkinter as ctk
import serial
import numpy as np
from scipy import signal
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import threading
import time
import os
import winsound
import csv
from datetime import datetime

# ==========================================
# 1. SYSTEM CONFIG & PATHS
# ==========================================
COM_PORT = 'COM5'  
BAUD_RATE = 9600
FS = 200
DATA_POINTS = 1000
THRESHOLD = 0.80  # 80% Match Required

DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop")
VAULT_PATH = os.path.join(DESKTOP_PATH, "AEGIS_SECURE_VAULT")
SYSTEM_DATA_PATH = os.path.join(VAULT_PATH, "System_Data")

# ==========================================
# 2. UI STYLING
# ==========================================
ctk.set_appearance_mode("Dark")
BG_COLOR = "#050505"       
NEON_CYAN = "#00ffcc"      
NEON_GREEN = "#39ff14"     
NEON_RED = "#ff0033"
TEXT_COLOR = "#ffffff"

class AegisMainOS(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("A.E.G.I.S. - PUBLIC SECURITY TERMINAL")
        self.geometry("900x700")
        self.configure(fg_color=BG_COLOR)
        
        self.header = ctk.CTkLabel(self, text="A.E.G.I.S. SECURE VAULT", font=("Courier New", 32, "bold"), text_color=NEON_CYAN)
        self.header.pack(pady=(30, 10))

        self.sub_header = ctk.CTkLabel(self, text="BIOMETRIC ACCESS TERMINAL", font=("Courier New", 14), text_color="gray")
        self.sub_header.pack(pady=(0, 20))

        # Graph Area
        self.fig, self.ax = plt.subplots(figsize=(8, 3.5), dpi=100)
        self.fig.patch.set_facecolor(BG_COLOR)
        self.ax.set_facecolor('#0a0a0a')
        self.ax.tick_params(colors=NEON_CYAN, labelsize=8)
        self.ax.spines['bottom'].set_color(NEON_CYAN)
        self.ax.spines['left'].set_color(NEON_CYAN)
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.grid(color=NEON_CYAN, linestyle=':', linewidth=0.5, alpha=0.2) 
        
        self.line, = self.ax.plot([], [], color=NEON_CYAN, linewidth=1.5)
        self.ax.set_xlim(0, DATA_POINTS)
        self.ax.set_ylim(-500, 500)
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(pady=10)

        # Status HUD
        self.status_box = ctk.CTkFrame(self, fg_color="#111111", border_width=2, border_color=NEON_CYAN, width=600, height=80)
        self.status_box.pack(pady=20)
        self.status_box.pack_propagate(False) 
        
        self.status_label = ctk.CTkLabel(self.status_box, text="SYSTEM LOCKED. AWAITING SCAN.", font=("Courier New", 20, "bold"), text_color=TEXT_COLOR)
        self.status_label.place(relx=0.5, rely=0.5, anchor="center")
        
        self.progress = ctk.CTkProgressBar(self, width=600, progress_color=NEON_CYAN, fg_color="#222222")
        self.progress.pack(pady=10)
        self.progress.set(0)

        self.btn_scan = ctk.CTkButton(self, text="INITIATE LIVE SCAN", font=("Courier New", 20, "bold"), 
                                      fg_color=NEON_CYAN, hover_color="#00cca3", text_color="black", width=400, height=60,
                                      command=self.start_scan)
        self.btn_scan.pack(pady=20)

    # ==========================================
    # 3. BACKGROUND AUDIT LOGGING (EXCEL/CSV)
    # ==========================================
    def log_access(self, user_name, score, status):
        log_file = os.path.join(SYSTEM_DATA_PATH, "Access_Logs.csv")
        file_exists = os.path.isfile(log_file)
        
        try:
            with open(log_file, mode='a', newline='') as file:
                writer = csv.writer(file)
                # Create headers if the file is brand new
                if not file_exists:
                    writer.writerow(["Date", "Time", "User", "Match Percentage", "Status"])
                
                now = datetime.now()
                date_str = now.strftime("%Y-%m-%d")
                time_str = now.strftime("%I:%M:%S %p")
                
                writer.writerow([date_str, time_str, user_name, f"{score*100:.2f}%", status])
        except Exception as e:
            print("Audit Log Error: Could not write to log file.")

    # ==========================================
    # 4. HARDWARE COMMUNICATION
    # ==========================================
    def start_scan(self):
        self.btn_scan.configure(state="disabled")
        self.line.set_color(NEON_CYAN)
        self.status_box.configure(border_color=NEON_CYAN)
        threading.Thread(target=self.read_arduino, daemon=True).start()

    def read_arduino(self):
        try:
            self.status_label.configure(text="ACQUIRING LIVE BIO-SIGNATURE...", text_color="yellow")
            ard = serial.Serial(COM_PORT, BAUD_RATE)
            time.sleep(2)
            ard.reset_input_buffer()
            
            raw_data = np.zeros(DATA_POINTS)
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
            self.status_label.configure(text="QUERYING DATABASE...", text_color="white")
            self.after(500, lambda: self.process_and_match(raw_data))
            
        except Exception as e:
            self.status_label.configure(text="HARDWARE ERROR. CHECK SENSORS.", text_color=NEON_RED)
            self.btn_scan.configure(state="normal")

    # ==========================================
    # 5. DSP & MATCHING LOGIC
    # ==========================================
    def process_and_match(self, raw_data):
        # Filter the live signal
        nyq = 0.5 * FS
        b, a = signal.butter(2, [0.5 / nyq, 40 / nyq], btype='band')
        live_clean_data = signal.filtfilt(b, a, raw_data)

        self.line.set_ydata(live_clean_data)
        self.line.set_xdata(range(DATA_POINTS))
        self.ax.set_ylim(min(live_clean_data)-50, max(live_clean_data)+50)
        self.canvas.draw()

        # The "Flatline Ghost" Fix (Liveness Detection)
        if np.std(live_clean_data) < 5.0:
            self.line.set_color(NEON_RED)
            self.canvas.draw()
            self.status_box.configure(border_color=NEON_RED)
            self.status_label.configure(text="ERROR: NO PULSE DETECTED. GRIP SENSORS.", text_color=NEON_RED)
            winsound.Beep(800, 600)
            self.log_access("UNKNOWN", 0.0, "DENIED (NO PULSE)")
            self.after(3000, self.reset_ui)
            return

        if not os.path.exists(SYSTEM_DATA_PATH) or len(os.listdir(SYSTEM_DATA_PATH)) == 0:
            self.status_label.configure(text="ERROR: DATABASE EMPTY.", text_color=NEON_RED)
            self.btn_scan.configure(state="normal")
            return

        best_match_name = "UNKNOWN"
        highest_score = 0.0

        c_flat = np.ravel(live_clean_data)
        
        # Loop through database
        for file_name in os.listdir(SYSTEM_DATA_PATH):
            if file_name.endswith(".npy"):
                file_path = os.path.join(SYSTEM_DATA_PATH, file_name)
                saved_template = np.load(file_path)
                t_flat = np.ravel(saved_template)
                
                # The mathematically flawless matrix correlation
                matrix = np.corrcoef(c_flat, t_flat)
                score = float(matrix[0,1])
                
                if np.isnan(score):
                    score = 0.0
                
                if score > highest_score:
                    highest_score = score
                    best_match_name = file_name.replace(".npy", "")

        display_name = best_match_name.replace("_", " ").upper()

        # Final Verdict
        if highest_score >= THRESHOLD:
            self.line.set_color(NEON_GREEN)
            self.canvas.draw()
            self.status_box.configure(border_color=NEON_GREEN)
            self.status_label.configure(text=f"ACCESS GRANTED: {display_name}", text_color=NEON_GREEN)
            
            winsound.Beep(1500, 200)
            winsound.Beep(2000, 300)
            
            # Record the successful entry in the hidden Excel log
            self.log_access(display_name, highest_score, "GRANTED")
            
            try:
                os.startfile(VAULT_PATH)
            except Exception as e:
                print("Could not open folder.")
                
            self.after(5000, self.reset_ui) 
            
        else:
            self.line.set_color(NEON_RED)
            self.canvas.draw()
            self.status_box.configure(border_color=NEON_RED)
            self.status_label.configure(text=f"ACCESS DENIED. MATCH FAILED ({highest_score*100:.1f}%)", text_color=NEON_RED)
            winsound.Beep(800, 600)
            
            # Record the failed intrusion attempt in the hidden Excel log
            self.log_access("INTRUDER", highest_score, "DENIED")
            
            self.after(4000, self.reset_ui)

    def reset_ui(self):
        self.btn_scan.configure(state="normal")
        self.status_box.configure(border_color=NEON_CYAN)
        self.status_label.configure(text="SYSTEM LOCKED. AWAITING SCAN.", text_color=TEXT_COLOR)
        self.progress.set(0)
        self.line.set_ydata(np.zeros(DATA_POINTS))
        self.line.set_color(NEON_CYAN)
        self.canvas.draw()

if __name__ == "__main__":
    app = AegisMainOS()
    app.mainloop()
