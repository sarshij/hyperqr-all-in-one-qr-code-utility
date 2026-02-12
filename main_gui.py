"""
QR Code Scanner - Modern GUI Application
A stunning QR code scanner for Windows with WiFi connection support and gallery scanning
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import cv2
from PIL import Image, ImageTk
import threading
import queue
from datetime import datetime

from qr_scanner import QRScanner
from wifi_handler import WiFiHandler
from utils import (
    QRTypeDetector, DataValidator, ClipboardManager,
    FileManager, SystemUtils, format_timestamp, truncate_text
)


class ModernButton(tk.Canvas):
    """Custom modern button with gradient and hover effects"""
    
    def __init__(self, parent, text, command, bg_color="#4A90E2", hover_color="#357ABD", 
                 text_color="white", width=120, height=40, **kwargs):
        super().__init__(parent, width=width, height=height, highlightthickness=0, **kwargs)
        
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.text = text
        self.width = width
        self.height = height
        
        self.draw_button()
        
        # Bind events
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
    
    def draw_button(self, hover=False):
        """Draw the button"""
        self.delete("all")
        color = self.hover_color if hover else self.bg_color
        
        # Draw rounded rectangle
        self.create_rounded_rectangle(2, 2, self.width-2, self.height-2, radius=8, fill=color, outline="")
        
        # Draw text
        self.create_text(self.width//2, self.height//2, text=self.text, 
                        fill=self.text_color, font=("Segoe UI", 10, "bold"))
    
    def create_rounded_rectangle(self, x1, y1, x2, y2, radius=25, **kwargs):
        """Create a rounded rectangle"""
        points = [x1+radius, y1,
                 x1+radius, y1,
                 x2-radius, y1,
                 x2-radius, y1,
                 x2, y1,
                 x2, y1+radius,
                 x2, y1+radius,
                 x2, y2-radius,
                 x2, y2-radius,
                 x2, y2,
                 x2-radius, y2,
                 x2-radius, y2,
                 x1+radius, y2,
                 x1+radius, y2,
                 x1, y2,
                 x1, y2-radius,
                 x1, y2-radius,
                 x1, y1+radius,
                 x1, y1+radius,
                 x1, y1]
        
        return self.create_polygon(points, smooth=True, **kwargs)
    
    def on_enter(self, event):
        """Mouse hover"""
        self.draw_button(hover=True)
        self.config(cursor="hand2")
    
    def on_leave(self, event):
        """Mouse leave"""
        self.draw_button(hover=False)
        self.config(cursor="")
    
    def on_click(self, event):
        """Button click"""
        if self.command:
            self.command()


class QRScannerGUI:
    """Modern GUI application for QR code scanner"""
    
    def __init__(self, root):
        """Initialize the GUI"""
        self.root = root
        self.root.title("QR Code Scanner Pro - Windows")
        self.root.geometry("1200x750")
        self.root.resizable(True, True)
        
        # Modern color scheme
        self.colors = {
            'primary': '#4A90E2',
            'primary_dark': '#357ABD',
            'secondary': '#50C878',
            'accent': '#FF6B6B',
            'bg_dark': '#1E1E2E',
            'bg_medium': '#2A2A3E',
            'bg_light': '#F5F7FA',
            'card_bg': '#FFFFFF',
            'text_dark': '#2C3E50',
            'text_light': '#ECF0F1',
            'border': '#E1E8ED',
            'success': '#27AE60',
            'warning': '#F39C12',
            'danger': '#E74C3C'
        }
        
        # Configure root background
        self.root.configure(bg=self.colors['bg_light'])
        
        # Scanner instance
        self.scanner = None
        self.current_camera = 0
        self.is_scanning = False
        self.scan_thread = None
        self.frame_queue = queue.Queue(maxsize=2)
        
        # Current scan data
        self.current_data = None
        self.current_type = None
        
        # Setup modern UI
        self.setup_modern_ui()
        self.load_history()
        
        # Start camera on launch
        self.auto_start_camera()
    
    def setup_modern_ui(self):
        """Setup the modern user interface"""
        # Main container with padding
        main_container = tk.Frame(self.root, bg=self.colors['bg_light'])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header
        self.create_header(main_container)
        
        # Content area
        content_frame = tk.Frame(main_container, bg=self.colors['bg_light'])
        content_frame.pack(fill=tk.BOTH, expand=True, pady=(20, 0))
        
        # Left panel - Camera section
        left_panel = self.create_card(content_frame)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        self.setup_camera_section(left_panel)
        
        # Right panel - Results and History
        right_panel = tk.Frame(content_frame, bg=self.colors['bg_light'])
        right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Results card
        results_card = self.create_card(right_panel)
        results_card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        self.setup_results_section(results_card)
        
        # History card
        history_card = self.create_card(right_panel)
        history_card.pack(fill=tk.BOTH, expand=True)
        self.setup_history_section(history_card)
        
        # Status bar
        self.create_status_bar(main_container)
    
    def create_card(self, parent):
        """Create a modern card container"""
        card = tk.Frame(parent, bg=self.colors['card_bg'], relief=tk.FLAT, bd=0)
        card.configure(highlightbackground=self.colors['border'], highlightthickness=1)
        return card
    
    def create_header(self, parent):
        """Create modern header"""
        header = tk.Frame(parent, bg=self.colors['primary'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        # Title
        title_label = tk.Label(header, text="🔍 QR Code Scanner Pro", 
                              font=("Segoe UI", 24, "bold"), 
                              bg=self.colors['primary'], 
                              fg="white")
        title_label.pack(side=tk.LEFT, padx=20, pady=20)
        
        # Subtitle
        subtitle = tk.Label(header, text="Scan. Connect. Share.", 
                           font=("Segoe UI", 10), 
                           bg=self.colors['primary'], 
                           fg=self.colors['text_light'])
        subtitle.pack(side=tk.LEFT, padx=(0, 20))
    
    def setup_camera_section(self, parent):
        """Setup camera section with modern controls"""
        parent.configure(padx=20, pady=20)
        
        # Section header
        header_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        cam_icon = tk.Label(header_frame, text="📹", font=("Segoe UI", 16), 
                           bg=self.colors['card_bg'])
        cam_icon.pack(side=tk.LEFT, padx=(0, 5))
        
        cam_title = tk.Label(header_frame, text="Camera Feed", 
                            font=("Segoe UI", 14, "bold"), 
                            fg=self.colors['text_dark'], 
                            bg=self.colors['card_bg'])
        cam_title.pack(side=tk.LEFT)
        
        # PROMINENT Help button - stands out!
        help_btn = tk.Button(header_frame, text="❓ HELP & TIPS", 
                            font=("Segoe UI", 10, "bold"),
                            command=self.show_help, relief=tk.RAISED,
                            bg="#FF8C00", fg="white",  # Bright orange
                            activebackground="#FF6B00",
                            cursor="hand2", padx=16, pady=6,
                            bd=2, borderwidth=2)
        help_btn.pack(side=tk.RIGHT, padx=5)
        
        # Controls row
        controls_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        controls_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Camera selection
        tk.Label(controls_frame, text="Camera:", font=("Segoe UI", 10), 
                bg=self.colors['card_bg'], fg=self.colors['text_dark']).pack(side=tk.LEFT, padx=(0, 10))
        
        self.camera_var = tk.StringVar()
        self.camera_combo = ttk.Combobox(controls_frame, textvariable=self.camera_var, 
                                        state='readonly', width=12, font=("Segoe UI", 9))
        self.camera_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.camera_combo.bind('<<ComboboxSelected>>', self.on_camera_change)
        self.refresh_cameras()
        
        # Refresh button
        refresh_btn = tk.Button(controls_frame, text="🔄", font=("Segoe UI", 10), 
                               command=self.refresh_cameras, relief=tk.FLAT, 
                               bg=self.colors['bg_light'], cursor="hand2", padx=10, pady=5)
        refresh_btn.pack(side=tk.LEFT)
        
        # Action buttons row
        btn_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        btn_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Start button
        self.start_btn = ModernButton(btn_frame, "▶ Start Camera", self.start_scanning, 
                                     bg_color=self.colors['success'], 
                                     hover_color="#229954", width=140, height=38)
        self.start_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Stop button
        self.stop_btn = ModernButton(btn_frame, "⏸ Stop Camera", self.stop_scanning, 
                                    bg_color=self.colors['danger'], 
                                    hover_color="#C0392B", width=140, height=38)
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Gallery button (NEW!)
        self.gallery_btn = ModernButton(btn_frame, "🖼️ From Gallery", self.scan_from_gallery, 
                                       bg_color=self.colors['warning'], 
                                       hover_color="#D68910", width=140, height=38)
        self.gallery_btn.pack(side=tk.LEFT)
        
        # Camera preview
        preview_container = tk.Frame(parent, bg='black', relief=tk.FLAT)
        preview_container.pack(fill=tk.BOTH, expand=True)
        
        self.camera_label = tk.Label(preview_container, 
                                     text="📷\n\nCamera Preview\n\n💡 Tip: Gallery supports multi-file!\nCtrl+Click to select multiple images", 
                                     font=("Segoe UI", 11), anchor=tk.CENTER, 
                                     bg='#000000', fg='white')
        self.camera_label.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
    
    def setup_results_section(self, parent):
        """Setup results section"""
        parent.configure(padx=20, pady=20)
        
        # Section header
        header_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.type_icon = tk.Label(header_frame, text="📄", font=("Segoe UI", 16), 
                                 bg=self.colors['card_bg'])
        self.type_icon.pack(side=tk.LEFT, padx=(0, 5))
        
        self.type_label = tk.Label(header_frame, text="Scan Result", 
                                  font=("Segoe UI", 14, "bold"), 
                                  fg=self.colors['text_dark'], 
                                  bg=self.colors['card_bg'])
        self.type_label.pack(side=tk.LEFT)
        
        # Data display
        text_frame = tk.Frame(parent, bg=self.colors['bg_light'], relief=tk.FLAT)
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        self.data_text = scrolledtext.ScrolledText(text_frame, height=6, wrap=tk.WORD, 
                                                   font=('Consolas', 10), 
                                                   bg='#FAFAFA', fg=self.colors['text_dark'],
                                                   relief=tk.FLAT, padx=10, pady=10)
        self.data_text.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        self.data_text.insert('1.0', 'Point your camera at a QR code or load from gallery...')
        self.data_text.config(state=tk.DISABLED)
        
        # Action buttons
        action_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        action_frame.pack(fill=tk.X)
        
        self.copy_btn = ModernButton(action_frame, "📋 Copy", self.copy_to_clipboard, 
                                    width=100, height=35)
        self.copy_btn.pack(side=tk.LEFT, padx=(0, 8))
        
        self.open_btn = ModernButton(action_frame, "🔗 Open", self.open_url, 
                                    width=100, height=35)
        self.open_btn.pack(side=tk.LEFT, padx=(0, 8))
        
        self.wifi_btn = ModernButton(action_frame, "📶 WiFi", self.connect_wifi, 
                                     bg_color=self.colors['secondary'], 
                                     hover_color="#45B369", width=100, height=35)
        self.wifi_btn.pack(side=tk.LEFT, padx=(0, 8))
        
        self.save_btn = ModernButton(action_frame, "💾 Save", self.save_to_file, 
                                    width=100, height=35)
        self.save_btn.pack(side=tk.LEFT)
    
    def setup_history_section(self, parent):
        """Setup history section"""
        parent.configure(padx=20, pady=20)
        
        # Section header
        header_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        hist_icon = tk.Label(header_frame, text="📜", font=("Segoe UI", 16), 
                            bg=self.colors['card_bg'])
        hist_icon.pack(side=tk.LEFT, padx=(0, 5))
        
        hist_title = tk.Label(header_frame, text="Scan History", 
                             font=("Segoe UI", 14, "bold"), 
                             fg=self.colors['text_dark'], 
                             bg=self.colors['card_bg'])
        hist_title.pack(side=tk.LEFT)
        
        # History tree
        tree_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Configure treeview style
        style = ttk.Style()
        style.configure("Custom.Treeview", background="#FAFAFA", 
                       foreground=self.colors['text_dark'], fieldbackground="#FAFAFA",
                       font=("Segoe UI", 9))
        style.configure("Custom.Treeview.Heading", font=("Segoe UI", 10, "bold"))
        
        self.history_tree = ttk.Treeview(tree_frame, columns=('time', 'type', 'data'), 
                                        show='headings', height=6, style="Custom.Treeview")
        self.history_tree.heading('time', text='Time')
        self.history_tree.heading('type', text='Type')
        self.history_tree.heading('data', text='Data')
        
        self.history_tree.column('time', width=130)
        self.history_tree.column('type', width=70)
        self.history_tree.column('data', width=250)
        
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.history_tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        self.history_tree.bind('<Double-Button-1>', self.on_history_select)
        
        # History buttons
        hist_btn_frame = tk.Frame(parent, bg=self.colors['card_bg'])
        hist_btn_frame.pack(fill=tk.X)
        
        export_btn = ModernButton(hist_btn_frame, "📊 Export", self.export_history, 
                                 width=110, height=35)
        export_btn.pack(side=tk.LEFT, padx=(0, 8))
        
        clear_btn = ModernButton(hist_btn_frame, "🗑️ Clear", self.clear_history, 
                                bg_color=self.colors['danger'], 
                                hover_color="#C0392B", width=110, height=35)
        clear_btn.pack(side=tk.LEFT)
    
    def create_status_bar(self, parent):
        """Create modern status bar"""
        status_frame = tk.Frame(parent, bg=self.colors['primary'], height=35)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=(20, 0))
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(status_frame, text="✨ Ready to scan", 
                                     font=("Segoe UI", 9), bg=self.colors['primary'], 
                                     fg="white", anchor=tk.W, padx=20)
        self.status_label.pack(fill=tk.BOTH)
    
    def scan_from_gallery(self):
        """Scan QR codes from image files - MULTI-FILE SUPPORT!"""
        filenames = filedialog.askopenfilenames(
            title="Select QR Code Images (Ctrl+Click for multiple)",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff"),
                ("All files", "*.*")
            ]
        )
        
        if filenames:
            total_files = len(filenames)
            found_results = []
            
            for idx, filename in enumerate(filenames, 1):
                fname = filename.split('/')[-1] if '/' in filename else filename.split('\\')[-1]
                self.update_status(f"📁 Scanning {idx}/{total_files}: {fname}")
                
                results = QRScanner.decode_from_image(filename)
                
                if results:
                    data, qr_type = results[0]
                    detected_type = QRTypeDetector.detect_type(data)
                    
                    found_results.append({
                        'file': fname,
                        'type': detected_type,
                        'data': data
                    })
                    
                    # Show first result in main panel
                    if idx == 1:
                        self.on_qr_detected(data, qr_type)
            
            # Show results summary
            if found_results:
                summary = f"✅ Found {len(found_results)}/{total_files} QR codes"
                self.update_status(summary)
                if len(found_results) > 1:
                    self.show_batch_results(found_results)
                else:
                    messagebox.showinfo("Success", f"QR Code found!\nType: {found_results[0]['type']}")
            else:
                messagebox.showwarning("No QR Codes", f"No QR codes found in {total_files} image(s).")
                self.update_status("❌ No QR codes detected")
    
    def show_batch_results(self, results):
        """Show batch scan results window"""
        win = tk.Toplevel(self.root)
        win.title(f"Batch Results - {len(results)} QR Codes")
        win.geometry("700x450")
        win.configure(bg=self.colors['bg_light'])
        
        tk.Label(win, text=f"📊 Found {len(results)} QR Codes!",
                font=("Segoe UI", 14, "bold"),
                bg=self.colors['bg_light']).pack(pady=10)
        
        frame = tk.Frame(win)
        frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        tree = ttk.Treeview(frame, columns=('file', 'type', 'data'), show='headings')
        tree.heading('file', text='File')
        tree.heading('type', text='Type')
        tree.heading('data', text='Data')
        tree.column('file', width=150)
        tree.column('type', width=80)
        tree.column('data', width=450)
        
        for r in results:
            tree.insert('', tk.END, values=(r['file'], r['type'], truncate_text(r['data'], 60)))
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview).pack(side=tk.RIGHT, fill=tk.Y)
        tree.configure(yscrollcommand=lambda *args: None)
        
        ModernButton(win, "Close", win.destroy, width=100, height=35).pack(pady=10)
    
    def show_help(self):
        """Show help/tutorial window"""
        win = tk.Toplevel(self.root)
        win.title("📖 Quick Help")
        win.geometry("650x550")
        win.configure(bg=self.colors['bg_light'])
        
        # Header
        hdr = tk.Frame(win, bg=self.colors['primary'], height=60)
        hdr.pack(fill=tk.X)
        hdr.pack_propagate(False)
        tk.Label(hdr, text="📖 Quick Help & Tips", font=("Segoe UI", 16, "bold"),
                bg=self.colors['primary'], fg="white").pack(expand=True)
        
        # Content
        txt = scrolledtext.ScrolledText(win, wrap=tk.WORD, font=("Segoe UI", 10),
                                       bg="white", padx=20, pady=15)
        txt.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        help_content = """🎯 CAMERA SCANNING
