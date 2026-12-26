import requests
import configparser
import os
import csv
import json
from datetime import datetime, timedelta

from rich.console import Console
from rich.pretty import pprint
from rich.align import Align
from rich.tree import Tree

from textual.widgets import RichLog, Button, Static, Label, Input, Select, Rule
from textual.containers import Horizontal, Vertical, VerticalScroll, CenterMiddle, Center
from textual.app import App, ComposeResult
from textual.screen import Screen
from textual.theme import Theme
from textual import work

from config import *

with open("operators.csv", "r") as f:
    data = csv.DictReader(f)
    for line in data:
        toc = line['code']
        name = line['long']
        operators.append((name, toc))

stations = []
with open("stations.json", "r") as f:
    content = f.read()
    content = json.loads(content)
    for row in content:
        name = row['name']
        crs = row['crs']
        if (name, crs) in stations:
            pass
        else:
            stations.append((name, crs))

end_string = ""

route_tree = ""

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

main_theme = Theme(name="maintheme", primary="#4a9eff")

class MyApp(App):
    def on_mount(self):
        self.register_theme(main_theme)
        self.theme = "maintheme"
        self.push_screen(MenuScreen())

class StationSideBar(Static):
    DEFAULT_CSS = """
    StationSideBar Label {
        width: 100%;
        color: green;
    }
    """
    
    def compose(self) -> ComposeResult:
        with Vertical():
            #======= CRS and Time Window input field =======
            yield Label(content="Select station and enter time window (max 1439min)", markup=True)
            yield Select(options=stations, prompt="Select station...", id="crs_code")
            yield Input(placeholder="Enter time window...",max_length=4, id="time_win",type="integer")
            with Center():
                yield Button("View Station Board", id="submit-crs", variant="primary") 

    def on_button_pressed(self, event: Button.Pressed) -> None:
        global crs_code, time_win
        if event.button.id == "submit-crs":
            crs_code = self.query_one("#crs_code").value
            time_win = self.query_one("#time_win", Input).value
            self.screen.start_fetch(crs_code, time_win)

class FilterSideBar(Static):
    DEFAULT_CSS = """
        FilterSideBar Label {
            width: 100%;
            color: green;
        }
    
        #filters-header {
            width: 100%;
            color: green;
        }
        """

    def compose(self) -> ComposeResult:
        yield Label(content="Filters", id="filters-header")
        yield Label(content="\nFilter by operator")
        yield Select(options=operators, allow_blank=False, id="operator-to-show")
        yield Label(content="\nFilter by status")
        yield Select(options=status_select_options, allow_blank=False, id="status-to-show")
        yield Label(content="\nFilter by arrival or departure")
        yield Select(options=arr_dep_options, allow_blank=False, id="arr-dep-to-show")
        with Center():
            yield Button("Update filters", id="submit-filters", variant="primary")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "submit-filters":
            global operator_filter, status_filter, arr_dep_filter
            operator_filter = self.query_one("#operator-to-show").value
            status_filter = self.query_one("#status-to-show").value
            arr_dep_filter = self.query_one("#arr-dep-to-show").value

class RouteSideBar(Static):
    DEFAULT_CSS = """
        Label {
            width: 100%;
            color: green;
        }
        """

    def compose(self) -> ComposeResult:
        yield Label(content="Enter train service UID")
        yield Input(placeholder="Enter service UID...", id="uid")
        with Center():
            yield Button("View route", id="submit-uid", variant="primary")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "submit-uid":
            global service_uid
            service_uid = self.query_one("#uid").value
            self.screen.fetch_route(service_uid)
            

class MenuScreen(Screen):
    CSS = """
    Button:focus {
        text-style: bold;
    }

    Button {
        margin: 2;
    }
    """

    AUTO_FOCUS = ""
    
    def compose(self) -> ComposeResult:
        with CenterMiddle():
            yield Button(label="View Station Board",variant="primary",id="station_board")
            yield Button(label="View a Train Route",variant="primary",id="train_route")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "station_board":
            self.app.push_screen(TrainBoard())
        if event.button.id == "train_route":
            self.app.push_screen(TrainRoute())

