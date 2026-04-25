import re
from datetime import datetime, timedelta
from typing import Tuple, Optional

def parse_reminder(text: str) -> Tuple[Optional[datetime], Optional[str]]:
    """
    Parse user reminder input to extract time and message
    
    Currently supported formats:
    - "in X [minutes/hours/days], message"
    - "at HH:MM[AM/PM], message"
    - "tomorrow at HH:MM, message"
    - "this/next [day], message" or "this/next [day] at HH:MM, message"
    - "M/D or M/D/YYYY, message" or "M/D at HH:MM, message"
    - "message at HH:MM"
    - "message in X minutes"
    
    Arguments:
        text: User input text in bot call
        
    Returns:
        Tuple of (reminder_datetime, reminder_message)
        Returns (None, None) if parsing fails or other unusual error
    """
    
    if not text or not text.strip():
        return None, None
    
    text = text.strip()
    reminder_time = None
    reminder_message = None
    
    # parse for relative time (in X minutes/hours/days)
    relative_match = re.search(
        r'\bin\s+(\d+)\s+(minutes?|hours?|days?)\b',
        text,
        re.IGNORECASE
    )
    
    if relative_match:
        amount = int(relative_match.group(1))
        unit = relative_match.group(2).lower()
        
        if 'minute' in unit:
            reminder_time = datetime.now() + timedelta(minutes=amount)
        elif 'hour' in unit:
            reminder_time = datetime.now() + timedelta(hours=amount)
        elif 'day' in unit:
            reminder_time = datetime.now() + timedelta(days=amount)
        
        reminder_message = re.sub(
            r'\bin\s+\d+\s+(minutes?|hours?|days?)[,\s]*',
            '',
            text,
            flags=re.IGNORECASE
        ).strip()
        
        return reminder_time, reminder_message or text