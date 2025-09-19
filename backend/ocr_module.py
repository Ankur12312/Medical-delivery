import pytesseract
from PIL import Image
import cv2
import numpy as np
import re
import json
from typing import Dict, List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PrescriptionOCR:
    def __init__(self):
        self.medicine_patterns = [
            r'(?i)(tab(?:let)?\.?|cap(?:sule)?\.?|syp?\.?|inj(?:ection)?\.?)\s+([a-zA-Z0-9\s\-]+)',
            r'(?i)([a-zA-Z0-9\s\-]+)\s+(\d+(?:\.\d+)?)\s*(?:mg|ml|gm|mcg)',
        ]

        self.dosage_patterns = [
            r'(?i)(\d+(?:\.\d+)?)\s*(?:mg|ml|gm|mcg|iu|units?)',
            r'(?i)(?:once|twice|thrice|two|three|four)\s*(?:a\s*day|daily)',
            r'(?i)(?:morning|afternoon|evening|night|bedtime)',
            r'(?i)(?:before|after|with)\s*(?:food|meal)',
        ]

        self.duration_patterns = [
            r'(?i)(?:for\s*)?(\d+)\s*(?:day|week|month)s?',
            r'(?i)x\s*(\d+)\s*(?:day|week|month)s?',
        ]

    def preprocess_image(self, image_path: str) -> np.ndarray:
        """Preprocess image for better OCR accuracy"""
        try:
            img = cv2.imread(image_path)

            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

            # Apply threshold to get image with only black and white
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

            # Remove noise
            kernel = np.ones((1, 1), np.uint8)
            processed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            processed = cv2.medianBlur(processed, 3)

            # Resize image if too small
            height, width = processed.shape
            if width < 1000:
                scale = 1500 / width
                new_width = int(width * scale)
                new_height = int(height * scale)
                processed = cv2.resize(processed, (new_width, new_height), interpolation=cv2.INTER_CUBIC)

            return processed
        except Exception as e:
            logger.error(f"Error preprocessing image: {str(e)}")
            raise

    def extract_text(self, image_path: str) -> str:
        """Extract text from prescription image"""
        try:
            # Preprocess the image
            processed_image = self.preprocess_image(image_path)

            # Configure Tesseract
            custom_config = r'--oem 3 --psm 6'

            # Extract text
            text = pytesseract.image_to_string(processed_image, config=custom_config)

            logger.info(f"Extracted text length: {len(text)} characters")
            return text
        except Exception as e:
            logger.error(f"Error extracting text: {str(e)}")
            raise

    def parse_medicines(self, text: str) -> List[Dict]:
        """Parse medicine information from extracted text"""
        medicines = []
        lines = text.split('\n')

        for line in lines:
            if not line.strip():
                continue

            medicine_info = self._extract_medicine_from_line(line)
            if medicine_info:
                medicines.append(medicine_info)

        # Remove duplicates
        unique_medicines = []
        seen = set()
        for med in medicines:
            med_key = med['name'].lower()
            if med_key not in seen:
                seen.add(med_key)
                unique_medicines.append(med)

        return unique_medicines

    def _extract_medicine_from_line(self, line: str) -> Optional[Dict]:
        """Extract medicine information from a single line"""
        medicine_info = {}

        # Try to match medicine patterns
        for pattern in self.medicine_patterns:
            match = re.search(pattern, line)
            if match:
                if len(match.groups()) >= 2:
                    medicine_info['form'] = match.group(1).strip()
                    medicine_info['name'] = match.group(2).strip()
                elif len(match.groups()) >= 1:
                    medicine_info['name'] = match.group(1).strip()
                break

        if not medicine_info.get('name'):
            return None

        # Extract dosage
        for pattern in self.dosage_patterns:
            match = re.search(pattern, line)
            if match:
                if 'dosage' not in medicine_info:
                    medicine_info['dosage'] = match.group(0).strip()
                else:
                    medicine_info['frequency'] = match.group(0).strip()

        # Extract duration
        for pattern in self.duration_patterns:
            match = re.search(pattern, line)
            if match:
                medicine_info['duration'] = match.group(0).strip()
                break

        # Extract quantity if present
        qty_pattern = r'(?i)(?:qty|quantity|#)[\s:]*(\d+)'
        qty_match = re.search(qty_pattern, line)
        if qty_match:
            medicine_info['quantity'] = int(qty_match.group(1))

        # Clean up medicine name
        medicine_info['name'] = self._clean_medicine_name(medicine_info['name'])

        return medicine_info if medicine_info.get('name') else None

    def _clean_medicine_name(self, name: str) -> str:
        """Clean and normalize medicine name"""
        # Remove extra spaces
        name = ' '.join(name.split())

        # Remove common suffixes/prefixes
        name = re.sub(r'(?i)^\s*(tab(?:let)?|cap(?:sule)?|syp?|inj(?:ection)?)\s*', '', name)

        # Remove dosage from name if present
        name = re.sub(r'\s*\d+(?:\.\d+)?\s*(?:mg|ml|gm|mcg).*$', '', name)

        # Capitalize properly
        name = ' '.join(word.capitalize() for word in name.split())

        return name.strip()

    def extract_doctor_info(self, text: str) -> Dict:
        """Extract doctor and clinic information"""
        doctor_info = {}

        # Doctor name pattern
        doc_patterns = [
            r'(?i)dr\.?\s+([a-zA-Z\s]+?)(?:\n|,|$)',
            r'(?i)doctor[\s:]+([a-zA-Z\s]+?)(?:\n|,|$)',
        ]

        for pattern in doc_patterns:
            match = re.search(pattern, text)
            if match:
                doctor_info['doctor_name'] = match.group(1).strip()
                break

        # Registration number pattern
        reg_patterns = [
            r'(?i)reg(?:istration)?[\s#:]+([A-Z0-9]+)',
            r'(?i)license[\s#:]+([A-Z0-9]+)',
        ]

        for pattern in reg_patterns:
            match = re.search(pattern, text)
            if match:
                doctor_info['registration'] = match.group(1).strip()
                break

        # Hospital/Clinic name
        hosp_patterns = [
            r'(?i)(hospital|clinic|medical center|healthcare)[\s:]+([a-zA-Z\s]+?)(?:\n|,|$)',
        ]

        for pattern in hosp_patterns:
            match = re.search(pattern, text)
            if match:
                doctor_info['hospital'] = match.group(2).strip()
                break

        # Date pattern
        date_patterns = [
            r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})',
        ]

        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                doctor_info['date'] = match.group(1).strip()
                break

        return doctor_info

    def process_prescription(self, image_path: str) -> Dict:
        """Main function to process prescription image"""
        try:
            logger.info(f"Processing prescription: {image_path}")

            # Extract text from image
            extracted_text = self.extract_text(image_path)

            # Parse medicines
            medicines = self.parse_medicines(extracted_text)

            # Extract doctor information
            doctor_info = self.extract_doctor_info(extracted_text)

            result = {
                'success': True,
                'extracted_text': extracted_text,
                'medicines': medicines,
                'doctor_info': doctor_info,
                'total_medicines': len(medicines)
            }

            logger.info(f"Successfully processed prescription. Found {len(medicines)} medicines")
            return result

        except Exception as e:
            logger.error(f"Error processing prescription: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'extracted_text': '',
                'medicines': [],
                'doctor_info': {}
            }

    def validate_prescription(self, prescription_data: Dict) -> Dict:
        """Validate extracted prescription data"""
        validation = {
            'is_valid': True,
            'errors': [],
            'warnings': []
        }

        # Check if any medicines were found
        if not prescription_data.get('medicines'):
            validation['errors'].append('No medicines found in prescription')
            validation['is_valid'] = False

        # Check for doctor information
        if not prescription_data.get('doctor_info', {}).get('doctor_name'):
            validation['warnings'].append('Doctor name not found')

        # Validate each medicine
        for i, medicine in enumerate(prescription_data.get('medicines', [])):
            if not medicine.get('name'):
                validation['errors'].append(f'Medicine {i+1}: Name is missing')
                validation['is_valid'] = False

            if not medicine.get('dosage'):
                validation['warnings'].append(f'Medicine {i+1} ({medicine.get("name", "Unknown")}): Dosage information missing')

        return validation

# Helper function for testing
def test_ocr():
    """Test function for OCR module"""
    ocr = PrescriptionOCR()

    # Test with a sample prescription
    sample_text = """
    Dr. John Smith
    Reg# MED12345
    City Hospital
    Date: 15/03/2024

    Patient: Jane Doe
    Age: 35

    Rx:
    1. Tab Paracetamol 500mg - Twice daily after food x 5 days
    2. Cap Amoxicillin 250mg - Three times a day x 7 days
    3. Syp Cough Relief 5ml - Twice daily x 3 days
    """

    medicines = ocr.parse_medicines(sample_text)
    doctor_info = ocr.extract_doctor_info(sample_text)

    print("Extracted Medicines:", json.dumps(medicines, indent=2))
    print("Doctor Info:", json.dumps(doctor_info, indent=2))

if __name__ == "__main__":
    test_ocr()