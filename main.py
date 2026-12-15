import requests
import configparser
import os
from rich.console import Console

from config import *

console = Console()

config = configparser.ConfigParser()

if os.path.exists("token.ini"):
    config.read("token.ini")
    request_token = config["Token"]["token"]
else:
    request_token = input("Please enter your request token.\n> ")
    with open("token.ini", "w") as f:
        f.write("[Token]\n")
        f.write(f"token: {request_token}")
    print("Request token saved in file token.ini!")

headers = {"Authorization": f"Bearer {request_token}"}

response = requests.get("https://data.rtt.io/api/get_access_token", headers=headers, timeout=10)
access_token = response.json()['token']

headers = {"Authorization": f"Bearer {access_token}"}


def check_operator_col(code, name):
    if code not in special_operators:
        colour = operator_colours[code]
        return f"[bold {colour}]{name}[/bold {colour}]"
    else:
        if code == "GX":
            return f"[bold #e31220]Gatwick[/bold #e31220] [bold #ffffff]Express[/bold #ffffff]"
        elif code == "ES":
            return f"[bold #0c4df2]Euro[/bold #0c4df2][bold #ffe600]star[/bold #ffe600]"
        elif code == "FC":
            return f"[bold #0fb5fc]First[/bold #0fb5fc] [bold #0f4afc]Capital[/bold #0f4afc] [bold #9d0ffc]Connect[/bold #9d0ffc]"
        elif code == "GN":
            return f"[bold #9d0ffc]Great[/bold #9d0ffc] [bold #0fb5fc]Northern[/bold #0fb5fc]"
        elif code == "HX":
            return f"[bold #4d0269]Heathrow[/bold #4d0269] [bold #ffffff]Express[/bold #ffffff]"
        elif code == "LE":
            return f"[bold #e31220]Greater[/bold #e31220] [bold #ffffff]Anglia[/bold #ffffff]"
        elif code == "LR":
            return f"[bold #fc7819]Network[/bold #fc7819] [bold #024ca1]Rail[/bold #024ca1]"
        elif code == "LT":
            return f"[bold #f5020b]London[/bold #f5020b] [bold #0231d9]Underground[bold #0231d9]"
        elif code == "XC":
            return f"[bold #e31220]Cross[/bold #e31220] [bold #ffffff]Country[/bold #ffffff]"
        elif code == "XM":
            return f"[bold #0dff00]Christmas[/bold #0dff00] [bold #ff0000]Special[/bold #ff0000]"



time = input("Enter time window: ")
code = input("enter station CRS code: ")
train_board = requests.get("https://data.rtt.io/gb-nr/location", headers=headers, params={"code": code, "timeWindow": time}, timeout=10)

try:
    services = train_board.json()['services']
except Exception as e:
    print("No trains set to arrive/depart from this station in the selected time window!")

departures = []
arrivals = []

for train in services:
    departure = False
    arrival = False
    
    origin = train['origin'][0]['location']['description']
    destination = train['destination'][0]['location']['description']
    operator_code = train['scheduleMetadata']['operator']['code']
    operator_name = train['scheduleMetadata']['operator']['name']
    if "departure" in train['temporalData'].keys():
        dep = train['temporalData']['departure']
        actual_dep_time = dep.get('realTimeForecast', dep['scheduleAdvertised'])[11:16]
        departure = True
    if "arrival" in train['temporalData'].keys():
        arr = train['temporalData']['arrival']
        actual_arr_time = arr.get('realTimeForecast', arr['scheduleAdvertised'])[11:16]
        arrival = True

    operator_styled = check_operator_col(operator_code, operator_name)
    console.print(operator_styled, end="")
    print(f" {origin} -> {destination} ")
    
    if arrival:
        print(f"Arrival: {actual_arr_time}")
    if departure:
        print(f"Departure: {actual_dep_time}")

    print("")

