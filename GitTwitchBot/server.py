# Contains the server that connects to external traffic and handles requests, returns response back result.

from flask import Flask, request
from data import save_song_track, load_access_token, load_discord_access_token
import discord
import threading
import json
import game
import logic
import re
import requests
import data
import library
import tutorial

app = Flask(__name__)

STREAMERBOT_HTTP_HOST = ""
STREAMERBOT_ACTION_NAME = "MessageTwitch"

DISCORD_TOKEN = ""

intents = discord.Intents.default()
intents.message_content = True
discord_client = discord.Client(intents = intents)

#___________________________________Tutorial___________________________________

@app.route('/tutorial', methods = ['GET'])
def start_tutorial():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if user not in game.current_players: return f"{user.capitalize()} is either dead or not a player. Try again when you've fixed that lmao."
    response = tutorial.toggle_tutorial(user)
    return response

@app.before_request
def before_request():
    if request.endpoint in tutorial.steps:
        user = sanitize_general(request.args.get("user"))
        if not user: return f"User is wrong!!!"
        if user in tutorial.players_in_tutorial:
            tutorial.progress_tutorial(user, request.endpoint)

#___________________________________Information Actions___________________________________

@app.route('/players', methods = ['GET'])
def players():
    player_list = ", ".join(game.current_players.keys())
    response = f"Current players: {player_list}"
    return response

@app.route('/graveyard', methods = ['GET'])
def graveyard():
    graveyard_list = ", ".join(game.current_graveyard.keys())
    response = f"Players in graveyard: {graveyard_list}"
    return response

@app.route('/start', methods = ['GET'])
def start():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    response = game.start(user)
    if response == "load":
        if user in game.current_players: return f"{user.capitalize()} save file has already been loaded."
        players_in_town = len(game.current_players) + len(game.current_graveyard)
        if players_in_town >= game.player_limit: return f"Player limit has been reached! ({game.player_limit} players max)"
        player_data = data.load_player(user, "players.txt")
        game.add_player_to_current_players(user, player_data)
        return f"Save file for {user.capitalize()} was successfully loaded."
    return response

@app.route('/quit', methods = ['GET'])
def quit():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.quit(user)
    return response

@app.route('/skills', methods = ['GET'])
def skills():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    response = game.skills(user)
    return response

@app.route('/stats', methods = ['GET'])
def stats():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if user not in game.current_players: return f"{user.capitalize()} is either dead or not a player. Try again when you've fixed that lmao."
    player = game.current_players[user]
    player_stats = f"{user.capitalize()} | Class : {player['class'].capitalize()} | Mastery: {player['mastery'].capitalize()} | HP : {player['hp']} / {library.CLASS_HP_VALUES[player['class']]} | Status Effects : {', '.join(s.capitalize() for s in player['status']) if player['status'] else 'None'}"
    return player_stats

@app.route('/inventory', methods = ['GET'])
def inventory():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if user not in game.current_players: return f"{user.capitalize()} is either dead or not a player. Try again when you've fixed that lmao."
    player = game.current_players[user]
    return f"{user.capitalize()} | Gold : {player['gold']} | Main Hand : {player['main_hand'].capitalize()} | Off Hand : {player['off_hand'].capitalize()} | Armour : {player['armour'].capitalize()} | Bag : {", ".join(f"{item.capitalize()} ({amount})" for item, amount in player["bag"].items()) if player["bag"] else "Empty"}"

@app.route('/class', methods = ['GET'])
def check_class():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if user not in game.current_players: return f"{user.capitalize()} is either dead or not a player. Try again when you've fixed that lmao."
    user_class = game.current_players[user]["class"]
    if user_class == "none": return f"{user.capitalize()} currently does not have a class equipped."
    return f"{user.capitalize()} currently has the {user_class} class equipped. To check class skills, type !skills"

@app.route('/storage', methods = ['GET'])
def storage():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if user not in game.current_players: return f"{user.capitalize()} is either dead or not a player. Try again when you've fixed that lmao."
    if not user in game.current_town["player_houses"]: return f"{user.capitalize()} does not own a house lmao. Come back when you're a little... mmm... RICHER."
    user_storage = game.current_town["player_houses"][user]["storage"]
    return f"{user.capitalize()}'s storage | {', '.join(s.capitalize() for s in user_storage) if user_storage else "Storage empty."}"

