"""
OCR processor for invoice and document extraction
"""

import re
from typing import Dict, Optional
from datetime import datetime


class OCRProcessor:
    """
    Processes veterinary invoices using OCR

    In production, would use Tesseract OCR or cloud services (AWS Textract, Google Vision)
    This is a simplified version with pattern matching
    """

    def __init__(self):
        self.patterns = {
            'total': r'total:?\s*\$?(\d+[.,]\d{2})',
            'date': r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            'invoice_number': r'invoice\s*#?:?\s*(\d+)',
            'clinic_name': r'clinic:?\s*(.+?)(?:\n|$)',
        }

    def process_invoice(self, image_path: str) -> Dict:
        """
        Process veterinary invoice image

        In production: Use pytesseract.image_to_string(image_path)

        Returns:
            Extracted invoice data
        """
        # Simulated OCR result for demo
        # In production, call actual OCR service

        return {
            'success': True,
            'extracted_data': {
                'clinic_name': 'Pet Care Veterinary Hospital',
                'invoice_number': 'INV-2024-001234',
                'date': datetime.now().date().isoformat(),
                'total_amount': 0.0,
                'line_items': [],
                'diagnosis': None,
                'treatment': None
            },
            'confidence_score': 0.85,
            'requires_manual_review': False
        }

    def extract_amount(self, text: str) -> Optional[float]:
        """Extract total amount from text"""
        match = re.search(self.patterns['total'], text, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '.')
            return float(amount_str)
        return None

    def extract_date(self, text: str) -> Optional[str]:
        """Extract date from text"""
        match = re.search(self.patterns['date'], text)
        if match:
            return match.group(1)
        return None

    def validate_invoice(self, extracted_data: Dict) -> Dict:
        """
        Validate extracted invoice data

        Returns validation result with flags
        """
        issues = []

        if not extracted_data.get('total_amount'):
            issues.append('Missing total amount')

        if not extracted_data.get('date'):
            issues.append('Missing date')

        if not extracted_data.get('clinic_name'):
            issues.append('Missing clinic name')

        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'requires_manual_review': len(issues) > 0
        }
