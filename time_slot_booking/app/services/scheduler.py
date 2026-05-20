from bisect import bisect_left
from  app.utils.parse_time import parse_time
from app.models.booking import Booking
from datetime import datetime
class ABCServicesSystem:
    """A system to book resources, manage schedules, and handle time clashes."""
    def __init__(self):
        """Sets up empty storage structures for room schedules and booking IDs."""
        self._resources={}
        self._booking_map={}

    def _has_overlap(self, start, end, sorted_bookings, priority=1):
        """Checks if a time slot is taken, kicking out lower priority bookings if needed.

        Args: start, end (datetime), sorted_bookings (list), priority (int).
        Returns: Conflicting Booking object if blocked, or None if clear.
        """
        # find insertion position
        index = bisect_left(sorted_bookings, start, key=lambda x: x.start_time)
        #check neighbors
        i = max(0, index - 1)
        
        while i < len(sorted_bookings):
            existing = sorted_bookings[i]
            if existing.start_time >= end:
                break
            if start < existing.end_time and end > existing.start_time:
                if priority > existing.priority:
                    print(f"Priority Override: Cancelling {existing.booking_id}")
                    self.cancel_booking(existing.booking_id)
                    return self._has_overlap(start, end, sorted_bookings, priority)
                else:
                    return existing       
            i += 1
        return None

    def suggest_next_available(self,resource_id,start,end):
        """Finds the next closest time gap where the requested booking will fit.

        Args: resource_id (str), start (datetime), end (datetime).
        Returns: The next available start time (datetime).
        """
        schedule=self._resources.get(resource_id,[])
        if not schedule:
            return start
        duration=end-start
        index=bisect_left(schedule,start,key=lambda x:x.start_time)
        current_attempt=start
        for i in range(max(0, index - 1), len(schedule)):
            booking=schedule[i]
            if booking.start_time>=current_attempt+duration:
                return current_attempt
            current_attempt=max(current_attempt,booking.end_time)
        return current_attempt
          
    def create_booking(self,resource_id,start,end,user_id,priority):
        """Saves a new booking if the time is valid and there are no scheduling conflicts.

        Args: resource_id (str), start (datetime), end (datetime), user_id (str), priority (int).
        Returns: A success message string with the new booking ID.
        """
        if start<datetime.now() or end<datetime.now():
            print(datetime.now())
            print(start)
            print(end)
            raise ValueError("Start time and end time must not be past")
        if start>=end:
            raise ValueError("Start time must be before end time")
        if resource_id not in self._resources:
          self._resources[resource_id] = []
        schedule=self._resources[resource_id]
        conflict=self._has_overlap(start,end,schedule,priority)
        if conflict:
            suggestion=self.suggest_next_available(resource_id,start,end)
            raise Exception(f"Conflict with {conflict.booking_id} \n suggestion: {suggestion}")
        new_booking=Booking(resource_id,start,end,user_id,priority)
        index=bisect_left(schedule,new_booking)
        schedule.insert(index,new_booking)
        self._booking_map[new_booking.booking_id]=new_booking
        return f"Resource {resource_id} Booked Successfully. your booking id is {new_booking.booking_id}"
    
    def reschedule_booking(self,booking_id,new_start,new_end):
        """Changes the time of an existing booking if the new slot is free.

        Args: booking_id (str), new_start (str/datetime), new_end (str/datetime).
        Returns: A string indicating update success or conflict failure.
        """
        if booking_id not in self._booking_map:
            raise Exception("Booking not found")
        original_booking=self._booking_map[booking_id]
        schedule=self._resources[original_booking.resource_id]       

        if not new_start:
            new_start=original_booking.start_time
        if not new_end:
            new_end=original_booking.end_time
        new_start = parse_time(new_start)
        new_end = parse_time(new_end)    
        if new_start<datetime.now() or new_end<datetime.now():
            raise ValueError("Start time and end time must not be past")    
        if new_start>=new_end:
            raise ValueError("Invalid new time range")
        schedule.remove(original_booking)
        conflict=self._has_overlap(new_start,new_end,schedule)
        if not conflict:
            original_booking.start_time=new_start
            original_booking.end_time=new_end
            index=bisect_left(schedule,original_booking)
            schedule.insert(index,original_booking)
            return f"Booking {booking_id} updated."
        return f"Update failed: Conflicts with {conflict.booking_id}"
    
    def cancel_booking(self,booking_id):
        """Deletes a booking and removes it entirely from the system.

        Args: booking_id (str).
        Returns: A success message string.
        """
        if booking_id not in self._booking_map:
            raise Exception("Booking id not found")
        booking=self._booking_map[booking_id]
        self._resources[booking.resource_id].remove(booking)
        del self._booking_map[booking_id]
        return "Booking successfully cancelled."
    
    def get_resource_schedule(self,resource_id):
        """Gets a list of all sorted bookings for one a resource.
        
        Args: resource_id (str).
        Returns: A list of sorted Booking objects.
        """
        if resource_id not in self._resources:
             raise Exception("Resource not exist.")
        return self._resources[resource_id]
    
    def get_all_bookings(self):
        """Returns every single booking currently saved in the entire system.
        
        Args: None.
        Returns: A list of all Booking objects, or a string message if empty.
        """
        if not self._booking_map:
            return f"No bookings found in the system."
        return list(self._booking_map.values())
 
    def get_bookings_in_range(self,start,end):
        """Finds all bookings across all resources that fall within a specific time range.
        
        Args: start (datetime), end (datetime).
        Returns: A list of Booking objects overlapping the time range.
        """
        result=[]
        for resource_id,schedule in self._resources.items():
            index=bisect_left(schedule,start,key=lambda x:x.start_time)
             
            while index<len(schedule):
                booking=schedule[index]
                if booking.start_time>=end:
                    break
                if(booking.start_time<end and booking.end_time>start):
                    result.append(booking)
                index+=1
        return result

