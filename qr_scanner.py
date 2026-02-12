"""
QR Code Scanner Module
Handles camera access, QR code detection, and real-time scanning
"""

import cv2
import numpy as np
from pyzbar import pyzbar
from typing import Optional, Tuple, List
from PIL import Image


class QRScanner:
    """Main QR code scanner class"""
    
    def __init__(self, camera_index: int = 0):
        """
        Initialize QR scanner
        
        Args:
            camera_index: Index of camera to use (0 for default)
        """
        self.camera_index = camera_index
        self.capture = None
        self.is_running = False
        self.last_decoded = None
        self.frame_count = 0
        self.detection_cooldown = 0  # Frames to wait before detecting same code again
        
    def start(self) -> bool:
        """
        Start the camera capture
        
        Returns:
            True if camera started successfully, False otherwise
        """
        try:
            self.capture = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
            
            if not self.capture.isOpened():
                return False
            
            # Set camera properties for better performance
            self.capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.capture.set(cv2.CAP_PROP_FPS, 30)
            
            self.is_running = True
            return True
        except Exception as e:
            print(f"Error starting camera: {e}")
            return False
    
    def stop(self):
        """Stop the camera capture"""
        self.is_running = False
        if self.capture:
            self.capture.release()
            self.capture = None
    
    def read_frame(self) -> Optional[np.ndarray]:
        """
        Read a frame from the camera
        
        Returns:
            Frame as numpy array, or None if failed
        """
        if not self.capture or not self.is_running:
            return None
        
        ret, frame = self.capture.read()
        if ret:
            self.frame_count += 1
            return frame
        return None
    
    def decode_qr(self, frame: np.ndarray) -> List[Tuple[str, str, tuple]]:
        """
        Decode QR codes from a frame
        
        Args:
            frame: Input frame as numpy array
            
        Returns:
            List of tuples (data, type, polygon_points)
        """
        if frame is None:
            return []
        
        # Decode QR codes and barcodes
        decoded_objects = pyzbar.decode(frame)
        
        results = []
        for obj in decoded_objects:
            # Get the data
            data = obj.data.decode('utf-8', errors='ignore')
            
            # Get the type
            qr_type = obj.type
            
            # Get polygon points for drawing
            points = obj.polygon
            
            results.append((data, qr_type, points))
        
        return results
    
    def draw_detection(self, frame: np.ndarray, polygon_points: tuple, text: str = "") -> np.ndarray:
        """
        Draw detection rectangle and text on frame
        
        Args:
            frame: Input frame
            polygon_points: Polygon points from pyzbar
            text: Text to display
            
        Returns:
            Frame with drawings
        """
        if len(polygon_points) > 0:
            # Convert polygon points to numpy array
            pts = np.array([[pt.x, pt.y] for pt in polygon_points], np.int32)
            pts = pts.reshape((-1, 1, 2))
            
            # Draw polygon
            cv2.polylines(frame, [pts], True, (0, 255, 0), 3)
            
            # Draw text background
            if text and len(polygon_points) > 0:
                x = polygon_points[0].x
                y = polygon_points[0].y - 10
                
                # Ensure coordinates are within frame
                if y < 20:
                    y = polygon_points[0].y + 30
                
                # Add text with background
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.6
                thickness = 2
                
                # Get text size for background
                (text_width, text_height), _ = cv2.getTextSize(text, font, font_scale, thickness)
                
                # Draw background rectangle
                cv2.rectangle(frame, (x, y - text_height - 5), (x + text_width, y + 5), (0, 255, 0), -1)
                
                # Draw text
                cv2.putText(frame, text, (x, y), font, font_scale, (0, 0, 0), thickness)
        
        return frame
    
    def scan_continuously(self) -> Tuple[Optional[np.ndarray], Optional[str], Optional[str]]:
        """
        Continuously scan for QR codes
        
        Returns:
            Tuple of (frame, decoded_data, qr_type) or (frame, None, None) if no QR detected
        """
        frame = self.read_frame()
        
        if frame is None:
            return None, None, None
        
        # Create a copy for display
        display_frame = frame.copy()
        
        # Decode QR codes
        results = self.decode_qr(frame)
        
        if results:
            # Reduce cooldown
            if self.detection_cooldown > 0:
                self.detection_cooldown -= 1
                # Still draw the detection but don't return new data
                for data, qr_type, points in results:
                    display_frame = self.draw_detection(display_frame, points, "Detected!")
                return display_frame, None, None
            
            # Get first result
            data, qr_type, points = results[0]
            
            # Draw detection
            display_frame = self.draw_detection(display_frame, points, "QR Detected!")
            
            # Check if this is a new code
            if data != self.last_decoded:
                self.last_decoded = data
                self.detection_cooldown = 30  # Wait 30 frames before detecting again
                return display_frame, data, qr_type
            
        else:
            # Reset last decoded if no QR in frame
            if self.detection_cooldown == 0:
                self.last_decoded = None
        
        # Decrease cooldown
        if self.detection_cooldown > 0:
            self.detection_cooldown -= 1
        
        return display_frame, None, None
    
    @staticmethod
    def decode_from_image(image_path: str) -> List[Tuple[str, str]]:
        """
        Decode QR codes from an image file
        
        Args:
            image_path: Path to image file
            
        Returns:
            List of tuples (data, type)
        """
        try:
            # Load image
            img = Image.open(image_path)
            
            # Convert to numpy array
            img_array = np.array(img)
            
            # Decode
            decoded_objects = pyzbar.decode(img_array)
            
            results = []
            for obj in decoded_objects:
                data = obj.data.decode('utf-8', errors='ignore')
                qr_type = obj.type
                results.append((data, qr_type))
            
            return results
        except Exception as e:
            print(f"Error decoding image: {e}")
            return []
    
    @staticmethod
    def get_available_cameras() -> List[int]:
        """
        Get list of available camera indices
        
        Returns:
            List of working camera indices
        """
        available = []
        
        # Check first 5 camera indices
        for i in range(5):
            cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
            if cap.isOpened():
                available.append(i)
                cap.release()
        
        return available
    
    def change_camera(self, camera_index: int) -> bool:
        """
        Change to a different camera
        
        Args:
            camera_index: New camera index
            
        Returns:
            True if successful, False otherwise
        """
        was_running = self.is_running
        
        # Stop current camera
        self.stop()
        
        # Update index
        self.camera_index = camera_index
        
        # Restart if was running
        if was_running:
            return self.start()
        
        return True