class TrainRoute(Screen):
    CSS = """
    .with-border {
        border: solid green;
    }

    .dock {
        dock: left;
        width: 36%;
        height: 100%;
    }

    Button:focus {
        text-style: bold;
    }
    """

    AUTO_FOCUS = ""

    def compose(self) -> ComposeResult:
        yield RouteSideBar(classes="with-border dock")
        yield RichLog(highlight=False, markup=True, wrap=True, id="train-route", classes="with-border", auto_scroll=False)

    def on_mount(self) -> None:
        tree_log = self.query_one("#train-route")
        tree_log.styles.background = "black"
        tree_log.write(route_tree)

    @work(thread=True, exclusive=True)
    def fetch_route(self, uid):
        route_tree = fetch_train_data(uid)
        self.app.call_from_thread(self.show_route, route_tree)

    def show_route(self, tree):
        log = self.query_one("#train-route", RichLog)
        log.clear()
        log.write(tree)
        log.loading = False
        log.scroll_home()

class TrainBoard(Screen):
    CSS = """
    .with-border {
        border: solid green;
    }

    .dock {
        dock: left;
        width: 36%;
        height: 100%;
    }

    Button:focus {
        text-style: bold;
    }

    StationSideBar {
        height: 37%;
    }

    FilterSideBar {
        height: 63%;
    }
    """

    AUTO_FOCUS = ""
    
    def compose(self) -> ComposeResult:
        with Vertical(classes="dock"):
            yield StationSideBar(classes="with-border", id="station-sidebar")
            yield FilterSideBar(classes="with-border", id="filter-sidebar")
        yield RichLog(highlight=False, markup=True, wrap=True, id="train-board", classes="with-border", auto_scroll=False)

    def on_mount(self) -> None:
        text_log = self.query_one("#train-board")
        text_log.styles.background = "black"
        text_log.write(end_string)

    def start_fetch(self, crs, window):
        self.query_one("#train-board", RichLog).loading = True
        self.fetch_board(crs, window)

    @work(thread=True, exclusive=True)
    def fetch_board(self, crs, window):
        text = fetch_station_data(crs, window)
        self.app.call_from_thread(self.show_station_data, text)

    def show_station_data(self, text):
        global button_count
        log = self.query_one("#train-board", RichLog)
        log.clear()
        button_count = 0
        for item in text:
            button_count += 1
            if item != "[BUTTON]":
                log.write(item)
            else:
                log.mount(Center(Button(label="Copy ID",variant="primary",id=f"button-{button_count}")))
        log.write(text)
        log.loading = False
        log.scroll_home()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        global button_count
        for i in range(button_count):
            if event.button.id == f"button-{i}":
                self.app.copy_to_clipboard(uid_dict[i])
                self.notify("Train unique identity copied!")
        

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

'''
reqst = requests.get("https://data.rtt.io/rtt/service", headers=headers, params={"uniqueIdentity": "gb-nr:X41136:2026-12-22"}, timeout=10).json()
pprint(reqst)
stops = reqst['service']['locations']
for stop in stops:
    print(stop['location']['description'])

quit()'''

def fetch_train_data(uid):
    try:
        train_route = requests.get("https://data.rtt.io/rtt/service", headers=headers, params={"uniqueIdentity": uid} ,timeout=10).json()
        if train_route == 429:
            return "[bold #e31220]Rate limit exceeded (err:tr)[/bold #e31220]"
    except Exception as e:
        return f"[bold #e31220]Server failed to connect[/bold #e31220]"

    stops_arr = []
    stops = train_route['service']['locations']
    for stop in stops:
        stop_name = stop['location']['description']
        stop_crs = stop['location']['shortCodes']
        stops_arr.append((stop_name, stop_crs))

    route = Tree(stops_arr[0][0])
    for i in range(1, len(stops_arr)):
        route.add(stops_arr[i][0])
    return route


