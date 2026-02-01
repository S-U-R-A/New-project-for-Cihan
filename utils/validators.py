import re

class Validators:
    """
    Centralized validation logic for Kurdistan Studio.
    """
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        Validates Iraqi/Kurdistan phone numbers.
        Accepts: 0750xxxxxxx, +964750xxxxxxx, 750xxxxxxx
        """
        # Remove spaces, dashes
        clean = re.sub(r'[\s\-]', '', phone)
        # Regex for IQ numbers
        pattern = r'^(\+964|00964|0)?(7\d{9})$'
        return bool(re.match(pattern, clean))

    @staticmethod
    def sanitize_phone(phone: str) -> str:
        """Standardizes phone to 07xxxxxxxxx format"""
        clean = re.sub(r'[\s\-]', '', phone)
        match = re.search(r'(7\d{9})$', clean)
        if match:
            return "0" + match.group(1)
        return clean

    @staticmethod
    def validate_pin(pin: str) -> bool:
        """Checks if PIN is 6 digits"""
        return bool(re.match(r'^\d{6}$', pin))

    @staticmethod
    def validate_name(name: str) -> bool:
        """Checks if name is valid Kurdish/English (min 2 chars)"""
        return len(name.strip()) >= 2