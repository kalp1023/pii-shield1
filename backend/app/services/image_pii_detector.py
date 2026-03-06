"""Image PII detection service using OCR and text detection."""
import io
import re
import os
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np

try:
    import pytesseract
    from pytesseract import Output
    # Set Tesseract path for Windows
    if os.name == 'nt':
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

from app.services.pii_detector import detect_pii, PIIDetection


@dataclass
class ImagePIIDetection:
    """Represents a PII detection in an image with bounding box."""
    entity_type: str
    text: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # x, y, width, height
    detection_method: str
    masked_text: str = ""
    
    def to_dict(self):
        return {
            "entity_type": self.entity_type,
            "text": self.text,
            "masked_text": self.masked_text,
            "confidence": self.confidence,
            "bbox": {
                "x": self.bbox[0],
                "y": self.bbox[1],
                "width": self.bbox[2],
                "height": self.bbox[3]
            },
            "detection_method": self.detection_method
        }


class ImagePIIDetector:
    """Detects PII in images using OCR and pattern matching."""
    
    def __init__(self):
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.gif', '.webp'}
    
    def is_supported_format(self, filename: str) -> bool:
        """Check if file format is supported."""
        ext = filename.lower().split('.')[-1] if '.' in filename else ''
        return f'.{ext}' in self.supported_formats or ext in ['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'tif', 'gif', 'webp']
    
    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """Preprocess image for better OCR results with multiple techniques."""
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize if image is too small (helps OCR)
        min_dimension = 800
        width, height = image.size
        if width < min_dimension or height < min_dimension:
            ratio = max(min_dimension / width, min_dimension / height)
            new_size = (int(width * ratio), int(height * ratio))
            image = image.resize(new_size, Image.Resampling.LANCZOS)
        
        if not CV2_AVAILABLE:
            # Fallback to PIL-based enhancement
            # Enhance contrast
            enhancer = ImageEnhance.Contrast(image)
            image = enhancer.enhance(1.5)
            
            # Enhance sharpness
            enhancer = ImageEnhance.Sharpness(image)
            image = enhancer.enhance(1.5)
            
            return image
        
        # Convert PIL to OpenCV format
        img_array = np.array(image)
        
        # Convert to grayscale
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(enhanced, (5, 5), 0)
        
        # Apply adaptive thresholding
        binary = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Morphological operations to clean up
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        
        # Convert back to PIL
        return Image.fromarray(cleaned)
    
    def extract_text_with_boxes(self, image: Image.Image) -> List[Dict]:
        """Extract text with bounding boxes from image using OCR."""
        if not TESSERACT_AVAILABLE:
            return []
        
        try:
            # Configure Tesseract for better accuracy
            custom_config = r'--oem 3 --psm 6 -l eng'
            
            # Get detailed OCR data including bounding boxes
            ocr_data = pytesseract.image_to_data(
                image, 
                output_type=Output.DICT,
                config=custom_config
            )
            
            text_boxes = []
            n_boxes = len(ocr_data['text'])
            
            for i in range(n_boxes):
                # Filter by confidence threshold (lowered to catch more text)
                conf = int(ocr_data['conf'][i])
                if conf > 20:  # Lowered confidence threshold
                    text = ocr_data['text'][i].strip()
                    if text and len(text) >= 2:  # Filter very short strings
                        text_boxes.append({
                            'text': text,
                            'bbox': (
                                ocr_data['left'][i],
                                ocr_data['top'][i],
                                ocr_data['width'][i],
                                ocr_data['height'][i]
                            ),
                            'confidence': conf / 100.0
                        })
            
            return text_boxes
        except Exception as e:
            print(f"OCR extraction error: {e}")
            return []
    
    def detect_pii_in_image(self, image_bytes: bytes, filename: str = "image") -> Dict:
        """
        Detect PII in an image with improved accuracy.
        
        Returns:
            Dict with detections, extracted_text, and metadata
        """
        if not TESSERACT_AVAILABLE:
            return {
                "success": False,
                "error": "OCR not available. Please install tesseract-ocr.",
                "detections": [],
                "extracted_text": "",
                "entity_counts": {},
                "total_entities": 0
            }
        
        try:
            # Load image
            image = Image.open(io.BytesIO(image_bytes))
            original_size = image.size
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Preprocess image
            processed_image = self.preprocess_image(image)
            
            # Extract text with bounding boxes
            text_boxes = self.extract_text_with_boxes(processed_image)
            
            if not text_boxes:
                return {
                    "success": True,
                    "filename": filename,
                    "image_size": original_size,
                    "detections": [],
                    "extracted_text": "",
                    "entity_counts": {},
                    "total_entities": 0,
                    "message": "No text detected in image"
                }
            
            # Combine all text for full analysis
            full_text = ' '.join([box['text'] for box in text_boxes])
            
            # Detect PII in the combined text
            text_detections, _ = detect_pii(full_text)
            
            # Map text detections to image bounding boxes with improved matching
            image_detections = []
            entity_counts = {}
            matched_boxes = set()
            
            # Import sanitizer for masked values
            from app.services.sanitizers.text_sanitizer import TextSanitizer
            mask_sanitizer = TextSanitizer(mode="mask")
            
            for detection in text_detections:
                best_match = None
                best_score = 0
                
                for i, box in enumerate(text_boxes):
                    if i in matched_boxes:
                        continue
                    
                    det_text_lower = detection.text.lower().strip()
                    box_text_lower = box['text'].lower().strip()
                    
                    # Calculate match score
                    score = 0
                    if det_text_lower == box_text_lower:
                        score = 100
                    elif det_text_lower in box_text_lower:
                        score = 80
                    elif box_text_lower in det_text_lower:
                        score = 70
                    else:
                        # Check for partial matches
                        det_words = set(det_text_lower.split())
                        box_words = set(box_text_lower.split())
                        if det_words and box_words:
                            common = det_words.intersection(box_words)
                            if common:
                                score = len(common) / max(len(det_words), len(box_words)) * 60
                    
                    if score > best_score and score >= 50:
                        best_score = score
                        best_match = (i, box)
                
                if best_match:
                    box_idx, box = best_match
                    matched_boxes.add(box_idx)
                    
                    # Generate masked value
                    masked_value = mask_sanitizer.apply_anonymization(detection.text, detection)
                    
                    img_det = ImagePIIDetection(
                        entity_type=detection.entity_type,
                        text=detection.text,
                        masked_text=masked_value,
                        confidence=detection.confidence * box['confidence'],
                        bbox=box['bbox'],
                        detection_method=detection.detection_method
                    )
                    image_detections.append(img_det)
                    
                    # Count entities
                    entity_counts[detection.entity_type] = entity_counts.get(detection.entity_type, 0) + 1
            
            return {
                "success": True,
                "filename": filename,
                "image_size": original_size,
                "detections": [d.to_dict() for d in image_detections],
                "extracted_text": full_text,
                "entity_counts": entity_counts,
                "total_entities": len(image_detections),
                "text_boxes_found": len(text_boxes)
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "detections": [],
                "extracted_text": "",
                "entity_counts": {},
                "total_entities": 0
            }
    
    def generate_annotated_image(self, image_bytes: bytes, detections: List[Dict]) -> bytes:
        """Generate an annotated image with bounding boxes around PII."""
        if not CV2_AVAILABLE:
            return image_bytes
        
        try:
            # Load image
            image = Image.open(io.BytesIO(image_bytes))
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Convert to OpenCV format
            img_array = np.array(image)
            img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            
            # Color mapping for different entity types
            colors = {
                "EMAIL": (255, 107, 107),      # Red
                "PHONE": (78, 205, 196),       # Teal
                "AADHAAR": (69, 183, 209),     # Blue
                "PAN": (150, 206, 180),        # Green
                "CREDIT_CARD": (221, 160, 221), # Purple
                "PERSON_NAME": (152, 216, 200), # Mint
                "ADDRESS": (249, 231, 159),    # Yellow
                "DOB": (133, 193, 233),        # Light Blue
                "PASSPORT": (248, 196, 113),   # Orange
                "BANK_ACCOUNT": (130, 224, 170), # Light Green
            }
            
            # Draw bounding boxes
            for det in detections:
                bbox = det.get('bbox', {})
                x, y, w, h = bbox.get('x', 0), bbox.get('y', 0), bbox.get('width', 0), bbox.get('height', 0)
                entity_type = det.get('entity_type', 'UNKNOWN')
                color = colors.get(entity_type, (189, 195, 199))
                
                # Draw rectangle
                cv2.rectangle(img_cv, (x, y), (x + w, y + h), color, 2)
                
                # Draw label background
                label = f"{entity_type}"
                (label_w, label_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
                cv2.rectangle(img_cv, (x, y - label_h - 10), (x + label_w, y), color, -1)
                
                # Draw label text
                cv2.putText(img_cv, label, (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            
            # Convert back to bytes
            _, buffer = cv2.imencode('.png', img_cv)
            return buffer.tobytes()
            
        except Exception as e:
            print(f"Annotation error: {e}")
            return image_bytes


# Global detector instance
image_detector = ImagePIIDetector()


def detect_pii_in_image(image_bytes: bytes, filename: str = "image") -> Dict:
    """Convenience function to detect PII in an image."""
    return image_detector.detect_pii_in_image(image_bytes, filename)


def generate_annotated_image(image_bytes: bytes, detections: List[Dict]) -> bytes:
    """Convenience function to generate annotated image."""
    return image_detector.generate_annotated_image(image_bytes, detections)
