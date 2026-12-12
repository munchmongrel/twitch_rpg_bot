import game
import logic
import data

user = "player"

#___________________________________Player Input CLI___________________________________

def player_input():
    while True:
        raw_text = input("> ").strip()
        if not raw_text: continue
        parts = raw_text.split()
        command, args = parts[0], parts[1:]
        func = globals().get(command)
        if not callable(func):
            print(f"Unknown command: {command}")
            continue
        result = func(*args)
        if result: print(result)
        # except Exception as e:
        #     print(f"Error: {e}")

def send_message(message):
    print(message)

#___________________________________Commands___________________________________

def shit(location = "pants"):
    return f"{user.capitalize()} shit their {location}. Disgusting."

def players():
    player_list = ", ".join(game.current_players.keys())
    return f"Current players: {player_list}"

def graveyard():
    graveyard_list = ", ".join(game.current_graveyard.keys())
    return f"Players in graveyard: {graveyard_list}"

def start():
    print(user)
    response = game.start(user)
    if response == "load":
        if user in game.current_players: return f"{user.capitalize()} save file has already been loaded."
        player_data = data.load_player(user, "players.txt")
        game.add_player_to_current_players(user, player_data)
        return f"Save file for {user.capitalize()} was successfully loaded."
    return response

def quit():
    response = game.quit(user)
    return response

def skills():
    response = game.skills(user)
    return response

def stats():
    if user not in game.current_players: return f"{user.capitalize()} is either dead or not a player. Try again when you've fixed that lmao."
    player = game.current_players[user]
    player_stats = f"{user.capitalize()} | Class : {player['class'].capitalize()} | HP : {player['hp']} | Status Effects : {', '.join(s.capitalize() for s in player['status']) if player['status'] else 'None'}"
    return player_stats

def inventory():
    if not user: return "Invalid username."
    if user not in game.current_players: return f"{user.capitalize()} is either dead or not a player. Try again when you've fixed that lmao."
    player = game.current_players[user]
    return f"{user.capitalize()} | Gold : {player['gold']} | Main Hand : {player['main_hand'].capitalize()} | Off Hand : {player['off_hand'].capitalize()} | Armour : {player['armour'].capitalize()} | Bag : {", ".join(f"{item.capitalize()} ({amount})" for item, amount in player["bag"].items()) if player["bag"] else "Empty"}"

def check_class():
    if not user: return "Invalid username."
    if user not in game.current_players: return f"{user.capitalize()} is either dead or not a player. Try again when you've fixed that lmao."
    user_class = game.current_players[user]["class"]
    if user_class == "none": return f"{user.capitalize()} currently does not have a class equipped."
    return f"{user.capitalize()} currently has the {user_class} class equipped. To check class skills, type !skills"

def storage():
    if not user: return "Invalid username."
    if user not in game.current_players: return f"{user.capitalize()} is either dead or not a player. Try again when you've fixed that lmao."
    if not user in game.current_town["player_houses"]: return f"{user.capitalize()} does not own a house lmao. Come back when you're a little... mmm... RICHER."
    user_storage = game.current_town["player_houses"][user]["storage"]
    return f"{user.capitalize()}'s storage | {', '.join(s.capitalize() for s in user_storage) if user_storage else "Storage empty."}"

def classes():
    if not user: return "Invalid username."
    if user not in game.current_players: return f"{user.capitalize()} is either dead or not a player. Try again when you've fixed that lmao."
    learned_classes = game.current_players[user]["learned_classes"]
    if learned_classes:
        return f"{user.capitalize()} | {', '.join(c.capitalize() for c in learned_classes) if learned_classes else "None"}"
    return f"{user.capitalize()} has no classes!"

def guide(category):
    if not category: return f"Invalid category."
    response = logic.get_guide_information(category)
    return response

def inspect(target):
    if not user or not target: return "Invalid username or target."
    response = game.inspect(user, target)
    return response

def search():
    if not user: return "Invalid username."
    response = game.search(user, False)
    return response

def browse(shop):
    if not user or not shop: return "Invalid username."
    response = game.browse(user, shop)
    return response

def areas():
    if not user: return "Invalid username."
    if user in game.current_players: user_location = game.current_players[user]["location"]
    travel_options = logic.get_travel_options(user_location)
    return f"{user.capitalize()} is currently at the {user_location} and can travel to the following: {travel_options.capitalize()}"

#___________________________________General Actions___________________________________

def read(target):
    if not target: return "Invalid target."
    response = game.read(user, target)
    return response

def enter(destination):
    if not user or not destination: return "Invalid username or target destination."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.enter(user, destination)
    return response

def drop(amount_or_item = "1", item_fallback = "null"):
    if not user or not amount_or_item or not item_fallback: return "Invalid username, item or amount."
    response = game.drop(user, amount_or_item, item_fallback)
    return response