def fetch_station_data(crs, window):
    global uid_dict
    
    uid_dict = {}
    uid_dict_count = 0
    
    try:
        train_board = requests.get("https://data.rtt.io/gb-nr/location", headers=headers, params={"code": crs, "timeWindow": window}, timeout=10)
        if train_board.status_code == 429:
            return "[bold #e31220]Rate limit exceeded (err:tb)[/bold #e31220]"
    except Exception as e:
        return f"[bold #e31220]Server failed to connect[/bold #e31220]"
    

    try:
        services = train_board.json()['services']
        if services.status_code == 429:
            return "[bold #e31220]Rate limit exceeded (err:s)[/bold #e31220]"
    except Exception as e:
        return f"[bold #e31220]No trains found, or invalid CRS code[/bold #e31220]"
    end_string = []


    for train in services:

        if uid_dict_count > 0:
            pass
        else:
            uid_dict_count += 1
        
        departure = False
        arrival = False

        late_arr = False
        early_arr = False
        late_dep = False
        early_dep = False

        #stops = []

        origin = train['origin'][0]['location']['description']
        destination = train['destination'][0]['location']['description']
        operator_code = train['scheduleMetadata']['operator']['code']
        operator_name = train['scheduleMetadata']['operator']['name']
        train_uid = train['scheduleMetadata']['uniqueIdentity']
        '''
        try:
            stops_reqst = requests.get("https://data.rtt.io/rtt/service", headers=headers, timeout=10, params={"uniqueIdentity": train_uid}).json()
            if stops_reqst.status_code == 429:
                return "[bold #e31220]Rate limit exceeded (err:sr)[/bold #e31220]"
        except Exception as e:
            pass

        stops_reqst = stops_reqst['service']['locations']

        for stop in stops_reqst:
            stop_crs = stop['location']['shortCodes'][0]
            stop_name = stop['location']['description']
            stops.append((stop_name, stop_crs))
        '''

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

        #Skips the rest of the code and loop starts next iteration if conditions set by filter do not apply to the current train (based on train operator)
        if operator_filter != "All":
            if operator_filter != operator_code:
                continue
        else:
            pass

        #Skips the rest of the code and loop starts next iteration if conditions set by filter do not apply to the current train (based on timing status)
        match status_filter:
            case "All":
                pass
            case "On Time":
                if (departure and late_dep) or (arrival and late_arr) or cancelled:
                    continue
            case "Delayed":
                if not ((late_dep and departure) or (late_arr and arrival)) or cancelled:
                    continue
            case "Early":
                if not ((departure and early_dep) or (early_arr and arrival)) or cancelled:
                    continue
            case "Cancelled":
                if not cancelled:
                    continue

        #Skips the rest of the code and loop starts next iteration if conditions set by filter do not apply to the current train (based on whether train is an an arrival or a departure)
        match arr_dep_filter:
            case "All":
                pass
            case "Arrival":
                if not arrival:
                    continue
            case "Departure":
                if not departure:
                    continue

        operator_styled = check_operator_col(operator_code, operator_name)
        end_string.append(operator_styled)
        end_string.append( f" {origin} -> {destination} ")
        if (departure and late_dep) or (arrival and late_arr):
            end_string.append("[bold #e31220]Delayed[/bold #e31220]")
        elif cancelled:
            end_string.append("[bold #e31220]Cancelled[/bold #e31220]")
        else:
            end_string.append("[bold #15ff00]On Time[/bold #15ff00]")

        if arrival:
            if late_arr:
                end_string.append("\nArrival: ")
                end_string.append(f"[strike]{str(scheduled_arr_time)[11:16]}[/strike]")
                end_string.append(f"[bold #e31220] {str(actual_arr_time)[11:16]} [/bold #e31220]")
                end_string.append(f"[bold #e31220]({abs(delay_arr)} min late)[/bold #e31220]")
            elif early_arr:
                end_string.append("\nArrival: ")
                end_string.append(f"[strike]{str(scheduled_arr_time)[11:16]}[/strike]")
                end_string.append(f"[bold #15ff00] {str(actual_arr_time)[11:16]} [/bold #15ff00]")
                end_string.append(f"[bold #15ff00]({abs(delay_arr)} min early)[/bold #15ff00]")
            else:
                end_string.append(f"\nArrival: {str(actual_arr_time)[11:16]}")
        if departure:
            if late_dep:
                end_string.append("\nDeparture: ")
                end_string.append(f"[strike]{str(scheduled_dep_time)[11:16]}[/strike]")
                end_string.append(f"[bold #e31220] {str(actual_dep_time)[11:16]} [/bold #e31220]")
                end_string.append(f"[bold #e31220]({abs(delay_dep)} min late)[/bold #e31220]")
            elif early_dep:
                end_string.append("\nDeparture: ")
                end_string.append(f"[strike]{str(scheduled_dep_time)[11:16]}[/strike]")
                end_string.append(f"[bold #15ff00] {str(actual_dep_time)[11:16]} [/bold #15ff00]")
                end_string.append(f"[bold #15ff00]({abs(delay_dep)} min early)[/bold #15ff00]")
            else:
                end_string.append(f"\nDeparture: {str(actual_dep_time)[11:16]}")

        end_string.append(f"\nUnique Identity: {train_uid}")

        uid_dict[uid_dict_count] = train_uid
        
        end_string.append("[BUTTON]")



    if end_string == []:
        return "[bold #e31220]No trains match the selected filters[/bold #e31220]"
    return end_string, uid_dict

app = MyApp()
app.run()