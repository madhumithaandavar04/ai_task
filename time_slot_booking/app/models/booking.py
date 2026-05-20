import uuid
class Booking:
    """Booking for a specific resource and time slot."""
    def __init__(self,resource_id,start_time,end_time,user_id,priority):
        """Initializes a booking, auto generates a unique ID, and tracks its details.
        Args: resource_id (str), start_time (datetime), end_time (datetime), user_id (str), priority (int).
        Returns: None.
        """
        self.booking_id=uuid.uuid4()
        self.resource_id = resource_id
        self.start_time = start_time
        self.end_time = end_time
        self.user_id = user_id
        self.priority=priority

    def __lt__(self,other):
        """Allows bookings to be compare and sort based on their start times.
        Args: other (Booking).
        Returns: True if this booking starts earlier than the other, otherwise False.
        """
        return self.start_time<other.start_time
    
    def __str__(self):
        """Returns a formatted, readable summary string of the booking's details.
        Args: None.
        Returns: A multi-line summary string."""
        return f"Booking id :{self.booking_id}\nTiming:[{self.start_time.strftime('%c')}-{self.end_time.strftime('%c')}]\nResource Id:{self.resource_id}\nUser:{self.user_id}\nPriority:{self.priority}"
    
    
    