@app.route('/classes', methods = ['GET'])
def classes():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if user not in game.current_players: return f"{user.capitalize()} is either dead or not a player. Try again when you've fixed that lmao."
    learned_classes = game.current_players[user]["learned_classes"]
    mastered_classes = game.current_players[user]["mastered_classes"]
    classes_list = ", ".join(c.capitalize() for c in learned_classes) if learned_classes else "None"
    mastery_list = ", ".join(c.capitalize() for c in mastered_classes) if mastered_classes else "None"
    return f"{user.capitalize()} | {classes_list} | {mastery_list}"

#Kill the guide and make a tutorial!!!
@app.route('/guide', methods = ['GET'])
def guide():
    category = sanitize_general(request.args.get("category"))
    if not category: return f"Invalid category."
    response = logic.get_guide_information(category)
    return response

@app.route('/inspect', methods = ['GET'])
def inspect():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target."
    response = game.inspect(user, target)
    return response

@app.route('/search', methods = ['GET'])
def search():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    response = game.search(user, False)
    return response

@app.route('/browse', methods = ['GET'])
def browse():
    user = sanitize_general(request.args.get("user"))
    shop = sanitize_general(request.args.get("shop"))
    if not user or not shop: return "Invalid username."
    response = game.browse(user, shop)
    return response

@app.route('/areas', methods = ['GET'])
def areas():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if not user in game.current_players: return "Bruh you aren't in the game."
    user_location = game.current_players[user]["location"]
    travel_options = logic.get_travel_options(user_location)
    data.update_chat_log(f"{user.capitalize()} is currently at the {user_location} and can travel to the following: {travel_options.capitalize()}")
    return f"{user.capitalize()} is currently at the {user_location} and can travel to the following: {travel_options.capitalize()}"

#___________________________________General Actions___________________________________

@app.route('/read', methods = ['GET'])
def read():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid user, target."
    response = game.read(user, target)
    return response

@app.route('/enter', methods = ['GET'])
def enter():
    user = sanitize_general(request.args.get("user"))
    destination = sanitize_general(request.args.get("destination"))
    if not user or not destination: return "Invalid username or target destination."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.enter(user, destination)
    return response

@app.route('/drop', methods = ['GET'])
def drop():
    user = sanitize_general(request.args.get("user"))
    amount_or_item = sanitize_general(request.args.get("amount_or_item"))
    item_fallback = sanitize_general(request.args.get("item_fallback"))
    if not user or not amount_or_item or not item_fallback: return "Invalid username, item or amount."
    response = game.drop(user, amount_or_item, item_fallback)
    return response

@app.route('/take', methods = ['GET'])
def take():
    user = sanitize_general(request.args.get("user"))
    amount_or_item = sanitize_general(request.args.get("amount_or_item"))
    item_fallback = sanitize_general(request.args.get("item_fallback"))
    if not user or not amount_or_item or not item_fallback: return "Invalid username, item or amount."
    response = game.take(user, amount_or_item, item_fallback)
    return response

@app.route('/store', methods = ['GET'])
def store():
    user = sanitize_general(request.args.get("user"))
    amount_or_item = sanitize_general(request.args.get("amount_or_item"))
    item_fallback = sanitize_general(request.args.get("item_fallback"))
    if not user or not amount_or_item or not item_fallback: return "Invalid username, item or amount."
    response = game.store(user, amount_or_item, item_fallback)
    return response

@app.route('/equip', methods = ['GET'])
def equip():
    user = sanitize_general(request.args.get("user"))
    item = sanitize_general(request.args.get("item"))
    target = sanitize_general(request.args.get("target"))
    if not user or not item or not target: return "Invalid username, item or hand type."
    response = game.equip(user, item, target)
    return response

@app.route('/unequip', methods = ['GET'])
def unequip():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username, item."
    response = game.unequip(user, target)
    return response

@app.route('/craft', methods = ['GET'])
def craft():
    user = sanitize_general(request.args.get("user"))
    item = sanitize_general(request.args.get("item"))
    if not user or not item: return "Invalid username, item."
    response = game.craft(user, item)
    return response

@app.route('/use', methods = ['GET'])
def use():
    user = sanitize_general(request.args.get("user"))
    item = sanitize_general(request.args.get("item"))
    if not user or not item: return "Invalid username, item."
    response = game.use(user, item)
    return response

@app.route('/sleep', methods = ['GET'])
def sleep():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.sleep(user)
    game.add_player_to_cooldown(user, "sleep")
    return response

