from langchain.tools import tool
from typing import List
from calenderApp.services.authenticate import get_calendar_service
from .freeBusy import get_freeBusy,get_free_slots,merge_slot

@tool(name_or_callable="CheckAvailability")
def check_availability(
    attendees:list[str],
    date:str,
    duration_minutes:int,
    )-> list[str]:
    """Check Google Calendar availability for a person or group of people on a specific date.
    Args:
        attendees (list): List of email addresses of attendees
        date (str): Date for the meeting in YYYY-MM-DD format
        duration_minutes (int): Duration of the meeting in minutes
    returns:
        str: Available time slots for the meeting
    """

    service=get_calendar_service()
    busy_list=[]
    for attendee in attendees:
        list1=get_freeBusy(service,attendee,date)
        busy_list.append(list1)
    final_list=merge_slot(busy_list)
    free_slots=get_free_slots(final_list,date,duration_minutes)
    return free_slots


    