def take(amount_or_item = "1", item_fallback = "null"):
    if not user or not amount_or_item or not item_fallback: return "Invalid username, item or amount."
    response = game.take(user, amount_or_item, item_fallback)
    return response

def store(amount_or_item = "1", item_fallback = "null"):
    if not user or not amount_or_item or not item_fallback: return "Invalid username, item."
    response = game.store(user, amount_or_item, item_fallback)
    return response

def equip(item, target):
    if not user or not item or not target: return "Invalid username, item or hand type."
    response = game.equip(user, item, target)
    return response

def unequip(target):
    if not user or not target: return "Invalid username, item."
    response = game.unequip(user, target)
    return response

def craft(item):
    if not user or not item: return "Invalid username, item."
    response = game.craft(user, item)
    return response

def use(item):
    if not user or not item: return "Invalid username, item."
    response = game.use(user, item)
    return response

def sleep():
    if not user: return "Invalid username."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.sleep(user)
    game.add_player_to_cooldown(user, "sleep")
    return response

def fish():
    if not user: return "Invalid username."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.fish(user)
    game.add_player_to_cooldown(user, "fish")
    return response

#___________________________________Class Actions___________________________________

def change(target, change_value):
    if not user or not target: return "Invalid user or class."
    if target == "class": response = game.change_class(user, change_value)
    if target == "mastery":
        response = game.change_mastery(user, change_value)
        game.add_player_to_cooldown(user, "change_mastery")
    if target == "form":
        response = game.shapeshift(user, change_value)
        game.add_player_to_cooldown(user, "shapeshift")
    return response

def shapeshift(form):
    if not user or not form: return "Invalid user or form."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.shapeshift(user, form)
    game.add_player_to_cooldown(user, "shapeshift")
    return response

def cast(spell, target = "null"):
    if not user or not spell or not target: return "Invalid user, spell or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.cast(user, spell, target)
    game.add_player_to_cooldown(user, spell)
    return response

def pickpocket(target_player):
    if not user or not target_player: return "Invalid username or target player."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.pickpocket(user, target_player)
    game.add_player_to_cooldown(user, "pickpocket")
    return response

def parry():
    if not user: return "Invalid username."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.parry(user)
    game.add_player_to_cooldown(user, "parry")
    return response

def feint(target):
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.feint(user, target)
    game.add_player_to_cooldown(user, "feint")
    return response

def riposte(target):
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.riposte(user, target)
    game.add_player_to_cooldown(user, "riposte")
    return response

def taunt(target):
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.taunt(user, target)
    game.add_player_to_cooldown(user, "taunt")
    return response

def forage(target):
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.forage(user, target)
    game.add_player_to_cooldown(user, "forage")
    return response

#___________________________________Attack Actions___________________________________

def slap(target):
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "slap")
    game.add_player_to_cooldown(user, "slap")
    return response

def punch(target):
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "punch")
    game.add_player_to_cooldown(user, "punch")
    return response

def kick(target):
    if not user or not target: return "Invalid username or target."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "kick")
    game.add_player_to_cooldown(user, "kick")
    return response

def slash(target):
    if not user or not target: return "Invalid username or target player."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "slash")
    game.add_player_to_cooldown(user, "slash")
    return response

def stab(target):
    if not user or not target: return "Invalid username or target player." 
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "stab")
    game.add_player_to_cooldown(user, "stab")
    return response

def bash(target):
    if not user or not target: return "Invalid username or target player." 
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "bash")
    game.add_player_to_cooldown(user, "bash")
    return response

def sweep(target):
    if not user or not target: return "Invalid username or target player."
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "sweep", "stunned")
    game.add_player_to_cooldown(user, "sweep")
    return response

def bite(target):
    if not user or not target: return "Invalid username or target player." 
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.bite(user, target)
    game.add_player_to_cooldown(user, "bite")
    return response

def shoot(target):
    if not user or not target: return "Invalid username or target player." 
    if user in logic.players_on_action_cooldown: return f"{user.capitalize()} still has {logic.players_on_action_cooldown[user]} seconds of cooldown!"
    response = game.attack(user, target, "shoot")
    game.add_player_to_cooldown(user, "shoot")
    return response

#___________________________________Town Actions___________________________________

def buy(amount_or_item = "1", item_fallback = "null"):
    if not user or not amount_or_item or not item_fallback: return "Invalid username or target item."
    response = game.buy(user, amount_or_item, item_fallback)
    return response

def sell(amount_or_item = "1", item_fallback = "null"):
    if not user or not amount_or_item or not item_fallback: return "Invalid username or target item."
    response = game.sell(user, amount_or_item, item_fallback)
    return response

def restock(target):
    if not user or not target: return "Invalid user or target."
    response = game.restock(user, target)
    return response

def duel(target):
    if not user or not target: return "Invalid username or target player."
    response = game.duel(user, target)
    return response

def brawl():
    if not user: return "Invalid username."
    response = game.brawl(user)
    return response

#________________________________________________________________________

if __name__ == "__main__":
    player_input()

