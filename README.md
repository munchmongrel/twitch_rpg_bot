Contains the bulk of the Python code required to build the server, including all game functions, but you'll need to build the connections to your Twitch. The best options is Streamer.Bot and Nightbot.
Both will allow you to set up a bot that listens for specific commands then send them to a specific HTTP server, in this case the Flask server since it has HTTP handling.
I used URLfetch for this and set up a Pastebin with the IP address of the server since I have a dynamic IP, which worked pretty well.
For example, this would be how I formatted a command on Streamer.Bot:
1. Fetch URL (pastebin link here)
2. Fetch URL (http://%server_ip%:8000/areas?user=%userName%)
3. Twitch Message (%response%)

There is also a local CLI version that just needs an updated folder path in the data.py to function which gives a basic idea of how the game worked, though it is somewhat deprecated, the main Twitch bot is the most recent version.
