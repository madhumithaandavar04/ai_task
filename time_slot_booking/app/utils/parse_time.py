from datetime import datetime
def parse_time(time_str):
    """Parse string into a datetime object.
       Raise ValueError if the string doesn't match the expected format.
    """
    try:
        return datetime.strptime(time_str, "%Y-%m-%d %H:%M")
    except ValueError:
        raise Exception("Invalid format! Please use YYYY-MM-DD HH:MM")
        