@app.route('/fish', methods = ['GET'])
def fish():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.fish(user)
    game.add_player_to_cooldown(user, "fish")
    return response

@app.route('/teach', methods = ['GET'])
def teach():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    class_name = sanitize_general(request.args.get("class_name"))
    if not user or not target or not class_name: return "Invalid username, target, or class_name."
    response = game.teach(user, target, class_name)
    return response

#___________________________________Class Actions___________________________________

@app.route('/change', methods = ['GET'])
def change():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    change_value = sanitize_general(request.args.get("change_value"))
    if not user or not target or not change_value: return "Invalid user, target or change value."
    response = "No target selected to change! Target must be class, mastery, or form."
    if target == "class": response = game.change_class(user, change_value)
    elif target == "mastery":
        response = game.change_mastery(user, change_value)
        game.add_player_to_cooldown(user, "change_mastery")
    elif target == "form":
        response = game.shapeshift(user, change_value)
        game.add_player_to_cooldown(user, "shapeshift")
    return response

@app.route('/shapeshift', methods = ['GET'])
def shapeshift():
    user = sanitize_general(request.args.get("user"))
    form = sanitize_general(request.args.get("form"))
    if not user or not form: return "Invalid user or form."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.shapeshift(user, form)
    game.add_player_to_cooldown(user, "shapeshift")
    return response

@app.route('/cast', methods = ['GET'])
def cast():
    user = sanitize_general(request.args.get("user"))
    spell = sanitize_general(request.args.get("spell"))
    target = sanitize_general(request.args.get("target"))
    if not user or not spell or not target: return "Invalid user, spell or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.cast(user, spell, target)
    if spell in library.ACTION_COOLDOWN_TIMES:
        game.add_player_to_cooldown(user, spell)
    return response

@app.route('/pickpocket', methods = ['GET'])
def pickpocket():
    user = sanitize_general(request.args.get("user"))
    target_player = sanitize_general(request.args.get("target"))
    if not user or not target_player: return "Invalid username or target player."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.pickpocket(user, target_player)
    game.add_player_to_cooldown(user, "pickpocket")
    return response

@app.route('/parry', methods = ['GET'])
def parry():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.parry(user)
    game.add_player_to_cooldown(user, "parry")
    return response

@app.route('/feint', methods = ['GET'])
def feint():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.feint(user, target)
    game.add_player_to_cooldown(user, "feint")
    return response

@app.route('/riposte', methods = ['GET'])
def riposte():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.riposte(user, target)
    game.add_player_to_cooldown(user, "riposte")
    return response

@app.route('/taunt', methods = ['GET'])
def taunt():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.taunt(user, target)
    game.add_player_to_cooldown(user, "taunt")
    return response

@app.route('/forage', methods = ['GET'])
def forage():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.forage(user, target)
    game.add_player_to_cooldown(user, "forage")
    return response

#___________________________________Attack Actions___________________________________

@app.route('/slap', methods = ['GET'])
def slap():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "slap")
    game.add_player_to_cooldown(user, "slap")
    return response

@app.route('/punch', methods = ['GET'])
def punch():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "punch")
    game.add_player_to_cooldown(user, "punch")
    return response

@app.route('/kick', methods = ['GET'])
def kick():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "kick")
    game.add_player_to_cooldown(user, "kick")
    return response

@app.route('/slash', methods = ['GET'])
def slash():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "slash")
    game.add_player_to_cooldown(user, "slash")
    return response

@app.route('/stab', methods = ['GET'])
def stab():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target." 
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "stab")
    game.add_player_to_cooldown(user, "stab")
    return response

@app.route('/bash', methods = ['GET'])
def bash():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target." 
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "bash")
    game.add_player_to_cooldown(user, "bash")
    return response

@app.route('/bite', methods = ['GET'])
def bite():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target." 
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.bite(user, target)
    game.add_player_to_cooldown(user, "bite")
    return response

@app.route('/sweep', methods = ['GET'])
def sweep():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "sweep", "stunned")
    game.add_player_to_cooldown(user, "sweep")
    return response

@app.route('/shoot', methods = ['GET'])
def shoot():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target player." 
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "shoot")
    game.add_player_to_cooldown(user, "shoot")
    return response

#___________________________________Town Actions___________________________________

@app.route('/stowaway', methods = ['GET'])
def stowaway():
    user = sanitize_general(request.args.get("user"))
    destination = sanitize_general(request.args.get("destination"))
    if not user or not destination: return "Invalid user, destination."
    response = game.stowaway(user, destination)
    return response

