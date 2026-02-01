import re
from datetime import datetime, timedelta
import random

class KurdishNLP:
    """
    Handles natural language processing for Kurdish (Sorani).
    Enhanced with advanced understanding and context awareness.
    """

    # Mappings
    DAYS = {
        'یەکشەممە': 6, 'دووشەممە': 0, 'سێشەممە': 1,
        'چوارشەممە': 2, 'پێنجشەممە': 3, 'هەینی': 4, 'شەممە': 5
    }

    NUMBERS_AR_TO_EN = {
        '٠': '0', '١': '1', '٢': '2', '٣': '3', '٤': '4',
        '٥': '5', '٦': '6', '٧': '7', '٨': '8', '٩': '9'
    }

    # Enhanced: Kurdish number words
    KURDISH_NUMBERS = {
        'یەک': 1, 'دوو': 2, 'سێ': 3, 'چوار': 4, 'پێنج': 5,
        'شەش': 6, 'حەوت': 7, 'هەشت': 8, 'نۆ': 9, 'دە': 10,
        'یازدە': 11, 'دوازدە': 12, 'سێزدە': 13, 'چواردە': 14,
        'پازدە': 15, 'شازدە': 16, 'حەڤدە': 17, 'هەژدە': 18,
        'نۆزدە': 19, 'بیست': 20
    }

    # Enhanced: Time indicators
    TIME_INDICATORS = {
        'بەیانی': 'morning',
        'نیوەڕۆ': 'noon',
        'ئێوارە': 'evening',
        'شەو': 'night',
        'دواینیوەڕۆ': 'afternoon'
    }

    # Enhanced: Relative dates
    DATE_PATTERNS = {
        'ئەمڕۆ': 0,
        'ئەمشەو': 0,
        'سبەینێ': 1,
        'دواسبەینێ': 2,
        'پاسبەینێ': 2,
        'دوێنێ': -1,
        'پارێز': -2
    }

    # Enhanced: Emotion keywords
    EMOTIONS = {
        'positive': ['سوپاس', 'زۆر باش', 'بەڕێز', 'خۆش', 'پیرۆز', 'گیان', 'ئازیز'],
        'negative': ['نەخێر', 'ناخۆش', 'خەفەت', 'نارەحەت', 'هەڵە', 'نایە'],
        'urgent': ['خێرا', 'لەو کاتەدا', 'زوو', 'فریاکەوتن', 'گرنگ'],
        'questions': ['چۆن', 'کەی', 'چی', 'بۆچی', 'کوێ', 'کێ']
    }

    @staticmethod
    def normalize_numbers(text: str) -> str:
        """Converts Eastern Arabic numerals to Western."""
        for k, v in KurdishNLP.NUMBERS_AR_TO_EN.items():
            text = text.replace(k, v)
        return text

    @staticmethod
    def extract_intent(text: str) -> str:
        """Classifies the user's intent."""
        text = text.lower()
        if any(w in text for w in ['تۆمار', 'حیجز', 'بووک', 'وانە']):
            return 'booking'
        if any(w in text for w in ['قەرز', 'پارە', 'حیساب']):
            return 'finance'
        if any(w in text for w in ['خشتە', 'بەرنامە', 'کەی']):
            return 'schedule'
        if 'admin' in text or 'بەڕێوەبەر' in text:
            return 'admin_login'
        return 'unknown'

    @staticmethod
    def parse_booking_request(text: str) -> dict:
        """
        Extracts date, start time, and end time from text.
        Example: "دەمەوێت بۆ سبەینێ وانە تۆمار بکەم کاتژمێر 3 تا 5"
        Enhanced: Understands Kurdish number words and more patterns
        """
        text = KurdishNLP.normalize_numbers(text)
        today = datetime.now()
        result = {'date': None, 'start': None, 'end': None}

        # Enhanced Date Parsing - multiple patterns
        for pattern, offset in KurdishNLP.DATE_PATTERNS.items():
            if pattern in text:
                result['date'] = (today + timedelta(days=offset)).strftime('%Y-%m-%d')
                break

        # Check for day names (e.g., "دووشەممە" for Monday)
        if not result['date']:
            for day_name, target_weekday in KurdishNLP.DAYS.items():
                if day_name in text:
                    current_weekday = today.weekday()
                    days_ahead = (target_weekday - current_weekday) % 7
                    if days_ahead == 0:
                        days_ahead = 7  # Next week if same day
                    result['date'] = (today + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
                    break

        # Enhanced Time Parsing - Kurdish number words
        for kurd_num, value in KurdishNLP.KURDISH_NUMBERS.items():
            text = text.replace(kurd_num, str(value))

        # Multiple time patterns
        patterns = [
            r'(\d{1,2})[:\.]?(\d{2})?\s*(?:تا|بۆ|هەتا|-)\s*(\d{1,2})[:\.]?(\d{2})?',  # 3 تا 5
            r'(?:کات|کاتژمێر|سەعات)\s*(\d{1,2})\s*(?:تا|بۆ|هەتا)\s*(\d{1,2})',  # کاتژمێر 3 تا 5
            r'لە\s*(\d{1,2})\s*(?:بۆ|تا|هەتا)\s*(\d{1,2})'  # لە 3 بۆ 5
        ]

        time_found = False
        for pattern in patterns:
            time_pattern = re.search(pattern, text)
            if time_pattern:
                try:
                    h1 = int(time_pattern.group(1))
                    h2_group = 3 if len(time_pattern.groups()) >= 3 else 2
                    h2 = int(time_pattern.group(h2_group))

                    # Smart time conversion based on context
                    if 'بەیانی' in text:
                        if h1 < 12: h1 = h1 if h1 >= 6 else h1 + 6
                        if h2 < 12: h2 = h2 if h2 >= 6 else h2 + 6
                    elif 'ئێوارە' in text or 'شەو' in text:
                        if h1 < 12: h1 += 12
                        if h2 < 12: h2 += 12
                    else:
                        # Default: if < 8 assume PM
                        if h1 < 8: h1 += 12
                        if h2 < 8: h2 += 12

                    result['start'] = f"{h1:02d}:00"
                    result['end'] = f"{h2:02d}:00"
                    time_found = True
                    break
                except:
                    continue

        return result

    @staticmethod
    def detect_emotion(text: str) -> str:
        """Detects emotional tone of message"""
        text_lower = text.lower()
        for emotion, keywords in KurdishNLP.EMOTIONS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    return emotion
        return 'neutral'

    @staticmethod
    def detect_urgency(text: str) -> bool:
        """Checks if message is urgent"""
        urgent_words = KurdishNLP.EMOTIONS['urgent']
        text_lower = text.lower()
        return any(word in text_lower for word in urgent_words)

    @staticmethod
    def extract_teacher_subject(text: str) -> str:
        """Extracts subject from text like 'من مامۆستای ئینگلیزیم'"""
        patterns = [
            r'مامۆستای\s+(\w+)',
            r'وانەی\s+(\w+)',
            r'(?:English|ئینگلیزی)',
            r'(?:Math|ماس|بیرکاری)',
            r'(?:Kurdish|کوردی)',
            r'(?:Arabic|عەرەبی)',
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1) if match.groups() else match.group(0)
        return None