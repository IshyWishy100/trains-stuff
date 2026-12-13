import requests

request_token = "xxx"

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