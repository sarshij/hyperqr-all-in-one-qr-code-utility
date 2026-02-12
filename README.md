# 🔍 HyperQR

<div align="center">

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

**A powerful, modern QR code scanner for Windows with WiFi auto-connect, batch scanning, and beautiful UI**

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Gallery](#-screenshots) • [Contributing](#-contributing)

</div>

---

## ✨ Features

### 🎯 Core Scanning
- **📷 Real-time Camera Scanning** - Instant QR code detection using webcam
- **🖼️ Gallery Scanning** - Scan QR codes from saved images
- **📁 Batch Processing** - Select and scan **multiple images at once** (10, 50, 100+ files!)

### 📶 WiFi Integration
- **⚡ One-Click WiFi Connection** - Scan WiFi QR codes and connect automatically
- **🔐 Multiple Security Types** - Supports WPA/WPA2, WEP, and open networks
- **🪟 Native Windows Integration** - Uses Windows WiFi APIs for seamless connection
- **👤 Admin Privilege Management** - Smart detection and elevation prompts

### 🚀 Advanced Features
- **📊 Scan History** - Auto-saves all scans with timestamps
- **📤 Export to CSV** - Export complete scan history
- **📋 Smart Actions** - Copy, Open URLs, Save to file, Connect WiFi
- **🎭 Type Auto-Detection** - Recognizes 9+ QR code types
- **❓ Interactive Help** - Built-in tutorial and tips panel
- **🔄 Multi-Camera Support** - Switch between multiple cameras

---

## 📦 Installation

### Prerequisites
- **Windows 10/11**
- **Python 3.8 or higher**
- **Webcam** (built-in or USB)
- **Admin rights** (for WiFi connection feature)

### Quick Install

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/qr-scanner-pro.git
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Run the application**
```bash
python main_gui.py
```

Or use the convenient launcher:
```bash
run_scanner.bat
```

### Dependencies

```txt
opencv-python>=4.8.0      # Camera access and image processing
pyzbar>=0.1.9             # QR code decoding engine
numpy>=1.24.0             # Array operations
Pillow>=10.0.0            # Image manipulation
pyperclip>=1.8.2          # Clipboard operations
```

---

## 🚀 Usage

### Basic Camera Scanning

1. **Launch** the application
2. **Allow** camera access if prompted
3. **Point** your camera at any QR code
4. **Scan** happens automatically - results appear instantly!
5. **Use** action buttons (Copy/Open/WiFi/Save)

```python
# The app auto-starts the camera on launch
# QR codes are detected in real-time
# No button clicking needed!
```

### 📁 Batch Scanning (Multiple Files)

**This is the killer feature!** Scan dozens of QR code images at once:

1. Click **"🖼️ From Gallery"** button
2. **Hold `Ctrl`** key
3. **Click multiple image files** (or use `Ctrl+A` to select all)
4. Click **"Open"**
5. Watch as all files are scanned automatically!
6. View results in the popup table

```bash
# Supports all common formats:
✓ PNG, JPG, JPEG
✓ BMP, GIF, TIFF

# Can process:
✓ 10 files - instant
✓ 50 files - seconds
✓ 100+ files - still fast!
```

### 📶 WiFi QR Code Connection

1. **Scan** a WiFi QR code (camera or gallery)
2. Click **"📶 WiFi"** button
3. **Grant** admin privileges when prompted
4. **Done!** - Auto-connected to the network

**WiFi QR Code Format:**
```
WIFI:T:WPA;S:NetworkName;P:Password123;;
```

### ❓ Help & Tips

Click the bright **orange "❓ HELP & TIPS"** button (top right of Camera Feed) for:
- Complete usage tutorial
- Batch scanning guide
- Keyboard shortcuts reference
- WiFi setup instructions
- Pro tips and tricks

---

## 📂 Project Structure

```
QR code scanner/
├── main_gui.py              # Main application GUI
├── qr_scanner.py            # QR scanning engine
├── wifi_handler.py          # WiFi connection manager
├── utils.py                 # Utility functions
├── requirements.txt         # Python dependencies
├── run_scanner.bat          # Windows launcher
├── README.md                # This file
├── scan_history.json        # Auto-generated scan history
└── test_qr/                 # Test QR code images
    ├── url.png
    ├── wifi_wpa.png
    ├── vcard.png
    └── ...
```
---

## 💡 Pro Tips

### For Best Camera Scanning:
✓ **Good Lighting** - Natural or bright artificial light  
✓ **Steady Hand** - Hold camera still for 1-2 seconds  
✓ **Optimal Distance** - 15-25cm (6-10 inches) from QR code  
✓ **Clean Lens** - Wipe camera lens if image is blurry  
✓ **Contrast** - Dark QR codes on light background work best  

### For Batch Scanning:
✓ **Organize First** - Put all QR images in one folder  
✓ **Use Ctrl+A** - Select all files in folder at once  
✓ **Check Results** - Review batch results table for any failures  
✓ **Export History** - Save results to CSV for record-keeping  

### For WiFi Scanning:
✓ **Admin Rights** - Run as administrator for WiFi features  
✓ **Format Check** - Ensure WiFi QR follows standard format  
✓ **Signal Strength** - Be within range of the WiFi network  
✓ **Security** - Test with WPA2 for best compatibility  

---

## 🐛 Troubleshooting

### Camera Not Working
```
Problem: "Camera unavailable" or black screen
Solutions:
  1. Check if another app is using the camera
  2. Update camera drivers via Device Manager
  3. Try different camera from dropdown
  4. Restart the application
  5. Check Windows camera privacy settings
```

### WiFi Connection Fails
```
Problem: "Connection failed" error
Solutions:
  1. Run as Administrator (required!)
  2. Verify QR code format is correct
  3. Check WiFi is enabled in Windows
  4. Ensure you're in range of the network
  5. Try connecting manually first to test password
```

### QR Code Not Detected
```
Problem: Camera shows but QR not detected
Solutions:
  1. Improve lighting conditions
  2. Hold QR code steady and flat
  3. Adjust distance (closer or farther)
  4. Clean camera lens
  5. Try from gallery instead
  6. Ensure QR code is not damaged/blurred
```

### Dependencies Issues
```
Problem: Import errors or missing modules
Solutions:
  1. pip install -r requirements.txt
  2. pip install --upgrade pip
  3. Install Visual C++ Redistributable (pyzbar requirement)
  4. Use Python 3.8-3.11 (recommended)
```

---

## 🙏 Credits

**Built with:**
- [Python](https://www.python.org/) - Programming language
- [OpenCV](https://opencv.org/) - Computer vision library
- [pyzbar](https://github.com/NaturalHistoryMuseum/pyzbar) - QR code decoding
- [Tkinter](https://docs.python.org/3/library/tkinter.html) - GUI framework
- [Pillow](https://python-pillow.org/) - Image processing

---

## 📊 Stats

![Lines of Code](https://img.shields.io/badge/lines%20of%20code-1500%2B-blue)
![Files](https://img.shields.io/badge/files-8-green)
![Features](https://img.shields.io/badge/features-15%2B-orange)

---

---
<div align="center">

### Created with ❤️ by Sarshij Karn

[![Website](https://img.shields.io/badge/Website-sarshijkarn.com.np-8a2be2?style=for-the-badge&logo=google-chrome&logoColor=white)](https://sarshijkarn.com.np)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/sarshij-karn-1a7766236/)

</div>

</div>
