import requests
import configparser
import os
from rich.console import Console
from datetime import datetime, timedelta
from config import *
import sys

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
            return f"[bold #f5020b]London[/bold #f5020b] [bold #0231d9]Underground[/bold #0231d9]"
        elif code == "XC":
            return f"[bold #e31220]Cross[/bold #e31220] [bold #ffffff]Country[/bold #ffffff]"
        elif code == "XM":
            return f"[bold #0dff00]Christmas[/bold #0dff00] [bold #ff0000]Special[/bold #ff0000]"

def view_train_route():
    #GET TO WORK HERE BOZO
    pass

while True:
    choice = int(input("1) View station board\n2) View a train's route"))
    if choice == 1:
        break
    elif choice == 2:
        view_train_route()
        break
    else:
        print("Invalid option. Try again.")
        continue

time = input("Enter time window: ")
code = input("enter station CRS code: ")
try:
    train_board = requests.get("https://data.rtt.io/gb-nr/location", headers=headers, params={"code": code, "timeWindow": time}, timeout=10)
except Exception as e:
    print("Invalid CRS code!")
    sys.exit()

try:
    services = train_board.json()['services']
    trains_exist = True
except Exception as e:
    print("No trains set to arrive/depart from this station in the selected time window or invalid CRS code!")
    trains_exist = False


departures = []
arrivals = []


if trains_exist:
    for train in services:
        departure = False
        arrival = False

        late_arr = False
        early_arr = False
        late_dep = False
        early_dep = False

        origin = train['origin'][0]['location']['description']
        destination = train['destination'][0]['location']['description']
        operator_code = train['scheduleMetadata']['operator']['code']
        operator_name = train['scheduleMetadata']['operator']['name']


        if "departure" in train['temporalData'].keys():
            dep = train['temporalData']['departure']
            scheduled_dep_time = datetime.fromisoformat(dep['scheduleAdvertised'])
            actual_dep_time = datetime.fromisoformat(dep.get('realtimeForecast', dep['scheduleAdvertised']))
            departure = True
            cancelled = train['temporalData']['departure']['isCancelled']
        if "arrival" in train['temporalData'].keys():
            arr = train['temporalData']['arrival']
            scheduled_arr_time = datetime.fromisoformat(arr['scheduleAdvertised'])
            actual_arr_time = datetime.fromisoformat(arr.get('realtimeForecast', arr['scheduleAdvertised']))
            arrival = True
            cancelled = train['temporalData']['arrival']['isCancelled']

        if arrival:
            tdelta_arr = actual_arr_time - scheduled_arr_time
            delay_arr = int(tdelta_arr.total_seconds() // 60)
            if delay_arr != 0:
                if delay_arr > 0:
                    late_arr = True
                    early_arr = False
                elif delay_arr < 0:
                    early_arr = True
                    late_arr = False
                else:
                    pass

        if departure:
            tdelta_dep = actual_dep_time - scheduled_dep_time
            delay_dep = int(tdelta_dep.total_seconds() // 60)
            if delay_dep != 0:
                if delay_dep > 0:
                    late_dep = True
                    early_dep = False
                elif delay_dep < 0:
                    early_dep = True
                    late_dep = False
                else:
                    pass
        

        operator_styled = check_operator_col(operator_code, operator_name)
        console.print(operator_styled, end="")
        print(f" {origin} -> {destination} ", end="")
        if (departure and late_dep) or (arrival and late_arr):
            console.print("Delayed", style="bold red")
        elif cancelled:
            console.print("Cancelled", style="bold red")
        else:
            console.print("On Time", style="bold green")

        if arrival:
            if late_arr:
                print("Arrival: ", end="")
                console.print(f"{str(scheduled_arr_time)[11:16]}", highlight=False, style="strike", end="")
                console.print(f" {str(actual_arr_time)[11:16]} ", highlight=False, style="bold red", end="")
                console.print(f"({abs(delay_arr)} min late)",highlight=False, style="bold red")
            elif early_arr:
                print("Arrival: ", end="")
                console.print(f"{str(scheduled_arr_time)[11:16]}", highlight=False, style="strike", end="")
                console.print(f" {str(actual_arr_time)[11:16]} ", highlight=False, style="bold green", end="")
                console.print(f"({abs(delay_arr)} min early)", highlight=False, style="bold green")
            else:
                print(f"Arrival: {str(actual_arr_time)[11:16]}")
        if departure:
            if late_dep:
                print("Departure: ", end="")
                console.print(f"{str(scheduled_dep_time)[11:16]}", highlight=False, style="strike", end="")
                console.print(f" {str(actual_dep_time)[11:16]} ", highlight=False, style="bold red", end="")
                console.print(f"({abs(delay_dep)} min late)",highlight=False, style="bold red")
            elif early_dep:
                print("Departure: ", end="")
                console.print(f"{str(scheduled_dep_time)[11:16]}", highlight=False, style="strike", end="")
                console.print(f" {str(actual_dep_time)[11:16]} ", highlight=False, style="bold green", end="")
                console.print(f"({abs(delay_dep)} min early)",highlight=False, style="bold green")
            else:
                print(f"Departure: {str(actual_dep_time)[11:16]}")
        print("")