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

# ==========================================
# 1. SYSTEM CONFIG & PATHS
# ==========================================
COM_PORT = 'COM5'  
BAUD_RATE = 9600
FS = 200
DATA_POINTS = 1000

# UPGRADED SECURITY THRESHOLD: 80% Match Required
THRESHOLD = 0.80 

DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop")
VAULT_PATH = os.path.join(DESKTOP_PATH, "AEGIS_SECURE_VAULT")
SYSTEM_DATA_PATH = os.path.join(VAULT_PATH, "System_Data")
MASTER_KEY_FILE = os.path.join(SYSTEM_DATA_PATH, "Main_Person.npy")

# ==========================================
# 2. UI STYLING
# ==========================================
ctk.set_appearance_mode("Dark")
BG_COLOR = "#0a0a0a"       
NEON_CYAN = "#00ffcc"      
NEON_GREEN = "#39ff14"     
NEON_RED = "#ff0033"
NEON_ORANGE = "#ffaa00"

class ManagerEnrollmentApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("A.E.G.I.S. - HR TERMINAL")
        self.geometry("850x750")
        self.configure(fg_color=BG_COLOR)
        
        self.header = ctk.CTkLabel(self, text="MANAGER ENROLLMENT SUBSYSTEM", font=("Courier New", 26, "bold"), text_color=NEON_ORANGE)
        self.header.pack(pady=20)

        # Graph Area
        self.fig, self.ax = plt.subplots(figsize=(7, 3), dpi=100)
        self.fig.patch.set_facecolor(BG_COLOR)
        self.ax.set_facecolor('#111111')
        self.ax.tick_params(colors=NEON_ORANGE, labelsize=8)
        self.ax.spines['bottom'].set_color(NEON_ORANGE)
        self.ax.spines['left'].set_color(NEON_ORANGE)
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.grid(color=NEON_ORANGE, linestyle=':', linewidth=0.5, alpha=0.3) 
        
        self.line, = self.ax.plot([], [], color=NEON_ORANGE, linewidth=1.5)
        self.ax.set_xlim(0, DATA_POINTS)
        self.ax.set_ylim(-500, 500)
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(pady=5)

        # Status HUD
        self.status_box = ctk.CTkFrame(self, fg_color="#1a1a1a", border_width=2, border_color=NEON_ORANGE)
        self.status_box.pack(pady=15, padx=20, fill="x")
        
        self.status_label = ctk.CTkLabel(self.status_box, text="LOCKED. ADMIN VERIFICATION REQUIRED.", font=("Courier New", 18, "bold"), text_color="white")
        self.status_label.pack(pady=15)
        
        self.progress = ctk.CTkProgressBar(self, width=500, progress_color=NEON_ORANGE, fg_color="#222222")
        self.progress.pack(pady=10)
        self.progress.set(0)

        # --- PHASE 1: ADMIN VERIFICATION ---
        self.admin_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.admin_frame.pack(pady=10)
        
        self.btn_auth = ctk.CTkButton(self.admin_frame, text="STEP 1: VERIFY ADMIN IDENTITY", font=("Courier New", 16, "bold"), 
                                      fg_color=NEON_RED, hover_color="#cc0000", text_color="white", width=300, height=45,
                                      command=lambda: self.start_scan("auth"))
        self.btn_auth.pack()

        # --- PHASE 2: MANAGER CREATION ---
        self.enroll_frame = ctk.CTkFrame(self, fg_color="transparent")
        
        self.name_entry = ctk.CTkEntry(self.enroll_frame, placeholder_text="Enter Manager Name (e.g., Suresh)", width=300, font=("Courier New", 14))
        self.name_entry.pack(pady=10)

        self.btn_enroll = ctk.CTkButton(self.enroll_frame, text="STEP 2: SCAN & SAVE NEW MANAGER", font=("Courier New", 16, "bold"), 
                                        fg_color=NEON_GREEN, hover_color="#2db30e", text_color="black", width=300, height=45,
                                        command=lambda: self.start_scan("enroll"))
        self.btn_enroll.pack()

    # ==========================================
    # 3. HARDWARE & LOGIC
    # ==========================================
    def start_scan(self, mode):
        if mode == "auth":
            self.btn_auth.configure(state="disabled")
            self.line.set_color(NEON_ORANGE)
        else:
            if not self.name_entry.get():
                self.status_label.configure(text="ERROR: PLEASE ENTER A NAME FIRST", text_color=NEON_RED)
                return
            self.btn_enroll.configure(state="disabled")
            self.line.set_color(NEON_CYAN)
            
        threading.Thread(target=self.read_arduino, args=(mode,), daemon=True).start()

    def read_arduino(self, mode):
        try:
            self.status_label.configure(text="ACQUIRING BIO-SIGNATURE...", text_color="yellow")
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
            self.status_label.configure(text="PROCESSING...", text_color="white")
            self.after(500, lambda: self.process_signal(raw_data, mode))
            
        except Exception as e:
            self.status_label.configure(text="HARDWARE ERROR. CHECK COM PORT.", text_color=NEON_RED)
            self.btn_auth.configure(state="normal")
            self.btn_enroll.configure(state="normal")

    def process_signal(self, raw_data, mode):
        nyq = 0.5 * FS
        b, a = signal.butter(2, [0.5 / nyq, 40 / nyq], btype='band')
        clean_data = signal.filtfilt(b, a, raw_data)

        self.line.set_ydata(clean_data)
        self.line.set_xdata(range(DATA_POINTS))
        self.ax.set_ylim(min(clean_data)-50, max(clean_data)+50)
        self.canvas.draw()

        if mode == "auth":
            if not os.path.exists(MASTER_KEY_FILE):
                self.status_label.configure(text="ERROR: NO MASTER KEY FOUND IN VAULT.", text_color=NEON_RED)
                self.btn_auth.configure(state="normal")
                return

            master_template = np.load(MASTER_KEY_FILE)
            
            # --- THE BULLETPROOF FIX ---
            c_flat = np.ravel(clean_data)
            m_flat = np.ravel(master_template)
            
            # Calculate matrix
            correlation_matrix = np.corrcoef(c_flat, m_flat)
            
            # PULL EXACTLY TO PREVENT THE ERROR
            score = float(correlation_matrix[0,1])
            # ---------------------------
            
            # Log the score to the terminal so you can see the math working!
            print(f"Match Score calculated: {score*100:.2f}%")
            
            if score >= THRESHOLD:
                self.line.set_color(NEON_GREEN)
                self.canvas.draw()
                self.status_box.configure(border_color=NEON_GREEN)
                self.status_label.configure(text="ADMIN VERIFIED. HR SYSTEM UNLOCKED.", text_color=NEON_GREEN)
                
                self.admin_frame.pack_forget()
                self.enroll_frame.pack(pady=20)
            else:
                self.line.set_color(NEON_RED)
                self.canvas.draw()
                self.status_label.configure(text="ACCESS DENIED: NOT THE MAIN PERSON.", text_color=NEON_RED)
                winsound.Beep(1000, 500)
                self.btn_auth.configure(state="normal")

        elif mode == "enroll":
            manager_name = self.name_entry.get().strip().replace(" ", "_")
            new_file_path = os.path.join(SYSTEM_DATA_PATH, f"Manager_{manager_name}.npy")
            
            np.save(new_file_path, np.ravel(clean_data))
            
            self.line.set_color(NEON_GREEN)
            self.canvas.draw()
            self.status_label.configure(text=f"SUCCESS: MANAGER {manager_name.upper()} ADDED.", text_color=NEON_GREEN)
            
            self.after(3000, self.reset_ui)

    def reset_ui(self):
        self.enroll_frame.pack_forget()
        self.admin_frame.pack(pady=10)
        self.btn_auth.configure(state="normal")
        self.name_entry.delete(0, 'end')
        self.status_box.configure(border_color=NEON_ORANGE)
        self.status_label.configure(text="LOCKED. ADMIN VERIFICATION REQUIRED.", text_color="white")
        self.progress.set(0)
        self.line.set_ydata(np.zeros(DATA_POINTS))
        self.line.set_color(NEON_ORANGE)
        self.canvas.draw()

if __name__ == "__main__":
    app = ManagerEnrollmentApp()
    app.mainloop()
