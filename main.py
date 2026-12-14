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


def check_operator_col(operator):
    if operator not in special_operators:
        colour = operator_colours[operator]
        return f"[bold {colour}]{operator}[/bold {colour}]"
    else:
        if operator == "Gatwick Express":
            return f"[bold #e31220]Gatwick[/bold #e31220] [bold #ffffff]Express[/bold #ffffff]"



code = input("enter station CRS code: ")
train_board = requests.get("https://data.rtt.io/gb-nr/location", headers=headers, params={"code": code, "timeWindow": 20}, timeout=10)

services = train_board.json()['services']

departures = []
arrivals = []

for train in services:
    departure = False
    arrival = False
    
    origin = train['origin'][0]['location']['description']
    destination = train['destination'][0]['location']['description']
    operator = train['scheduleMetadata']['operator']['name']
    if "departure" in train['temporalData'].keys():
        dep = train['temporalData']['departure']
        actual_dep_time = dep.get('realTimeForecast', dep['scheduleAdvertised'])[11:16]
        departure = True
    if "arrival" in train['temporalData'].keys():
        arr = train['temporalData']['arrival']
        actual_arr_time = arr.get('realTimeForecast', arr['scheduleAdvertised'])[11:16]
        arrival = True

    operator_styled = check_operator_col(operator)
    console.print(operator_styled, end="")
    print(f" {origin} -> {destination} ")
    
    if arrival:
        print(f"Arrival: {actual_arr_time}")
    if departure:
        print(f"Departure: {actual_dep_time}")

    print("")

