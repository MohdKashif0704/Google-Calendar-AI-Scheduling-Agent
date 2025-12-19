from langchain.tools import tool
from calenderApp.services.authenticate import get_calendar_service
from typing import List

@tool(name_or_callable="create_event")
def create_event(
    title:str,
    start_time:str,
    end_time:str,
    description:str="",
    location:str="",
    attendees: List[str]=None,
) -> str:
    """This is used to create calendar event
    Args:
        title (str): The title of the event
        start_time (str): The start time of the event in ISO 8601 format
        end_time (str): The end time of the event in ISO 8601 format
        description (str, optional): The description of the event. Defaults to "".
        location (str, optional): The location of the event. Defaults to "".
    returns:
        str: A confirmation message with event details
    """
    service=get_calendar_service()
    event_body={
        "summary":title,
        "description":description,
        "location":location,
        "start":{
            "dateTime":start_time,
            "timeZone":"Asia/Kolkata",
        },
        "end":{
            "dateTime":end_time,
            "timeZone":"Asia/Kolkata",
        },
        "attendees":[{"email":attendee} for attendee in attendees],
        "reminder":{
            "useDefault":True,
        },
    }

    event=service.events().insert(
        calendarId="primary",
        body=event_body,
        sendUpdates="all",
        ).execute()
    return f"Event created: {event.get('htmlLink')}"