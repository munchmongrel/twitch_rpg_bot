# Contains consumable functions. Called by use() in game.py

import random
import threading
import queue
import logic
import library
import game
# from main import send_message

action_queue = queue.Queue()

players_on_action_cooldown = {}

#___________________________________Reusable Item Functions___________________________________


# Probably extract the healing code from potion and berry, then the damage code too, so separate 
# heal/damage but then they can be used for other stuff.

#___________________________________Consumables___________________________________

def salve(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    if "burnt" in user_data["status"]:
        user_data["status"].remove("burnt")
        return f"{user.capitalize()} uses the salve, and is cured of their burn!"
    return f"{user.capitalize()} uses the salve, but nothing happens."

def remedy(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    if "infected" in user_data["status"]:
        user_data["status"].remove("infected")
        return f"{user.capitalize()} consumes the remedy, and is cured of their infection!"
    return f"{user.capitalize()} consumes the remedy, but nothing happens."

def panacea(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    user_data["hp"] += 10
    return f"{user.capitalize()} consumes the panacea, and is granted 10 hp!"

def bandage(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    if "anemia" in user_data["status"]:
        user_data["status"].remove("anemia")
        return f"{user.capitalize()} applies the bandage to their wound, and stops bleeding!"
    else: return f"{user.capitalize()} uses the bandage, but nothing happens."

def wishfish(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    user_data["hp"] += 5
    return f"{user.capitalize()} consumes the wishfish, and is granted 5 hp!"

def beer(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    if "drunk" in user_data["status"]:
        user_data["hp"] -= 1
        if user in game.current_players and user_data["hp"] <= 0:
            game.handle_player_death(user)
            return f"{user.capitalize()} downs another beer, and dies from alcohol poisoning!"
        return f"{user.capitalize()} downs another beer, taking 1 damage to the liver!"
    user_data["status"].append("drunk")
    logic.start_remove_status_timer(game.remove_status, user, "drunk")
    return f"{user.capitalize()} downs a beer, becoming drunk!"

def berry(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    healing = random.randint(0, 2) <= 1
    value = random.randint(1, 5)
    if healing == True:
        if user_data["hp"] >= library.CLASS_HP_VALUES[user_data["class"]]: return f"{user.capitalize()} hp is full! What a waste of a berry."
        heal_amount = min(value, library.CLASS_HP_VALUES[user_data["class"]] - user_data["hp"])
        user_data["hp"] += heal_amount
        return f"{user.capitalize()} ate the berry, regaining {heal_amount} hp!"
    else:
        user_data["hp"] -= value
        damage_result = f"{user.capitalize()} ate a berry, suffering {value} damage!"
        if user_data["hp"] <= 0:
            if user in game.current_players:
                game.handle_player_death(user)
                damage_result = f"{user.capitalize()} ate a berry and died!"
                return damage_result
            elif user in game.current_monsters:
                dropped_items = game.handle_monster_death(user, user)
                damage_result = " ".join([damage_result, dropped_items])
                return damage_result
        return damage_result

def potion(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    if user_data["class"] in library.UNDEAD_CLASSES:
        heal_damage = 10
        modified_damage = logic.check_damage_modifiers(user_data, user_data, "heal", heal_damage)
        user_data["hp"] -= modified_damage
        damage_result = f"{user.capitalize()} uses a potion, dealing {modified_damage} damage to themselves!"
        if user_data["hp"] <= 0:
            if user in game.current_players:
                game.handle_player_death(user)
                damage_result = f"{user.capitalize()} used a potion and died! Should probably check your class lmao."
                return damage_result
            elif user in game.current_monsters:
                dropped_items = game.handle_monster_death(user, user)
                damage_result = " ".join([damage_result, dropped_items])
                return damage_result
        return damage_result
    if user_data["hp"] >= library.CLASS_HP_VALUES[user_data["class"]]: return f"{user.capitalize()} hp is full! What a waste of a potion."
    heal_amount = min(10, library.CLASS_HP_VALUES[user_data["class"]] - user_data["hp"])
    user_data["hp"] += heal_amount
    return f"{user.capitalize()} drank the potion, regaining {heal_amount} hp!"

def scripture(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    if user_data["class"] in library.UNDEAD_CLASSES:
        if user_data["class"] == "vampire" and "bloodlust" in user_data["status"]:
            if "satiated" in user_data["status"]: user_data["status"].remove("satiated")
            user_data["status"].remove("bloodlust")
        user_data["class"] = "none"
        user_data["hp"] = library.CLASS_HP_VALUES["none"]
        return f"{user.capitalize()} is enveloped in a holy light! {user.capitalize()} is no longer of the undead."
    return f"{user.capitalize()} reads the ancient scripture. It crumbles to dust once the last passage is finished."

def bloodvial(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    if user_data["class"] == "vampire":
        user_data["status"].append("satiated")
        return f"{user.capitalize()} consumed the vial of blood, satiated their thirst temporarily."
    else:
        # Move this to logic then remove threading and see about removing timer too?
        threading.Timer(1, logic.queue_action, args = (logic.anemia_status_timeout, user, user_data)).start()
        return f"{user.capitalize()} consumed the vial of blood..."

