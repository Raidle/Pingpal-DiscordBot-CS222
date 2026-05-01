from datetime import datetime
 
 
def format_datetime(dt: datetime) -> str:
    """
    Turns a datetime into a readable string for Discord messages.
    Example: datetime(2026, 5, 1, 14, 30) → "Thu May 01 at 2:30 PM"
    """
    return dt.strftime("%a %b %d at %I:%M %p")
 
 
def chunk_lines(lines: list, max_length: int = 1900) -> list:
    """
    Discord messages have a 2000 character limit.
    This splits a list of lines into chunks that each fit under max_length.
    
    Example:
        lines = ["line1", "line2", ..., "line50"]
        chunks = chunk_lines(lines)
        for chunk in chunks:
            await ctx.send(chunk)   # safe to send each chunk
    """
    chunks = []
    current = ""
 
    for line in lines:
        # +1 for the newline we add when joining
        if len(current) + len(line) + 1 > max_length:
            chunks.append(current)
            current = line
        else:
            current = current + "\n" + line if current else line
 
    if current:
        chunks.append(current)
 
    return chunks