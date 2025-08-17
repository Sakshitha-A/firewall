import tkinter as tk
from tkinter import ttk, scrolledtext
import random
from typing import Dict, Tuple
import time
import threading

class FirewallGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Firewall System with Decoy")
        self.root.geometry("1200x700")
        
        # Initialize firewall
        self.firewall = Firewall(self)
        
        # Create main frames
        self.left_frame = ttk.Frame(root, width=600, padding="10")
        self.right_frame = ttk.Frame(root, width=600, padding="10")
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Left panel - Logs
        self.log_label = ttk.Label(self.left_frame, text="Firewall Activity Log", font=('Helvetica', 12, 'bold'))
        self.log_label.pack()
        
        self.log_area = scrolledtext.ScrolledText(
            self.left_frame, 
            wrap=tk.WORD, 
            width=70, 
            height=30,
            font=('Consolas', 10)
        )
        self.log_area.pack(fill=tk.BOTH, expand=True)
        self.log_area.tag_config('allowed', foreground='green')
        self.log_area.tag_config('blocked', foreground='red')
        self.log_area.tag_config('decoy', foreground='blue')
        self.log_area.tag_config('system', foreground='purple')
        
        # Right panel - Port status
        self.status_label = ttk.Label(self.right_frame, text="Port Status", font=('Helvetica', 12, 'bold'))
        self.status_label.pack()
        
        self.status_canvas = tk.Canvas(self.right_frame, bg='white', width=550, height=300)
        self.status_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Visualization area
        self.viz_label = ttk.Label(self.right_frame, text="System Visualization", font=('Helvetica', 12, 'bold'))
        self.viz_label.pack()
        
        self.viz_canvas = tk.Canvas(self.right_frame, bg='white', width=550, height=300)
        self.viz_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Draw initial visualization
        self.draw_system()
        
        # Controls
        self.control_frame = ttk.Frame(self.left_frame)
        self.control_frame.pack(fill=tk.X, pady=10)
        
        self.port_label = ttk.Label(self.control_frame, text="Port:")
        self.port_label.grid(row=0, column=0, padx=5)
        
        self.port_entry = ttk.Entry(self.control_frame, width=10)
        self.port_entry.grid(row=0, column=1, padx=5)
        self.port_entry.insert(0, "80")
        
        self.data_label = ttk.Label(self.control_frame, text="Data:")
        self.data_label.grid(row=0, column=2, padx=5)
        
        self.data_entry = ttk.Entry(self.control_frame, width=30)
        self.data_entry.grid(row=0, column=3, padx=5)
        self.data_entry.insert(0, "Normal traffic")
        
        self.send_btn = ttk.Button(self.control_frame, text="Send Packet", command=self.send_packet)
        self.send_btn.grid(row=0, column=4, padx=5)
        
        self.auto_btn = ttk.Button(self.control_frame, text="Auto Test", command=self.start_auto_test)
        self.auto_btn.grid(row=0, column=5, padx=5)
        
        self.stop_btn = ttk.Button(self.control_frame, text="Stop Test", command=self.stop_auto_test)
        self.stop_btn.grid(row=0, column=6, padx=5)
        self.stop_btn.state(['disabled'])
        
        # Auto test control
        self.auto_test_running = False
        
        # Update initial status
        self.update_status()
    
    def log(self, message, tag=None):
        timestamp = time.strftime("%H:%M:%S")
        log_msg = f"[{timestamp}] {message}\n"
        self.log_area.insert(tk.END, log_msg, tag)
        self.log_area.see(tk.END)
        self.root.update()
    
    def draw_system(self):
        self.viz_canvas.delete("all")
        
        # Draw components
        self.viz_canvas.create_rectangle(50, 100, 150, 200, fill="lightgray", outline="black", tags="internet")
        self.viz_canvas.create_text(100, 150, text="Internet", tags="internet_text")
        
        self.viz_canvas.create_rectangle(250, 50, 350, 150, fill="lightblue", outline="black", tags="firewall")
        self.viz_canvas.create_text(300, 100, text="Firewall", tags="firewall_text")
        
        self.viz_canvas.create_rectangle(250, 200, 350, 300, fill="pink", outline="black", tags="decoy")
        self.viz_canvas.create_text(300, 250, text="Decoy\nSystem", tags="decoy_text")
        
        self.viz_canvas.create_rectangle(450, 100, 550, 200, fill="lightgreen", outline="black", tags="main_system")
        self.viz_canvas.create_text(500, 150, text="Main\nSystem", tags="main_text")
        
        # Draw arrows (invisible until needed)
        self.viz_canvas.create_line(150, 150, 250, 100, arrow=tk.LAST, state="hidden", tags="to_firewall")
        self.viz_canvas.create_line(300, 150, 300, 200, arrow=tk.LAST, state="hidden", tags="to_decoy")
        self.viz_canvas.create_line(350, 100, 450, 150, arrow=tk.LAST, state="hidden", tags="to_system")
        self.viz_canvas.create_line(300, 200, 300, 150, arrow=tk.LAST, state="hidden", tags="decoy_to_firewall")
    
    def animate_packet(self, path, callback=None):
        steps = 20
        line = self.viz_canvas.find_withtag(path)
        
        if not line:
            return
            
        coords = self.viz_canvas.coords(line)
        x1, y1, x2, y2 = coords
        
        dx = (x2 - x1) / steps
        dy = (y2 - y1) / steps
        
        self.viz_canvas.itemconfig(line, state="normal")
        
        for i in range(steps + 1):
            packet_x = x1 + dx * i
            packet_y = y1 + dy * i
            
            # Remove previous packet if exists
            self.viz_canvas.delete("packet")
            
            # Draw new packet position
            self.viz_canvas.create_oval(
                packet_x - 5, packet_y - 5,
                packet_x + 5, packet_y + 5,
                fill="red", tags="packet"
            )
            
            self.root.update()
            time.sleep(0.05)
        
        self.viz_canvas.delete("packet")
        self.viz_canvas.itemconfig(line, state="hidden")
        
        if callback:
            callback()
    
    def update_status(self):
        self.status_canvas.delete("all")
        
        # Draw title
        self.status_canvas.create_text(275, 20, text="PORT STATUS", font=('Helvetica', 12, 'bold'))
        
        # Draw legend
        self.status_canvas.create_rectangle(50, 40, 70, 60, fill="green")
        self.status_canvas.create_text(150, 50, text="Allowed", anchor=tk.W)
        
        self.status_canvas.create_rectangle(50, 70, 70, 90, fill="red")
        self.status_canvas.create_text(150, 80, text="Blocked", anchor=tk.W)
        
        self.status_canvas.create_rectangle(50, 100, 70, 120, fill="yellow")
        self.status_canvas.create_text(150, 110, text="Pending", anchor=tk.W)
        
        # Draw ports
        y_pos = 150
        for port, allowed in sorted(self.firewall.allowed_ports.items()):
            color = "green" if allowed else "red"
            self.status_canvas.create_rectangle(50, y_pos - 10, 70, y_pos + 10, fill=color)
            self.status_canvas.create_text(150, y_pos, text=f"Port {port}", anchor=tk.W)
            y_pos += 30
        
        # Draw pending ports
        for port, result in self.firewall.pending_ports.items():
            color = "yellow"
            self.status_canvas.create_rectangle(50, y_pos - 10, 70, y_pos + 10, fill=color)
            self.status_canvas.create_text(150, y_pos, text=f"Port {port} (pending)", anchor=tk.W)
            y_pos += 30
    
    def send_packet(self):
        try:
            port = int(self.port_entry.get())
            data = self.data_entry.get()
            
            self.log(f"Incoming packet on port {port} with data: '{data}'", 'system')
            
            # Animate packet coming to firewall
            self.animate_packet("to_firewall", lambda: self.process_packet(port, data))
            
        except ValueError:
            self.log("Invalid port number - must be integer", 'blocked')
    
    def process_packet(self, port, data):
        allowed, message = self.firewall.check_packet(port, data)
        
        if allowed:
            self.log(f"ALLOWED: {message}", 'allowed')
            self.animate_packet("to_system")
        else:
            self.log(f"BLOCKED: {message}", 'blocked')
        
        self.update_status()
    
    def start_auto_test(self):
        self.auto_test_running = True
        self.auto_btn.state(['disabled'])
        self.stop_btn.state(['!disabled'])
        
        test_thread = threading.Thread(target=self.run_auto_test, daemon=True)
        test_thread.start()
    
    def stop_auto_test(self):
        self.auto_test_running = False
        self.auto_btn.state(['!disabled'])
        self.stop_btn.state(['disabled'])
    
    def run_auto_test(self):
        test_cases = [
            (80, "HTTP request"),
            (443, "HTTPS secure data"),
            (22, "SSH login attempt"),
            (22, "SSH login attempt"),
            (1234, "Random traffic"),
            (1234, "Random traffic"),
            (3389, "RDP connection"),
            (22, "SSH login attempt"),
            (8080, "Web app traffic"),
            (21, "FTP transfer"),
            (3306, "MySQL connection")
        ]
        
        for port, data in test_cases:
            if not self.auto_test_running:
                break
                
            self.port_entry.delete(0, tk.END)
            self.port_entry.insert(0, str(port))
            
            self.data_entry.delete(0, tk.END)
            self.data_entry.insert(0, data)
            
            self.send_packet()
            time.sleep(2)
        
        self.stop_auto_test()

