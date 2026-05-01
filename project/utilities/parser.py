import re
from datetime import datetime, timedelta
from typing import Tuple, Optional

# day of week mapping
DAYS_OF_WEEK = {
    'monday': 0, 'monday': 0,
    'tuesday': 1, 'tuesday': 1,
    'wednesday': 2, 'wednesday': 2,
    'thursday': 3, 'thursday': 3,
    'friday': 4, 'friday': 4,
    'saturday': 5, 'saturday': 5,
    'sunday': 6, 'sunday': 6,
    'mon': 0, 'tue': 1, 'wed': 2, 'thu': 3, 'fri': 4, 'sat': 5, 'sun': 6,
}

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
        r'\bin\s+(\d+)\s+(seconds?|minutes?|hours?|days?)\b',  # ← add seconds?
        text,
        re.IGNORECASE
    )

    if relative_match:
        amount = int(relative_match.group(1))
        unit = relative_match.group(2).lower()

        if 'second' in unit:                                   # ← add this block
            reminder_time = datetime.now() + timedelta(seconds=amount)
        elif 'minute' in unit:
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
    
    # parsing for standard form date (M/D, M/D/YYYY, MM/DD, etc.)
    date_match = re.search(
        r'\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b',
        text
    )
    
    if date_match:
        month = int(date_match.group(1))
        day = int(date_match.group(2))
        year = int(date_match.group(3)) if date_match.group(3) else datetime.now().year
        
        # handle informal year dating (10/29/25)
        if year < 100:
            year += 2000 if year < 50 else 1900
        
        try:
            # try to create the date
            base_date = datetime(year, month, day)
            
            # time check
            time_match = re.search(
                r'at\s+(\d{1,2}):(\d{2})\s*(am|pm|AM|PM)?',
                text
            )
            
            if time_match:
                hour = int(time_match.group(1))
                minute = int(time_match.group(2))
                meridiem = time_match.group(3)
                
                if meridiem and meridiem.lower() == 'pm' and hour != 12:
                    hour += 12
                elif meridiem and meridiem.lower() == 'am' and hour == 12:
                    hour = 0
                
                reminder_time = base_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
            else:
                # default to noon if no time specified
                reminder_time = base_date.replace(hour=12, minute=0, second=0, microsecond=0)
            
            # message search
            reminder_message = re.sub(
                r'\d{1,2}/\d{1,2}(?:/\d{2,4})?(?:\s*at\s+\d{1,2}:\d{2}\s*(?:am|pm|AM|PM)?)?[,\s]*',
                '',
                text
            ).strip()
            
            return reminder_time, reminder_message or text
        except ValueError:
            pass  # invalid date, try other patterns
    
    # Try "this/next [day] at [time]" pattern
    day_match = re.search(
        r'\b(this|next)\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday|mon|tue|wed|thu|fri|sat|sun)\b',
        text,
        re.IGNORECASE
    )
    
    if day_match:
        modifier = day_match.group(1).lower()
        day_name = day_match.group(2).lower()
        
        # get target day (0=monday, 6=sunday)
        target_day = DAYS_OF_WEEK.get(day_name)
        if target_day is None:
            return None, None
        
        today = datetime.now()
        current_day = today.weekday()
        
        # calculate added days
        if modifier == 'this':
            days_ahead = (target_day - current_day) % 7
            if days_ahead == 0:  # Today
                days_ahead = 0
        else:  # next
            days_ahead = (target_day - current_day) % 7
            if days_ahead == 0:  # same day as when message observed
                days_ahead = 7
            elif days_ahead < 0:  # already happened in week, move to next
                days_ahead += 7
        
        target_date = today + timedelta(days=days_ahead)
        
        # check for time
        time_match = re.search(
            r'at\s+(\d{1,2}):(\d{2})\s*(am|pm|AM|PM)?',
            text
        )
        
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2))
            meridiem = time_match.group(3)
            
            if meridiem and meridiem.lower() == 'pm' and hour != 12:
                hour += 12
            elif meridiem and meridiem.lower() == 'am' and hour == 12:
                hour = 0
            
            reminder_time = target_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
        else:
            # default to noon
            reminder_time = target_date.replace(hour=12, minute=0, second=0, microsecond=0)
        
        # message search
        reminder_message = re.sub(
            r'(this|next)\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday|mon|tue|wed|thu|fri|sat|sun)(?:\s*at\s+\d{1,2}:\d{2}\s*(?:am|pm|AM|PM)?)?[,\s]*',
            '',
            text,
            flags=re.IGNORECASE
        ).strip()
        
        return reminder_time, reminder_message or text
    
    # looking for absolute time (at HH:MM or HH:MM AM/PM)
    time_match = re.search(
        r'\b(at\s+)?(\d{1,2}):(\d{2})\s*(am|pm|AM|PM)?\b',
        text
    )
    
    if time_match:
        hour = int(time_match.group(2))
        minute = int(time_match.group(3))
        meridiem = time_match.group(4)
        
        if meridiem and meridiem.lower() == 'pm' and hour != 12:
            hour += 12
        elif meridiem and meridiem.lower() == 'am' and hour == 12:
            hour = 0
        
        reminder_time = datetime.now().replace(
            hour=hour,
            minute=minute,
            second=0,
            microsecond=0
        )
        
        if reminder_time < datetime.now():
            reminder_time += timedelta(days=1)
        
        reminder_message = re.sub(
            r'(at\s+)?\d{1,2}:\d{2}\s*(am|pm|AM|PM)?[,\s]*',
            '',
            text
        ).strip()
        
        return reminder_time, reminder_message or text
    
    # tomorrow pattern
    tomorrow_match = re.search(
        r'\btomorrow\s+at\s+(\d{1,2}):(\d{2})\s*(am|pm|AM|PM)?\b',
        text,
        re.IGNORECASE
    )
    
    if tomorrow_match:
        hour = int(tomorrow_match.group(1))
        minute = int(tomorrow_match.group(2))
        meridiem = tomorrow_match.group(3)
        
        if meridiem and meridiem.lower() == 'pm' and hour != 12:
            hour += 12
        elif meridiem and meridiem.lower() == 'am' and hour == 12:
            hour = 0
        
        reminder_time = (datetime.now() + timedelta(days=1)).replace(
            hour=hour,
            minute=minute,
            second=0,
            microsecond=0
        )
        
        reminder_message = re.sub(
            r'tomorrow\s+at\s+\d{1,2}:\d{2}\s*(am|pm|AM|PM)?[,\s]*',
            '',
            text,
            flags=re.IGNORECASE
        ).strip()
        
        return reminder_time, reminder_message or text
    
    # when no time found, use default (1 hour ahead)
    if not reminder_time:
        reminder_time = datetime.now() + timedelta(hours=1)
        reminder_message = text
    
    return reminder_time, reminder_message or text