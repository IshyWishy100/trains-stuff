import requests
import configparser
import os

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


#code = input("enter station CIS code")
departures = requests.get("https://data.rtt.io/gb-nr/location", headers=headers, params={"code": "VIC"}, timeout=10)

services = departures.json()['services']

for train in services:
    origin = train['origin'][0]['location']['description']
    destination = train['destination'][0]['location']['description']

    print(f"{origin} -> {destination}")