@app.route('/board', methods = ['GET'])
def board():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    response = game.board(user)
    return response

@app.route('/buy', methods = ['GET'])
def buy():
    user = sanitize_general(request.args.get("user"))
    amount_or_item = sanitize_general(request.args.get("amount_or_item"))
    item_fallback = sanitize_general(request.args.get("item_fallback"))
    if not user or not amount_or_item or not item_fallback: return "Invalid username or target item."
    response = game.buy(user, amount_or_item, item_fallback)
    return response

@app.route('/sell', methods = ['GET'])
def sell():
    user = sanitize_general(request.args.get("user"))
    amount_or_item = sanitize_general(request.args.get("amount_or_item"))
    item_fallback = sanitize_general(request.args.get("item_fallback"))
    if not user or not amount_or_item or not item_fallback: return "Invalid username or target item."
    response = game.sell(user, amount_or_item, item_fallback)
    return response

@app.route('/restock', methods = ['GET'])
def restock():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid user or target."
    response = game.restock(user, target)
    return response

@app.route('/duel', methods = ['GET'])
def duel():
    user = sanitize_general(request.args.get("user"))
    target = sanitize_general(request.args.get("target"))
    if not user or not target: return "Invalid username or target player."
    response = game.duel(user, target)
    return response

@app.route('/brawl', methods = ['GET'])
def brawl():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    response = game.brawl(user)
    return response

#___________________________________Data___________________________________

@app.route('/save', methods = ['GET'])
def save():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    current_players = game.current_players
    if user not in current_players: return f"{user.capitalize()} is not a player (or is dead) and cannot save! Join the game with !join or !load an existing character."
    data.save_player_data("players.txt", current_players)
    if user in game.current_town["player_houses"]: data.save_town_data(game.current_town)
    return f"{user.capitalize()} successfully saved."

@app.route('/load', methods = ['GET'])
def load():
    user = sanitize_general(request.args.get("user"))
    if not user: return "Invalid username."
    if user in game.current_players or user in game.current_graveyard: return f"{user.capitalize()} save file has already been loaded."
    player_data = data.load_player(user, "players.txt")
    if not player_data: return "Cannot load data, player cannot be found in save file."
    game.add_player_to_current_players(user, player_data)
    return f"Save file for {user.capitalize()} was successfully loaded."

#___________________________________Music___________________________________

@app.route('/update_music', methods = ['POST'])
def update_music():
    data = request.json
    song_data = data["data"]["song"]["parsed"]
    if 'track' in song_data and 'artist' in song_data:
        raw_artist = song_data['artist']
        raw_song = song_data['track']
        artist, song = sanitize_song(raw_artist, raw_song)
        if not artist or not song:
            print("Invalid song data, too long. Possible malicious code.")
            return "Invalid data"
        now_playing = f" {artist} \n {song} "
        save_song_track(now_playing)
        return "OK"
    else:
        return "Invalid data"

#___________________________________Sanitize Inputs___________________________________

def sanitize_general(raw_text, max_length = 32):
    if not raw_text: raw_text = "null"
    if raw_text == "input1": raw_text = "null"
    if raw_text == "": raw_text = "null"
    if raw_text == " ": raw_text = "null"
    if len(raw_text) > max_length: return False
    raw_text = raw_text.strip().replace("%", "")
    if not re.match(r"^[a-zA-Z0-9._-]+$", raw_text): return False
    raw_text = raw_text.lower()
    return raw_text

def sanitize_song(raw_artist, raw_song, max_length = 200):
    if len(raw_song) > max_length or len(raw_artist) > max_length:
        print(len(raw_song), len(raw_artist))
        return False, False
    return raw_artist, raw_song

def send_message(message):
    send_twitch_message(message)
    #message_data = {"content": message}
    #response = requests.post(json = message_data)
    #return response.status_code, response.text

def send_twitch_message(message: str):
    payload = {
        "action": {
            "name": STREAMERBOT_ACTION_NAME
        },
        "args": {
            "message": message
        }
    }
    response = requests.post(
        f"{STREAMERBOT_HTTP_HOST}/DoAction",
        headers={"Content-Type": "application/json"},
        data = json.dumps(payload)
    )
    return response.status_code, response.text

#___________________________________Run Server___________________________________

if __name__ == '__main__':
    app.run(host = "0.0.0.0", port = 8000)