• Point camera at QR code - auto-detects!
• Detected codes shown on right panel
• Click action buttons to use results

📁 BATCH SCANNING (MULTIPLE FILES)
1. Click '🖼️ From Gallery' button
2. Hold Ctrl + Click multiple image files
3. Or Ctrl+A to select all in folder
4. Click Open - all scanned at once!
5. View results in popup table

Tip: You can select 10, 50, even 100+ images!

⌨️ KEYBOARD SHORTCUTS
• Ctrl+C - Copy current result
• Ctrl+S - Save to file  
• Space - Start/Stop camera
• Esc - Close dialogs

📶 WiFi QR CODES
1. Scan WiFi QR code
2. Click '📶 WiFi' button
3. Grant admin access (will prompt)
4. Auto-connects!

📋 QUICK ACTIONS
• Copy - Copy to clipboard
• Open - Open URLs in browser
• WiFi - Connect to WiFi
• Save - Export to text file

📜 HISTORY
• Auto-saves all scans
• Double-click to reload
• Export to CSV
• Clear when needed

💡 PRO TIPS
✓ Good lighting helps detection
✓ Hold QR steady 15-25cm away
✓ Clean camera lens if blurry
✓ Batch scan: Ctrl+A selects all files!
✓ WiFi feature needs admin rights"""
        
        txt.insert('1.0', help_content)
        txt.config(state=tk.DISABLED)
        
        ModernButton(win, "Got It!", win.destroy, bg_color=self.colors['success'],
                    width=120, height=38).pack(pady=10)
    
    def refresh_cameras(self):
        """Refresh available cameras list"""
        cameras = QRScanner.get_available_cameras()
        
        if cameras:
            camera_list = [f"Camera {i}" for i in cameras]
            self.camera_combo['values'] = camera_list
            if not self.camera_var.get():
                self.camera_combo.current(0)
                self.current_camera = cameras[0]
        else:
            self.camera_combo['values'] = ["No cameras"]
    
    def on_camera_change(self, event=None):
        """Handle camera selection change"""
        selection = self.camera_var.get()
        if selection and selection != "No cameras":
            try:
                camera_index = int(selection.split()[-1])
                
                if self.is_scanning:
                    self.stop_scanning()
                    self.current_camera = camera_index
                    self.start_scanning()
                else:
                    self.current_camera = camera_index
            except ValueError:
                pass
    
    def auto_start_camera(self):
        """Automatically start camera on launch"""
        self.root.after(500, self.start_scanning)
    
    def start_scanning(self):
        """Start QR code scanning"""
        if self.is_scanning:
            return
        
        self.scanner = QRScanner(self.current_camera)
        
        if not self.scanner.start():
            self.update_status("❌ Camera unavailable")
            return
        
        self.is_scanning = True
        self.update_status("📹 Scanning...")
        
        self.scan_thread = threading.Thread(target=self.scan_worker, daemon=True)
        self.scan_thread.start()
        
        self.update_camera_feed()
    
    def stop_scanning(self):
        """Stop QR code scanning"""
        if not self.is_scanning:
            return
        
        self.is_scanning = False
        
        if self.scanner:
            self.scanner.stop()
        
        self.update_status("⏸ Camera stopped")
        self.camera_label.config(image='', text="📷\n\nCamera Stopped\n\nClick 'Start Camera' to resume")
    
    def scan_worker(self):
        """Worker thread for scanning"""
        while self.is_scanning:
            try:
                frame, data, qr_type = self.scanner.scan_continuously()
                
                if frame is not None:
                    try:
                        self.frame_queue.put_nowait((frame, data, qr_type))
                    except queue.Full:
                        try:
                            self.frame_queue.get_nowait()
                            self.frame_queue.put_nowait((frame, data, qr_type))
                        except:
                            pass
            except Exception as e:
                print(f"Scan error: {e}")
    
    def update_camera_feed(self):
        """Update camera feed in GUI"""
        if not self.is_scanning:
            return
        
        try:
            frame, data, qr_type = self.frame_queue.get_nowait()
            
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img.thumbnail((640, 480), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image=img)
            
            self.camera_label.config(image=photo, text='')
            self.camera_label.image = photo
            
            if data:
                self.on_qr_detected(data, qr_type)
                
        except queue.Empty:
            pass
        except Exception as e:
            print(f"Feed update error: {e}")
        
        if self.is_scanning:
            self.root.after(30, self.update_camera_feed)
    
    def on_qr_detected(self, data, qr_type):
        """Handle QR code detection"""
        detected_type = QRTypeDetector.detect_type(data)
        icon = QRTypeDetector.get_type_icon(detected_type)
        
        self.type_icon.config(text=icon)
        self.type_label.config(text=f"{detected_type.upper()} Detected")
        
        self.data_text.config(state=tk.NORMAL)
        self.data_text.delete('1.0', tk.END)
        self.data_text.insert('1.0', data)
        self.data_text.config(state=tk.DISABLED)
        
        self.current_data = data
        self.current_type = detected_type
        
        FileManager.save_scan(data, detected_type)
        self.add_to_history(data, detected_type)
        
        self.update_status(f"✅ {detected_type.upper()} detected!")
    
    def copy_to_clipboard(self):
        """Copy current data to clipboard"""
        if self.current_data:
            if ClipboardManager.copy_to_clipboard(self.current_data):
                self.update_status("📋 Copied to clipboard!")
            else:
                self.update_status("❌ Copy failed")
    
    def open_url(self):
        """Open URL in browser"""
        if self.current_data and self.current_type == 'url':
            if SystemUtils.open_url(self.current_data):
                self.update_status("🔗 Opened in browser")
    
    def connect_wifi(self):
        """Connect to WiFi from QR code"""
        if self.current_data and self.current_type == 'wifi':
            if not SystemUtils.is_admin():
                result = messagebox.askyesno(
                    "Admin Required",
                    "WiFi connection requires administrator privileges.\n\nRestart as administrator?"
                )
                if result:
                    SystemUtils.run_as_admin()
                    self.root.quit()
                return
            
            wifi_info = WiFiHandler.parse_wifi_qr(self.current_data)
            
            if not wifi_info:
                messagebox.showerror("Error", "Invalid WiFi QR code")
                return
            
            msg = f"Connect to WiFi?\n\nSSID: {wifi_info['ssid']}\nSecurity: {wifi_info['security']}"
            if messagebox.askyesno("Confirm", msg):
                self.update_status("📶 Connecting...")
                
                def connect_thread():
                    success, message = WiFiHandler.connect_from_qr(self.current_data)
                    self.root.after(0, lambda: self.on_wifi_result(success, message))
                
                threading.Thread(target=connect_thread, daemon=True).start()
    
    def on_wifi_result(self, success, message):
        """Handle WiFi connection result"""
        if success:
            messagebox.showinfo("Success", message)
            self.update_status(f"✅ {message}")
        else:
            messagebox.showerror("Failed", message)
            self.update_status("❌ Connection failed")
    
    def save_to_file(self):
        """Save current data to file"""
        if not self.current_data:
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.current_data)
                self.update_status(f"💾 Saved successfully")
            except Exception as e:
                self.update_status("❌ Save failed")
    
    def load_history(self):
        """Load scan history"""
        history = FileManager.load_history()
        for entry in history:
            self.add_to_history_tree(entry['timestamp'], entry['type'], entry['data'])
    
    def add_to_history(self, data, qr_type):
        """Add item to history"""
        timestamp = datetime.now().isoformat()
        self.add_to_history_tree(timestamp, qr_type, data)
    
    def add_to_history_tree(self, timestamp, qr_type, data):
        """Add item to history tree"""
        formatted_time = format_timestamp(timestamp)
        truncated_data = truncate_text(data, 40)
        icon = QRTypeDetector.get_type_icon(qr_type)
        
        self.history_tree.insert('', 0, values=(formatted_time, f"{icon} {qr_type}", truncated_data))
    
    def on_history_select(self, event):
        """Handle history item selection"""
        selection = self.history_tree.selection()
        if selection:
            item = self.history_tree.item(selection[0])
            values = item['values']
            
            if len(values) >= 3:
                history = FileManager.load_history()
                timestamp_str = values[0]
                
                for entry in history:
                    if format_timestamp(entry['timestamp']) == timestamp_str:
                        self.current_data = entry['data']
                        self.current_type = entry['type']
                        
                        icon = QRTypeDetector.get_type_icon(self.current_type)
                        self.type_icon.config(text=icon)
                        self.type_label.config(text=f"{self.current_type.upper()} (History)")
                        
                        self.data_text.config(state=tk.NORMAL)
                        self.data_text.delete('1.0', tk.END)
                        self.data_text.insert('1.0', self.current_data)
                        self.data_text.config(state=tk.DISABLED)
                        
                        break
    
    def export_history(self):
        """Export history to CSV"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filename:
            if FileManager.export_to_csv(filename):
                messagebox.showinfo("Success", f"Exported to {filename}")
                self.update_status("📊 History exported")
            else:
                messagebox.showwarning("Warning", "No history to export")
    
    def clear_history(self):
        """Clear all history"""
        if messagebox.askyesno("Confirm", "Clear all scan history?"):
            if FileManager.clear_history():
                for item in self.history_tree.get_children():
                    self.history_tree.delete(item)
                self.update_status("🗑️ History cleared")
    
    def update_status(self, message):
        """Update status bar"""
        self.status_label.config(text=message)
    
    def on_closing(self):
        """Handle window closing"""
        self.stop_scanning()
        self.root.destroy()


def main():
    """Main entry point"""
    root = tk.Tk()
    
    # Set app icon if available
    try:
        root.iconbitmap('icon.ico')
    except:
        pass
    
    app = QRScannerGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
