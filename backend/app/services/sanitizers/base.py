from abc import ABC, abstractmethod
from typing import List


class BaseSanitizer(ABC):
    """Base class for all sanitizers."""
    
    def __init__(self, mode: str = "mask"):
        """
        Initialize sanitizer.
        
        Args:
            mode: Sanitization mode - 'mask', 'redact', or 'tokenize'
        """
        self.mode = mode
    
    @abstractmethod
    def sanitize(self, content: bytes, detections: List) -> bytes:
        """
        Sanitize content by applying anonymization to detected PII.
        
        Args:
            content: Original file content
            detections: List of detected PII entities
            
        Returns:
            Sanitized content as bytes
        """
        pass
    
    def apply_anonymization(self, text: str, detection) -> str:
        """
        Apply anonymization to a single PII detection.
        
        Args:
            text: The detected PII text
            detection: The PII detection object
            
        Returns:
            Anonymized text
        """
        if self.mode == "redact":
            return self._redact(text, detection)
        elif self.mode == "tokenize":
            return self._tokenize(text, detection)
        else:  # mask
            return self._mask(text, detection)
    
    def _mask(self, text: str, detection) -> str:
        """Mask the PII with partial replacement according to specified rules."""
        entity_type = detection.entity_type
        
        if entity_type == "EMAIL":
            # aa********@g*****.com - mask most of username and domain
            if "@" in text:
                local, domain = text.split("@", 1)
                # Mask username: keep first 2 chars
                if len(local) > 2:
                    masked_local = local[:2] + "*" * (len(local) - 2)
                else:
                    masked_local = local + "*" * (8 - len(local))
                # Mask domain: keep first char and extension
                if "." in domain:
                    domain_parts = domain.rsplit(".", 1)
                    masked_domain = domain_parts[0][0] + "*****" if domain_parts[0] else "*****"
                    return f"{masked_local}@{masked_domain}.{domain_parts[1]}"
                return f"{masked_local}@*****.com"
            return "***"
        
        elif entity_type == "PHONE":
            # +91 9876****** - keep country code and first 4 digits
            digits = ''.join(c for c in text if c.isdigit())
            non_digits = ''.join(c for c in text if not c.isdigit())
            # Check for country code
            if digits.startswith('91') and len(digits) >= 12:
                return f"+91 {digits[2:6]}******"
            elif digits.startswith('1') and len(digits) >= 11:
                return f"+1 {digits[1:5]}******"
            elif len(digits) >= 10:
                return f"{digits[:4]}******"
            return digits[:4] + "*" * (len(digits) - 4) if len(digits) >= 4 else "*" * len(digits)
        
        elif entity_type == "AADHAAR":
            # [REDACTED] - fully redact
            return "[REDACTED]"
        
        elif entity_type == "PAN":
            # [REDACTED] - fully redact
            return "[REDACTED]"
        
        elif entity_type == "PASSPORT":
            # ███████ - fully mask
            return "█" * len(text)
        
        elif entity_type == "IP_ADDRESS":
            # [REDACTED]
            return "[REDACTED]"
        
        elif entity_type == "CREDIT_CARD":
            # ****-****-****-1234 - keep last 4
            digits = ''.join(c for c in text if c.isdigit())
            if len(digits) >= 4:
                return "****-****-****-" + digits[-4:]
            return "****-****-****-****"
        
        elif entity_type == "PERSON_NAME":
            # Keep visible but do not alter - per requirements
            return text
        
        elif entity_type == "DOB":
            # ** March 19** - mask day and year, keep month
            parts = text.split()
            if len(parts) >= 3:
                # Try to identify which part is month
                months = ['January', 'February', 'March', 'April', 'May', 'June', 
                         'July', 'August', 'September', 'October', 'November', 'December',
                         'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
                month_idx = -1
                for i, part in enumerate(parts):
                    if any(m.lower() in part.lower() for m in months):
                        month_idx = i
                        break
                
                if month_idx >= 0:
                    masked_parts = []
                    for i, part in enumerate(parts):
                        if i == month_idx:
                            masked_parts.append(part)  # Keep month
                        elif part.isdigit():
                            if len(part) == 4:  # Year
                                masked_parts.append(part[:2] + "**")
                            else:  # Day
                                masked_parts.append("**")
                        else:
                            masked_parts.append("**")
                    return " ".join(masked_parts)
            # Default: mask first and last parts
            if len(parts) >= 3:
                return "** " + parts[1] + " " + parts[2][:2] + "**"
            return "**/**/****"
        
        elif entity_type == "BANK_ACCOUNT":
            # 5██████ - show only first digit
            digits = ''.join(c for c in text if c.isdigit())
            if len(digits) >= 1:
                return digits[0] + "█" * (len(digits) - 1)
            return "█" * len(text)
        
        elif entity_type == "BANK_NAME":
            # [REDACTED]
            return "[REDACTED]"
        
        elif entity_type == "IFSC":
            # [REDACTED]
            return "[REDACTED]"
        
        elif entity_type == "UPI":
            # [REDACTED]
            return "[REDACTED]"
        
        elif entity_type == "DEVICE_ID":
            # ███████ - mask with blocks
            return "█" * len(text)
        
        elif entity_type in ["FINGERPRINT", "FACE_TEMPLATE"]:
            # [REDACTED]
            return "[REDACTED]"
        
        elif entity_type == "ADDRESS":
            # 21 █████████████ - show partial, redact sensitive
            words = text.split()
            if len(words) > 0:
                # Keep first word (usually house number)
                first_word = words[0]
                return first_word + " " + "█" * (len(text) - len(first_word) - 1)
            return "█" * len(text)
        
        elif entity_type == "ORGANIZATION":
            # Keep visible
            return text
        
        else:
            # Default: [REDACTED]
            return "[REDACTED]"
    
    def _redact(self, text: str, detection) -> str:
        """Redact the PII completely."""
        return f"[REDACTED_{detection.entity_type}]"
    
    def _tokenize(self, text: str, detection) -> str:
        """Replace with a stable token."""
        from app.utils.security import generate_token
        token = generate_token(text)
        return f"[{token}]"
