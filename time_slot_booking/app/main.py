from app.services.scheduler import ABCServicesSystem
from app.utils.parse_time import parse_time

def main():
    system=ABCServicesSystem()
    """Runs a command line interface for users to interact with the booking system.
    
    Args: None.
    Returns: None.
    """
    print("-----ABC Services Booking System-----")
    while True:
        print("\n1. Create Booking")
        print("\n2. View Resource Schedule")
        print("\n3. Reschedule Booking")
        print("\n4. Cancel Booking")
        print("\n5. View All bookings")
        print("\n6. View Bookings with time range")                
        print("\n7. Exit")
        choice=input("\nSelect an option:")
        try:
         match choice:
          case '1':
            resource_id=input("Enter Resource: ")
            start_str = input("Start Time (YYYY-MM-DD HH:MM): ")
            end_str = input("End Time (YYYY-MM-DD HH:MM): ")

            start = parse_time(start_str)
            end = parse_time(end_str)
            priority_val = input("Enter priority (eg: 1 for low, 5 for high): ")
            try:
              priority = int(priority_val) if priority_val.strip() else 1
            except ValueError:
              priority = 1
            print(priority)
            msg = system.create_booking(resource_id, start, end, "user 1",priority)
            print(msg)

          case '2':
            resource_id = input("Enter Resource ID: ")
            schedules = system.get_resource_schedule(resource_id)
            print(f"\n--- Schedules for {resource_id} ---")
            for schedule in schedules:
                print(f"ID: {schedule.booking_id} \n From {schedule.start_time.strftime('%c')} To {schedule.end_time.strftime('%c')}")

          case '3':
            booking_id = input("Enter Booking ID to Reschedule: ")
            new_start_str = input("New Start Time (YYYY-MM-DD HH:MM): ")
            new_end_str = input("New End Time (YYYY-MM-DD HH:MM): ")

            msg = system.reschedule_booking(booking_id,new_start_str,new_end_str)
            print(f"{msg}")

          case '4':
            booking_id = input("Enter Booking ID to Cancel: ")
            msg = system.cancel_booking(booking_id)
            print(f"{msg}")

          case '5':
            bookings = system.get_all_bookings()
            print(f"\n--- All bookings ---")
            for booking in bookings:
                print(booking)
   
          case '6':
            start_str = input("Start Time (YYYY-MM-DD HH:MM): ")
            end_str = input("End Time (YYYY-MM-DD HH:MM): ")

            start = parse_time(start_str)
            end = parse_time(end_str)
            bookings = system.get_bookings_in_range(start,end)
            print(f"\n--- Bookings from {start.strftime('%c')} to {end.strftime('%c')} ---\n")
            for booking in bookings:
                print(booking)
          
          case '7':
            print("Exit. Thankyou for using our ABC Services.")
            break
        
          case _:
            print("Invalid selection. Try again.")
        except Exception as e:
            print(e)
        
main()