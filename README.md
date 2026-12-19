# UK Real Time Train Terminal App #

### WHAT IS THIS REPO FOR? ###

This is a repository containing all the code and data used for my real time trains app, built in Python using the Realtime Trains API to get all the train data, then sticking it through a bunch of analysis and formatting etc. to make it look nice in the terminal.
___
### WHAT IS THE APP? ###

This is a CLI app built in Python where you can fetch the train board data for any National Railway station in the UK for up to 23hr 59min into the future. You can also look up the Service UID for any train, and it will show a detailed route plan for that train. It has a fancy layout, fancy colours and even fancier widgets and buttons.
___
### HOW DO I USE IT? ###
At the moment, there is no .exe file... **BUT** once the project is finished, a downloadable executable file will be available. If you want to test it out, the most updated commit *should* be mostly bug-free, but if not then try the most recent commit that works. Or try any older ones. I don't care. 

To run the app, first you need to download the following files:
- `main.py`
- `config.py`
- `operators.csv`
- `stations.json`

Got those downloaded? Good. Now put them in a separate folder, maybe name it something like 'Terminal Train App' or 'Funky Colourul Boxes with Timings and Train Destinations'. Your choice, though. Make sure they are all in the same folder. **The. Same. Folder.**

Nice. Now head over to the [Realtime Trains API](https://api-portal.rtt.io/welcome/) account login portal. Register for a new account if you don't have one already. Verify your email address etc etc. Once signed in, zip on back to the [Realtime Trains API](https://api-portal.rtt.io/welcome/) and press "Request new token". Read and accept the terms and conditions, then press "Request token" again, and it should take you to the API Dashboard. Here, you can view all your API tokens. For now, click on the one you just created.

Welcome to the Token Detais menu! It should look like this screenshot (sensitive info redacted for privacy):
![Redacted Screenshot of Token Details menu](screenshots/setup_instructions/token_details.png)

The thing you want to make a note of is the long string of text in this section here, which has been indicated with some very conveniently placed arrows:
![Redacted close up screenshot of request token](screenshots/setup_instructions/request_token_arrows.png)
Click the copy button to save that long string. This is your 'Request Token', which you will need later. Keep it handy!

Almost there now. Go back to your folder, open `main.py` in a Python-supporting IDE (VSCode, PyCharm, hell even Python IDLE), and run it. Personally, I'd recommend VSCode.

On the first time you run `main.py` on your device/in that folder, the program will ask you to input your Realtime Trains API request token into the terminal. Remember that thing you copied earlier? That was the request token. Ok, now remember. Get it right this first time. Don't screw up the ctrl+v. Come on. You can do this.

...entered it into the terminal?

Grrrreat! As the terminal will spit out, that token is now saved in a trusty file called `token.ini`. It's not a virus. I promise. `token.ini` is a small settings file that the program will read from every time it starts up. So you don't have to lift a finger when it comes to token handling and processing now, that's all covered! 

From here on, the app should be fully functional. As far as I am concerned, the free version of the Realtime Trains API allows for 10 requests per minute, so basically you can either view a station board or a train's route 10 times every minute. Upgrading your token subcription improves the perks, however. Your choice though.
___
### Credits ###
API used for live train and station data: Realtime Trains API (https://www.realtimetrains.com)
Creator of Realtime Trains API: Realtime Trains (https://github.com/realtimetrains)
List of all train operators used by API (operators.csv): nr-reference-data Github Repo, by Realtime Trains (https://github.com/realtimetrains/nr-reference-data/blob/main/operators.csv)

External Python libraries: Textual and Rich, by Will McGugan (https://github.com/willmcgugan)

JSON file of all UK Network Railway Station identifiers (stations.json): nullpixel (https://github.com/nullpixel), AKA Jamie Bishop (https://github.com/jamiebishop)