class Firewall:
    def __init__(self, gui):
        self.gui = gui
        self.allowed_ports = {
            80: True,    # HTTP
            443: True,   # HTTPS
            22: False,   # SSH (initially blocked)
            3389: False  # RDP (initially blocked)
        }
        self.pending_ports = {}
    
    def check_packet(self, port, packet_data):
        # Check if port is explicitly allowed
        if self.allowed_ports.get(port, False):
            return True, "Packet allowed - port is whitelisted"
        
        # Check if port is currently being evaluated
        if port in self.pending_ports:
            if self.pending_ports[port]:
                # Decoy approved this port, update rules
                self.allowed_ports[port] = True
                del self.pending_ports[port]
                self.gui.log(f"Updating firewall rules - port {port} now allowed", 'system')
                return True, "Packet allowed - decoy approved this port"
            else:
                # Decoy rejected this port
                del self.pending_ports[port]
                return False, "Packet blocked - decoy identified threat"
        
        # If port not allowed, send to decoy
        self.gui.log(f"Sending packet on port {port} to decoy system...", 'decoy')
        self.gui.animate_packet("to_decoy")
        
        decoy_result = self.send_to_decoy(port, packet_data)
        self.pending_ports[port] = decoy_result
        
        self.gui.animate_packet("decoy_to_firewall")
        
        if decoy_result:
            return True, "Packet allowed after decoy verification"
        else:
            return False, "Packet blocked - decoy identified threat"
    
    def send_to_decoy(self, port, packet_data):
        self.gui.log(f"[Decoy] Analyzing packet on port {port}...", 'decoy')
        
        # Simulate analysis time
        time.sleep(1)
        
        # Check for malicious content
        if "malicious" in packet_data.lower():
            self.gui.log("[Decoy] MALICIOUS CONTENT DETECTED!", 'blocked')
            return False
        
        # Special case for SSH
        if port == 22 and "SSH" in packet_data:
            self.gui.log("[Decoy] Legitimate SSH traffic detected", 'allowed')
            return True
            
        # For other cases, random approval (just for simulation)
        result = random.random() > 0.5
        self.gui.log(f"[Decoy] {'Approving' if result else 'Blocking'} port {port}", 
                    'allowed' if result else 'blocked')
        return result

if __name__ == "__main__":
    root = tk.Tk()
    app = FirewallGUI(root)
    root.mainloop()