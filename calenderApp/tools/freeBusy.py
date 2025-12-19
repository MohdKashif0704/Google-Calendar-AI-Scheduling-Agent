from datetime import datetime, time, timedelta, timezone

def get_freeBusy(service,email,date):
    date_start = f"{date}T00:00:00Z"
    date_end   = f"{date}T23:59:59Z"
    body={
        "timeMin":date_start,
        "timeMax":date_end,
        "timeZone":"Asia/Kolkata",
        "items":[{"id":email}],
    }
    result=service.freebusy().query(body=body).execute()
    return result['calendars'][email]['busy']

def merge_slot(listBusy):
    merged=[]
    busy=[
        (b['start'],b['end']) 
        for temp in listBusy
        for b in temp
        ]
    busy.sort(key=lambda x:x[0])
    for start,end in busy:
        if not merged:
            merged.append(busy[0])
        else:
            last_start,last_end = merged[-1]
            if start <= last_end:
                merged[-1]=(last_start,max(last_end,end))
            else:
                merged.append((start,end))
    return merged
    

def get_free_slots(busyList, date, duration_minutes):
    if busyList is None:
        busyList = []

    ist = timezone(timedelta(hours=5, minutes=30))
    date_obj = datetime.fromisoformat(date)

    day_start_ist = datetime.combine(date_obj, time(9, 0), tzinfo=ist)
    day_end_ist   = datetime.combine(date_obj, time(18, 0), tzinfo=ist)

    day_start = day_start_ist.astimezone(timezone.utc)
    day_end   = day_end_ist.astimezone(timezone.utc)

    last_end = day_start
    free_slots = []

    for start_str, end_str in busyList:
        start = datetime.fromisoformat(start_str.replace("Z", "+00:00")).astimezone(timezone.utc)
        end   = datetime.fromisoformat(end_str.replace("Z", "+00:00")).astimezone(timezone.utc)

        if (start - last_end).total_seconds() >= duration_minutes * 60:
            slot_time_ist = last_end.astimezone(ist)
            free_slots.append(slot_time_ist.strftime("%H:%M"))

        last_end = max(last_end, end)

    if (day_end - last_end).total_seconds() >= duration_minutes * 60:
        slot_time_ist = last_end.astimezone(ist)
        free_slots.append(slot_time_ist.strftime("%H:%M"))

    return free_slots

