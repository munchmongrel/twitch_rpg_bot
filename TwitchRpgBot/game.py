# Contains variables used within the current game, handles checks and changes to those variables.

import data
import logic
import consumables
import library
import requests

current_players : dict = {}
current_graveyard : dict = {}
current_monsters : dict = {}
current_town : dict = {}
quests : dict = {}
areas : dict = {}
areas_locked : list = ["mountain"]
shops_stock : dict = {}
player_limit : int = 2

#___________________________________General Actions___________________________________

def start(user):
    if user in current_players: return f"{user.capitalize()} is already in the game!"
    if user in current_graveyard: return f"{user.capitalize()} is both already a player, and dead lmao."
    check_data = data.load_player(user, "players.txt")
    print(check_data)
    if check_data: return "load"
    players_in_town = len(current_players) + len(current_graveyard)
    if players_in_town >= player_limit: return f"Player limit has been reached! ({player_limit} players max)"
    current_players[user] = logic.assign_stats()
    data.save_player_data("players.txt", current_players)
    areas["town"]["players"].append(user)
    response = f"{user.capitalize()} has joined the Twitch RPG! Type: !tutorial if you would like to start the tutorial."
    return response

def quit(user):
    if user in current_graveyard: return "Please wait until you have revived to quit."
    if user not in current_players: return f"{user.capitalize()} is not in the game!"
    data.save_player_data("players.txt", current_players)
    if user in current_town["player_houses"]: data.save_town_data(current_town)
    user_data = current_players.get(user)
    del current_players[user]
    if user_data["location"] != f"{user}_home":
        areas[user_data["location"]]["players"].remove(user)
    return f"{user.capitalize()} has saved and quit the game!"

def skills(user):
    if error := check_user_exists(user): return error
    user_data = current_players[user]
    information = library.CLASS_DESCRIPTIONS[user_data["class"]]
    response = f"{user.capitalize()}'s skills: {information}"
    return response

def change_class(user, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if target == "null": return "Please specify what class you would like to change to."
    if user_data["class"] in library.UNDEAD_CLASSES: return f"{user.capitalize()} cannot change to the {target} class until the curse of undeath has been removed!"
    if "transformed" in user_data["status"]: return f"{user.capitalize()} cannot change to the {target} class while transformed!"
    if not target in user_data["learned_classes"] and not target == "none": return f"{user.capitalize()} cannot change to the {target} class."
    if target == user_data["class"]: return f"{user.capitalize()} is already the {target} class."
    if target == "hoarder": user_data["carry_capacity"] += 5
    if user_data["class"] == "hoarder" and target != "hoarder": user_data["carry_capacity"] -= 5
    user_data["class"] = target
    if user_data["hp"] >= library.CLASS_HP_VALUES[target]: user_data["hp"] = library.CLASS_HP_VALUES[target]
    if target == "none": return f"{user.capitalize()} has removed their class."
    return f"{user.capitalize()} switched to the {target} class!"

def change_mastery(user, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if target == "null": return "Please specify what class you would like to master."
    if not target in user_data["mastered_classes"] and not target == "none": return f"{user.capitalize()} cannot master the {target} class."
    if target == user_data["mastery"]: return f"{user.capitalize()} already has {target} mastered."
    if target == "hoarder": user_data["carry_capacity"] += 5
    if user_data["mastery"] == "hoarder" and target != "hoarder": user_data["carry_capacity"] -= 5
    user_data["mastery"] = target
    if target == "none": return f"{user.capitalize()} has removed their mastery."
    return f"{user.capitalize()} switched mastery to the {target} class!"

def teach(user, target, class_name):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if not target in current_players: return f"You cannot teach {target}!"
    if not class_name in library.TEACHABLE_CLASSES: return f"{class_name.capitalize()} is not a teachable class!"
    if not class_name in user_data["mastered_classes"]: f"You have not mastered {class_name.capitalize()} and therefore cannot teach it jackass."
    if class_name in current_players[target]["learned_classes"]: return f"{target.capitalize()} already knows that class!"
    current_players[target]["learned_classes"].append(class_name)
    return f"{user.capitalize()} has taught {target.capitalize()} the {class_name} class!"

def browse(user, shop):
    if error := check_user_exists(user): return error
    if shop == "null": return "Browse the for the following types of wares with !browse: weapons, armour, consumables, reagents, houses, fish."
    if shop not in shops_stock: return f"{shop.capitalize()} is not a valid shop to browse!"
    shop_message = getattr(logic, "generate_shop_message")(shops_stock[shop])
    return f"Current items in stock at the {shop}: {shop_message}"

def inspect(user, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if target == "null": return "Please specify what item you are inspecting."
    if not target in [user_data["main_hand"], user_data["off_hand"], user_data["armour"]] and not target in user_data["bag"]:
        if not target in areas[user_data["location"]]["items"] and not target in areas[user_data["location"]]["objects"]: return f"There is no {target} for {user.capitalize()} to inspect."
    if target in library.ITEM_DESCRIPTIONS: return library.ITEM_DESCRIPTIONS[target]
    return "Cannot find item or object description. What's the bet someone forgot to add it!"

def read(user, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if target == "null": return "Please specify what item you are reading."
    if target in ["quests", "questboard"] and user_data["location"] == "town":
        if not quests: return "No quests available."
        output = []
        for id, quest in quests.items():
            title = quest["title"]
            target = quest["target"].capitalize()
            gold = quest["reward"]
            output.append(f"[{id}] {title} | Target: {target} | Reward: {gold} gold")
        return " || ".join(output)
    if interaction_result := interaction_check(user_data, "read", target): return interaction_result
    return "Test: All other checks have failed."

def use(user, item):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if item not in user_data["bag"]: return f"{user.capitalize()} does not have a {item} to use."
    if item not in library.ITEM_TYPES["consumables"]: return f"{item} is not usable."
    if item in library.CLASS_AQUISITION_METHODS["use_item"]: class_acquisition_check(user, library.CLASS_AQUISITION_METHODS["use_item"][item])
    remove_item(user_data, item, 1)
    result = getattr(consumables, item)(user)
    return result

def drop(user, amount_or_item, item_fallback):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    item = item_fallback
    amount = 1
    if not amount_or_item.isdigit(): item = amount_or_item
    else: amount = int(amount_or_item)
    if item == "null": return f"{user.capitalize()} attempted to pick up nothing?"
    drop_message = f"{user.capitalize()} dropped {amount} {item}."
    if user_data["location"] == f"{user}_home": return store(user, item)
    if item == "null": return f"{user.capitalize()} attempted to drop up nothing?"
    if item == "gold" and user_data["gold"] > 0:
        if user_data["gold"] < amount: return f"{user.capitalize()} attempted to drop {amount} gold, but only has {user_data["gold"]} gold to drop."
        areas[user_data["location"]]["items"][item] = areas[user_data["location"]]["items"].get(item, 0) + amount
        user_data["gold"] -= amount
        return f"{user.capitalize()} dropped {amount} gold."
    elif user in current_players:
        if not item in user_data["bag"] and amount > 1: item = item[:-1]
        if not item in user_data["bag"]: return f"{user.capitalize()} cannot drop {item}! Be sure the {item} is not equipped!"
        if user_data["bag"][item] < amount: return f"{user.capitalize()} attempted to drop {amount} {item}s, but there was only {user_data["bag"][item]} to drop!"
        remove_result = remove_item(user_data, item, amount)
        if remove_result == False: return f"{user.capitalize()} does not have a {item} to drop!"
    areas[user_data["location"]]["items"][item] = areas[user_data["location"]]["items"].get(item, 0) + amount
    return drop_message

def take(user, amount_or_item, item_fallback):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    item = item_fallback
    amount = 1
    if not amount_or_item.isdigit(): item = amount_or_item
    else: amount = int(amount_or_item)
    if item == "null": return f"{user.capitalize()} attempted to pick up nothing?"
    take_message = f"{user.capitalize()} took {amount} {item}."
    if user_data["location"] == f"{user}_home":
        if not item in current_town["player_houses"][user]["storage"]: return f"{user.capitalize()} does not have a {item} in storage!"
        if len(user_data["bag"]) >= user_data["carry_capacity"] and not item in user_data["bag"]: return f"{user.capitalize()} is carrying too many items to pickup {item}!"
        if current_town["player_houses"][user]["storage"][item] < amount: return f"{user.capitalize()} attempted to take {amount} {item}s, but there was only {current_town["player_houses"][user]["storage"][item]} to take!"
        user_data["bag"][item] = user_data["bag"].get(item, 0) + amount
        current_town["player_houses"][user]["storage"][item] -= amount
        if current_town["player_houses"][user]["storage"][item] <= 0: del current_town["player_houses"][user]["storage"][item]
        return f"{user.capitalize()} retrieves the {item} from storage."
    elif item == "gold" and "gold" in areas[user_data["location"]]["items"]:
        if areas[user_data["location"]]["items"]["gold"] < amount: return f"{user.capitalize()} attempted to pick up {amount} gold, but there was only {areas[user_data["location"]]["items"]["gold"]} gold to take!"
        user_data["gold"] += amount
        areas[user_data["location"]]["items"][item] -= amount
        if areas[user_data["location"]]["items"][item] <= 0: del areas[user_data["location"]]["items"][item]
        take_message = f"{user.capitalize()} picked up {amount} gold."
    else:
        if not item in areas[user_data["location"]]["items"] and amount > 1: item = item[:-1]
        if not item in areas[user_data["location"]]["items"]: return f"{user.capitalize()} attempted to take {item}, but cannot find it."
        if not item in library.ITEM_DESCRIPTIONS: return f"{user.capitalize()} cannot take {item}!"
        if len(user_data["bag"]) >= user_data["carry_capacity"] and not item in user_data["bag"]: return f"{user.capitalize()} is carrying too many items to take {item}!"
        if areas[user_data["location"]]["items"][item] < amount: return f"{user.capitalize()} attempted to take {amount} {item}s, but there was only {areas[user_data["location"]]["items"][item]} to take!"
        user_data["bag"][item] = user_data["bag"].get(item, 0) + amount
        areas[user_data["location"]]["items"][item] -= amount
        if areas[user_data["location"]]["items"][item] <= 0: del areas[user_data["location"]]["items"][item]
    return take_message

def store(user, amount_or_item, item_fallback):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    item = item_fallback
    amount = 1
    if not amount_or_item.isdigit(): item = amount_or_item
    else: amount = int(amount_or_item)
    if user not in current_town["player_houses"]: return f"{user.capitalize()} does not own a house!"
    if item == "null": return f"{user.capitalize()} attempts to store nothing?"
    if user_data["location"] != f"{user}_home": return f"{user.capitalize()} is not at home."
    if not item in user_data["bag"] and amount > 1: item = item[:-1]
    remove_result = remove_item(user_data, item, amount)
    if remove_result == False: return f"{user.capitalize()} does not have a {item} to store!"
    if len(current_town["player_houses"][user]["storage"]) >= current_town["player_houses"][user]["size"]: return f"{user.capitalize()} has too many items in storage!"
    current_town["player_houses"][user]["storage"][item] = current_town["player_houses"][user]["storage"].get(item, 0) + amount
    store_message = f"{user.capitalize()} stores {amount} {item}."
    if amount > 1: store_message = f"{user.capitalize()} stores {amount} {item}s."
    return store_message

def equip(user, item, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if "transformed" in user_data["status"]: return f"{user.capitalize()} cannot equip anything will transformed!"
    if item == "empty": return unequip(user, target)
    if not target in ["main", "offhand", "armour"]:
        if item in library.ITEM_TYPES["weapons"]: target = "main"
        elif item in library.ITEM_TYPES["armour"]: target = "armour"
        else: return f"{item.capitalize()} is not a valid item to equip or {target} is not a valid equip slot."
    if not item in user_data["bag"]: return f"{user.capitalize()} does not have a {item} to equip."
    old_equipped_item = "empty"
    if target == "main":
        if item not in library.ITEM_TYPES["weapons"]: return f"{item.capitalize()} is not an equipable weapon!"
        if user_data["main_hand"] != "empty": old_equipped_item = user_data["main_hand"]
        user_data["main_hand"] = item
    elif target == "offhand":
        if item not in library.ITEM_TYPES["weapons"]: return f"{item.capitalize()} is not an equipable weapon!"
        if user_data["off_hand"] != "empty": old_equipped_item = user_data["off_hand"]
        user_data["off_hand"] = item
    elif target == "armour":
        if item not in library.ITEM_TYPES["armour"]: return f"{item.capitalize()} is not equipable armour!"
        if user_data["armour"] != "empty": old_equipped_item = user_data["armour"]
        user_data["armour"] = item
    user_data["bag"][item] -= 1
    if user_data["bag"][item] <= 0: del user_data["bag"][item]
    message = f"{user.capitalize()} equipped the {item}."
    if item == "backpack": user_data["carry_capacity"] += 5
    if old_equipped_item != "empty" and len(user_data["bag"]) < user_data["carry_capacity"]:
        user_data["bag"][old_equipped_item] = user_data["bag"].get(old_equipped_item, 0) + 1
        put_away_message = f"{user.capitalize()} put away the {old_equipped_item}."
        message = " ".join([message, put_away_message])
    elif old_equipped_item != "empty" and len(user_data["bag"]) >= user_data["carry_capacity"]:
        areas[user_data["location"]]["items"][old_equipped_item] = areas[user_data["location"]]["items"].get(old_equipped_item, 0) + 1
        drop_message = f"{user.capitalize()} dropped the {old_equipped_item}."
        message = " ".join([message, drop_message])
    return message

def unequip(user, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if "transformed" in user_data["status"]: return f"{user.capitalize()} cannot unequip anything will transformed!"
    if not target in ["main", "offhand", "armour"]:
        if target == user_data["main_hand"]: target = "main"
        elif target == user_data["off_hand"]: target = "offhand"
        elif target == user_data["armour"]: target = "armour"
        else: return f"{target.capitalize()} is not a valid equip slot. Please specify either main, offhand, or armour."
    slot_map = {"main": "main_hand", "offhand": "off_hand", "armour": "armour"}
    slot = slot_map[target]
    equipped_item = user_data[slot]
    if equipped_item == "empty": return f"{user.capitalize()} has nothing equipped in the {target} slot."
    # if len(user_data["bag"]) >= user_data["carry_capacity"]: return f"{user.capitalize()} has too many items to unequip anything!"
    user_data["bag"][equipped_item] = user_data["bag"].get(equipped_item, 0) + 1
    if equipped_item == "backpack": user_data["carry_capacity"] -= 5
    user_data[slot] = "empty"
    return f"{user.capitalize()} unequipped the {equipped_item} from their {target} slot."

def search(user, moving = False):
    if error := check_user_exists(user): return error
    area_name = current_players[user]["location"]
    if area_name == user +"_home": return f"{user.capitalize()} is inside their {current_town["player_houses"][user]["type"]}. Return to the town with !enter town or !exit."
    area_data = areas[area_name]
    output = []
    area_description = library.AREA_DESCRIPTIONS[area_name]
    if moving == False: area_description = area_description[0].upper() + area_description[1:]
    output.append(area_description)
    output.append("| Creatures |")
    players = area_data.get("players")
    if players: output.append(f" | ".join(p.capitalize() for p in players))
    monsters = area_data.get("monsters")
    if monsters: output.append(f" | ".join(m.capitalize() for m in monsters))
    output.append("| Objects |")
    items = area_data.get("items")
    if items:
        items_list = [f"{item.capitalize()} ({count})" for item, count in items.items()]
        output.append(", ".join(items_list).capitalize())
    objects = area_data.get("objects")
    if objects: output.append(f", ".join(o.capitalize() for o in objects))
    return " | ".join(output)

def craft(user, item):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if item == "null": return "Please specify an item to craft."
    if item not in library.CRAFTABLES: return f"{item.capitalize()} is not a craftable item!"
    crafting_data = library.CRAFTABLES[item]
    required_reagents = crafting_data["required_reagents"]
    for reagent in required_reagents:
        if reagent not in user_data["bag"]: return f"{user.capitalize()} does not have the required reagents to craft a {item}!"
    for reagent in required_reagents:
        user_data["bag"][reagent] -= 1
        if user_data["bag"][reagent] <= 0: del user_data["bag"][reagent]
    if not user_data["class"] in crafting_data["classes"] and user_data["mastery"] in crafting_data["classes"] and logic.crafting_check(crafting_data["crafting_chance"]) != True: return f"{user.capitalize()} attempted to craft a {item}, but failed!"
    user_data["bag"][item] = user_data["bag"].get(item, 0) + 1
    if item in library.CLASS_AQUISITION_METHODS["craft_item"]: class_acquisition_check(user, library.CLASS_AQUISITION_METHODS["craft_item"][item])
    if user in current_players: mastery_check(user, item)
    return f"{user.capitalize()} successfully crafted a {item}!"

def sleep(user):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if user in current_players:
        if user_data["class"] in library.UNDEAD_CLASSES: return f"{user.capitalize()} is an undead, and cannot sleep!"
    area = user_data["location"]
    if area == f"{user}_home":
        preheal_hp = user_data["hp"]
        user_data["hp"] = library.CLASS_HP_VALUES[user_data["class"]]
        amount_healed = user_data["hp"] - preheal_hp
        return f"{user.capitalize()} slept in their {current_town["player_houses"][user]["type"]}, recovering {amount_healed} hp."
    if area == "inn":
        if user_data["gold"] >= 5:
            preheal_hp = user_data["hp"]
            user_data["hp"] = library.CLASS_HP_VALUES[user_data["class"]]
            amount_healed = user_data["hp"] - preheal_hp
            user_data["gold"] -= 5
            return f"{user.capitalize()} spent 5 gold to sleep at the inn, recovering {amount_healed} hp."
        return f"{user.capitalize()} does not have enough gold to spend a night at the inn! Go somewhere else."
    if user_data["hp"] >= library.CLASS_HP_VALUES[user_data["class"]]: return f"{user.capitalize()} got some restless sleep."
    user_data["hp"] += 1
    return f"{user.capitalize()} got some restless sleep, recovering 1 hp."

def attack(user, target, attack_type, status = None):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if "stunned" in user_data["status"]: return f"{user.capitalize()} is stunned!"
    taunt_target = check_taunt(user_data, user, attack_type)
    if taunt_target != None: target = taunt_target
    if interaction_result := interaction_check(user_data, attack_type, target): return interaction_result
    if error := check_target_exists(target, user, attack_type): return error
    target_data = current_players.get(target) or current_monsters.get(target)
    parry_result = parry_check(user, target, attack_type)
    if parry_result: return parry_result
    damage = get_weapon_damage(user, target, attack_type)
    if not isinstance(damage, int): return damage
    if miss := check_hit(user, target, attack_type): return miss
    target_data["hp"] -= damage
    if status: inflict_status(target, status)
    if check_target_survived(target_data): return library.get_successful_attack_message(attack_type, user, target, damage)
    elif target in current_players:
        handle_player_death(target)
        return f"{user.capitalize()} dealt {damage} damage to {target.capitalize()}! {user.capitalize()} has slain {target.capitalize()}!"
    elif target in current_monsters:
        message = f"{user.capitalize()} dealt {damage} damage to {target.capitalize()}! {target.capitalize()} was slain!"
        death_message = handle_monster_death(target, user)
        return " ".join([message, death_message])

def fish(user):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if not user_data["location"] in ["riverside", "docks"]: return f"{user.capitalize()} cannot fish at this location!"
    if "fishing..." in user_data["status"]:
        user_data["status"].remove("fishing...")
        return f"{user.capitalize()} stops fishing."
    if "FISH!!!" in user_data["status"]:
        fish = logic.get_random_fish(user_data["location"])
        if len(user_data["bag"]) >= user_data["carry_capacity"] and not fish in user_data["bag"]: return f"{user.capitalize()}'s bag is full! {user.capitalize()} threw the fish back into the water."
        user_data["bag"][fish] = user_data["bag"].get(fish, 0) + 1
        return f"{user.capitalize()} caught a {fish}!"
    if not "rod" in [user_data["main_hand"], user_data["off_hand"]] and user_data["class"] != "bear": return f"{user.capitalize()} does not have the equipment required to fish!"
    logic.start_fishing_timer(user)
    if user_data["class"] == "bear": return f"{user.capitalize()} gets ready to swipe at fish!"
    return f"{user.capitalize()} casts a line!"

def enter(user, destination):
    if error := check_user_exists(user): return error
    if destination == "null": return "No destination selected!"
    origin = current_players[user]["location"]
    if origin == f"{user}_home": origin = "home"
    if destination in ["house", "home"] and user in areas["town"]["players"]: return logic.enter_player_home(user)
    if destination not in library.DESTINATIONS_LIST[origin]: return f"{destination} is not accessible from {origin}!"
    if origin in areas_locked: return f"Something bars the exit out of {origin}!"
    if destination in areas_locked: return f"Something bars entrance to {destination}!"
    if user in areas[destination]["players"]: return f"{user.capitalize()} is already at {destination}!"
    if not origin == "home": areas[origin]["players"].remove(user)
    areas[destination]["players"].append(user)
    current_players[user]["location"] = destination
    check_monsters_and_players(destination)
    description = search(user, True)
    # if origin == "arena" and origin in areas_locked: 
    #     areas_locked.remove("arena")
    #     for monster in library.ARENA_BOSSES:
    #         if monster in areas["arena"]["monsters"]: areas["arena"]["monsters"].remove(monster)
    #     return f"{user.capitalize()} fled the arena. What a coward!"
    return f"{user.capitalize()} entered {description}"

#___________________________________Class Actions___________________________________

def cast(user, spell_name, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    spell = library.SPELLS.get(spell_name.lower())
    if not spell: return f"{spell_name.capitalize()} is not a spell!"
    if user not in current_monsters:
        if interaction_result := interaction_check(user_data, spell_name, target): return interaction_result
        class_actions = library.CLASS_ACTIONS
        if not user_data["class"] in class_actions["magic_casters"] and not user_data["mastery"] in class_actions["magic_casters"]: return f"{user.capitalize()} is not a magic caster! Imagine not being able to cast magic lmao."
        if not spell_name in class_actions[user_data["class"]] and not spell_name in class_actions[user_data["mastery"]]: return f"{user.capitalize()} is not the correct class of magic caster to cast that spell!"
        catalyst = spell["catalyst"]
        reagent = spell["reagent"]
        if catalyst:
                if catalyst != user_data["main_hand"] and catalyst != user_data["off_hand"]:
                    if logic.catalyst_bypass_check(user_data["class"], user_data["mastery"], spell_name) == False: return f"{user.capitalize()} does not have the required catalyst to cast that spell!"
        if reagent:
            if reagent not in user_data["bag"]: return f"{user.capitalize()} does not have the required material reagent to cast that spell!"
            user_data["bag"][reagent] -= 1
            if user_data["bag"][reagent] <= 0: del user_data["bag"][reagent]
    if spell["target_required"] == False:
        spell_result = getattr(logic, spell_name)(user)
        return spell_result
    if error := check_target_exists(target, user, spell_name): return error
    spell_result = getattr(logic, spell_name)(user, target)
    return spell_result

def shapeshift(user, form):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    transformation_classes = library.TRANSFORMATION_CLASSES
    if not user_data["class"] in transformation_classes and not user_data["mastery"] in transformation_classes: return f"{user.capitalize()} cannot shapeshift!"
    if not form in transformation_classes[user_data["class"]] and not form in transformation_classes[user_data["mastery"]]: return f"{user.capitalize()} cannot shapeshift into a {form}!"
    if "transformed" in user_data["status"]: return f"{user.capitalize()} has already transformed!"
    user_data["hp"] = library.CLASS_HP_VALUES[form]
    user_data["class"] = form
    dropped_items = []
    if user_data["main_hand"] != "empty":
        dropped_items.append(user_data["main_hand"])
        unequip(user, user_data["main_hand"])
    user_data["main_hand"] = library.MONSTER_VALUES[form]["main_hand"]
    if user_data["off_hand"] != "empty":
        dropped_items.append(user_data["off_hand"])
        unequip(user, user_data["off_hand"])
    user_data["off_hand"] = library.MONSTER_VALUES[form]["off_hand"]
    if user_data["armour"] != "empty":
        dropped_items.append(user_data["armour"])
        unequip(user, user_data["armour"])
    user_data["armour"] = library.MONSTER_VALUES[form]["armour"]
    user_data["status"].append("transformed")
    logic.start_remove_status_timer(remove_status, user, "transformed")
    if dropped_items: return f"{user.capitalize()} has transformed into a {form}! The following items are unequipped: {', '.join(dropped_items).capitalize()}. Probably should have put those away first."
    return f"{user.capitalize()} has transformed into a {form}!"

def pickpocket(user, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if user not in current_monsters and "pickpocket" not in (library.CLASS_ACTIONS[user_data["class"]] + library.CLASS_ACTIONS[user_data["mastery"]]): return f"{user.capitalize()} cannot pickpocket!"
    if error := check_target_exists(target, user, "pickpocket"): return error
    target_data = current_players.get(target) or current_monsters.get(target)
    if miss := check_hit(user, target, "pickpocket"): return miss
    if target_data["gold"] <= 0: return f"{target.capitalize()} has no gold to steal!"
    gold_stolen = logic.roll_dice(1, min(10, target_data["gold"]))
    target_data["gold"] -= gold_stolen
    user_data["gold"] += gold_stolen
    success = f"{user.capitalize()} stole {gold_stolen} gold from {target.capitalize()}!"
    return success

def parry(user):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if user not in current_monsters and "parry" not in (library.CLASS_ACTIONS[user_data["class"]] + library.CLASS_ACTIONS[user_data["mastery"]]): return f"{user.capitalize()} cannot parry!"
    if "parrying" in user_data["status"]: return f"{user.capitalize()} attempted to parry, but is already parrying!"
    user_data["status"].append("parrying")
    logic.start_remove_status_timer(remove_status, user, "parrying")
    return f"{user.capitalize()} has entered a parrying stance!"

def feint(user, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if error := check_target_exists(target, user, "taunt"): return error
    target_data = current_players.get(target) or current_monsters.get(target)
    if user not in current_monsters and "feint" not in (library.CLASS_ACTIONS[user_data["class"]] + library.CLASS_ACTIONS[user_data["mastery"]]): return f"{user.capitalize()} cannot feint!"
    if not "parrying" in target_data["status"]: return f"{target.capitalize()} is not parrying, the feint has no effect."
    target_data["status"].remove("parrying")
    if "vulnerable" not in target_data["status"]:
        target_data["status"].append("vulnerable")
        logic.start_remove_status_timer(remove_status, target, "vulnerable")
        return f"{target.capitalize()} attempted to parry {user.capitalize()}'s feint and was thrown off balance! {target.capitalize()} is vulnerable!"
    return f"{target.capitalize()} attempted to parry {user.capitalize()}'s feint and was thrown off balance!"

def riposte(user, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if user not in current_monsters and "riposte" not in (library.CLASS_ACTIONS[user_data["class"]] + library.CLASS_ACTIONS[user_data["mastery"]]): return f"{user.capitalize()} cannot riposte!"
    if error := check_target_exists(target, user, "riposte"): return error
    target_data = current_players.get(target) or current_monsters.get(target)
    if "stab" not in library.DAMAGE_VALUES[user_data["main_hand"]] and "stab" not in library.DAMAGE_VALUES[user_data["off_hand"]]: return f"{user.capitalize()} does not have a stabbing weapon equipped!"
    if "vulnerable" in target_data["status"]: 
        target_data["status"].remove("vulnerable")
        riposte_damage = int(library.CLASS_HP_VALUES[target_data["class"]] / 5) + 10
        target_data["hp"] -= riposte_damage
        if target_data["hp"] <= 0 and target in current_players:
            handle_player_death(target)
            return f"{user.capitalize()} riposted {target.capitalize()}, dealing {riposte_damage} damage! {target.capitalize()} was slain!"
        elif target_data["hp"] <= 0 and target in current_monsters:
                death_message = handle_monster_death(target, user)
                return f"{user.capitalize()} riposted {target.capitalize()}, dealing {riposte_damage} damage! {target.capitalize()} was slain! {death_message}"
        return f"{user.capitalize()} riposted {target.capitalize()}, dealing {riposte_damage} damage!"    
    return f"{user.capitalize()} attempted to riposte {target.capitalize()}, but failed!"

def taunt(user, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if error := check_target_exists(target, user, "taunt"): return error
    if user not in current_monsters and "taunt" not in (library.CLASS_ACTIONS[user_data["class"]] + library.CLASS_ACTIONS[user_data["mastery"]]): return f"{user.capitalize()} cannot taunt!"
    target_data = current_players.get(target) or current_monsters.get(target)
    if "taunted" in target_data["status"]: return f"{target.capitalize()} has already been taunted!"
    target_data["status"].append("taunted")
    target_data["status"].append(user)
    logic.start_remove_status_timer(remove_status, target, "taunted")
    return f"{user.capitalize()} successfully taunted {target.capitalize()}! {target.capitalize()} may only attack {user.capitalize()} for the next minute!"

def forage(user, item):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if user_data["location"] not in library.FORAGE_LOCATIONS: return f"The {user_data["location"]} does not have anything to forage for!"
    if not "forage" in (library.CLASS_ACTIONS[user_data["class"]] + library.CLASS_ACTIONS[user_data["mastery"]]): item = "null"
    print(library.CLASS_ACTIONS[user_data["class"]], library.CLASS_ACTIONS[user_data["mastery"]], item)
    if item == "null": item = logic.forage_random_item(user_data["location"])
    print(item)
    if item not in library.FORAGE_LOCATIONS[user_data["location"]]: return f"{item.capitalize()} cannot be found in the {user_data["location"]}."
    if len(user_data["bag"]) >= user_data["carry_capacity"] and not item in user_data["bag"]: return f"{user.capitalize()}'s bag is full!"
    user_data["bag"][item] = user_data["bag"].get(item, 0) + 1
    return f"{user.capitalize()} found {item}!"

def bite(user, target):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if "stunned" in user_data["status"]: return f"{user.capitalize()} is stunned!"
    target_data = current_players.get(target) or current_monsters.get(target)
    taunt_target = check_taunt(user_data, user, "bite")
    if taunt_target != None: target = taunt_target
    if error := check_target_exists(target, user, "bite"): return error
    parry_result = parry_check(user, target, "bite")
    if parry_result: return parry_result
    damage = logic.get_damage(user_data, target_data, "empty", "bite", True)
    if not isinstance(damage, int): return damage
    if miss := check_hit(user, target, "bite"): return miss
    target_data["hp"] -= damage
    attack_message = library.get_successful_attack_message("bite", user, target, damage)
    if user in current_players and user_data["class"] == "vampire" and not target_data["class"] in library.UNDEAD_CLASSES and target in current_players and "satiated" not in user_data["status"]:
        user_data["status"].append("satiated")
    if target in current_players and target_data["hp"] <= 0:
        handle_player_death(target)
        return f"{user.capitalize()} bit {target.capitalize()} for {damage} damage! {user.capitalize()} has slain {target.capitalize()}!"
    elif target in current_monsters and target_data["hp"] <= 0:
        message = f"{user.capitalize()} bit {target.capitalize()} for {damage} damage! {target.capitalize()} was slain!"
        death_message = handle_monster_death(target, user)
        return " ".join([message, death_message])
    if user in current_monsters and user not in library.INFECTORS: return attack_message
    if user in current_players and user_data["class"] not in library.INFECTORS: return attack_message
    if target_data["class"] in library.UNDEAD_CLASSES: return attack_message
    if user in current_monsters: infection_type = library.INFECTORS[user]
    else: infection_type = library.INFECTORS[user_data["class"]]
    status_message = inflict_status(target, infection_type)
    return " ".join([attack_message, status_message])

#___________________________________Town Actions___________________________________

def stowaway(user, destination):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if user_data["location"] != "station": return "Stowaway on what? you're not even in the station lmao."
    if user_data["ticket"] != "empty": return "My brother in christ you literally already payed for a ticket just board the train like a normal person."
    if not destination in library.DESTINATIONS_LIST: return f"{user.capitalize()} cannot stowaway as the train is not bound for {destination}!"
    if "trainpass" in user_data["bag"]:
        user_data["ticket"] = destination
        response = board(user)
        user_data["ticket"] = "empty"
        return response
    else:
        result = logic.roll_dice(1, 100)
        if result < 51:
            areas["station"]["players"].remove(user)
            areas["carriage"]["players"].append(user)
            current_players[user]["location"] = "carriage"
            check_monsters_and_players("carriage")
            description = search(user, True)
            return f"{user.capitalize()} fucked up and has now entered {description}"
        else:
            user_data["ticket"] = destination
            response = board(user)
            user_data["ticket"] = "empty"
            return response
        
def board(user):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if user_data["location"] == "station" and user_data["ticket"] != "empty":
        destination = user_data["ticket"]
        if user in areas[destination]["players"]: return f"{user.capitalize()} is already at {destination}!"
        areas[user_data["location"]]["players"].remove(user)
        areas[destination]["players"].append(user)
        current_players[user]["location"] = destination
        check_monsters_and_players(destination)
        description = search(user, True)
        return f"{user.capitalize()} took the train to {description}"
    else:
        return f"{user.capitalize()} does not have a ticket, or is not at the station!"

def buy(user, amount_or_item, item_fallback):
    if error := check_user_exists(user): return error
    if not current_players[user]["location"] in ["town", "station", "docks"]: return f"{user.capitalize()} is not in the town locale!"
    item = item_fallback
    amount = 1
    if not amount_or_item.isdigit(): item = amount_or_item
    else: amount = int(amount_or_item)
    if item == "ticket":
        destination = item_fallback
        player = current_players[user]
        if player["gold"] < 10: return "I'm sorry but you're too poor to buy the exclusive travel pass."
        if not destination in library.DESTINATIONS_LIST: return f"You cannot purchase a ticket to the {destination}."
        player["gold"] -= 10
        player["ticket"] = destination
        return f"{user.capitalize()} bought a day ticket to the {destination}!"
    stock = ""
    for shop in shops_stock:
        if item in shops_stock[shop]: stock = shop
    if stock == "": return f"{item.capitalize()} is not in stock."           
    item_price = shops_stock[stock][item]["price"] * amount
    player = current_players[user]
    if shops_stock[stock][item]["amount"] < amount: return f"There are not enough {item}s in stock to purchase!"
    if player["gold"] < item_price: return f"{user.capitalize()} requires {item_price} gold to purchase {item} ({amount})."
    player["gold"] -= item_price
    buy_message = f"{user.capitalize()} bought a {item.capitalize()} for {item_price} gold!"
    if item in library.MARKET_ITEM_POOL["houses"]:
        logic.assign_player_housing(user, current_town, item)
        print("Test: ", current_town)
    else:
        if len(player["bag"]) >= player["carry_capacity"] and not item in player["bag"]: return f"{user.capitalize()} is carrying too much to buy {item.capitalize()}."
        player["bag"][item] = player["bag"].get(item, 0) + amount
    shops_stock[stock][item]["amount"] -= amount
    if shops_stock[stock][item]["amount"] <= 0: del shops_stock[stock][item]
    return buy_message

def sell(user, amount_or_item, item_fallback):
    if error := check_user_exists(user): return error
    user_data = current_players.get(user) or current_monsters.get(user)
    if user_data["location"] != "town": return f"{user.capitalize()} is not in town!"
    item = item_fallback
    amount = 1
    if not amount_or_item.isdigit(): item = amount_or_item
    else: amount = int(amount_or_item)
    stock = ""
    for shop in library.MARKET_ITEM_POOL:
        if item in library.MARKET_ITEM_POOL[shop]: stock = shop
    if stock == "": return f"No shop will take {item}!"
    if not item in user_data["bag"] and amount > 1: item = item[:-1]
    if not item in user_data["bag"]: return f"{user.capitalize()} cannot sell {item}! Be sure the {item} is not equipped!"
    if user_data["bag"][item] < amount: return f"{user.capitalize()} attempted to sell {amount} {item}s, but there was only {user_data["bag"][item]} to sell!"
    remove_result = remove_item(user_data, item, amount)
    if remove_result == False: return f"{user.capitalize()} does not have a {item} to drop!"
    base_price = library.MARKET_ITEM_POOL[stock][item] * amount
    sell_price = max(1, base_price // 2)
    user_data["gold"] += sell_price
    if item in shops_stock[stock]: shops_stock[stock][item]["amount"] += amount
    else: shops_stock[stock][item] = {"price": base_price, "amount": amount}
    return f"{user.capitalize()} sold {item} ({amount}) for {sell_price} gold!"

def restock(user, target):
    if error := check_user_exists(user): return error
    if target not in shops_stock: return f"{target.capitalize()} is not a shop."
    if current_players[user]["gold"] < 10: return f"Restocking a shop costs 10 gold!"
    current_players[user]["gold"] -= 10
    restock_message = logic.generate_stock(target)
    return restock_message

def brawl(user):
    if error := check_user_exists(user): return error
    if not user in areas["arena"]["players"]: return f"{user.capitalize()} is not in the arena!"
    if "arena" in areas_locked: return "The arena is already in use!"
    if not len(areas["arena"]["players"]) > 1: return f"{user.capitalize()} is the only one in the arena!"
    players = []
    for player in areas["arena"]["players"]:
        areas_locked.append("arena")
        players.append(player)
    message = " , ".join(p.capitalize() for p in players)
    return f"{user.capitalize()} has initiated a brawl in the arena! The following players are participating in the brawl: {message}"

def duel(user, target):
    if error := check_user_exists(user): return error
    if target in library.ARENA_BOSSES:
        spawn_monster(target, "arena")
        check_monsters_and_players("arena")
        booted_players = []
        for player in areas["arena"]["players"]:
            if player != user:
                current_players[player]["location"] = "town"
                booted_players.append(player)
        areas_locked.append("arena")
        if booted_players:
            message = " , ".join(p.capitalize() for p in booted_players)
            return f"{user.capitalize()} has challenged the {target.capitalize()} arena boss! The following players were booted out of the arena: {message}"
        return f"{user.capitalize()} has challenged the {target.capitalize()} arena boss!"
    if error := check_user_exists(target): return f"{target.capitalize()} is not a player!"
    if not user in areas["arena"]["players"] or not target in areas["arena"]["players"]: return f"{user.capitalize()} or {target.capitalize()} is not in the arena, duel cannot begin."
    if user == target: return f"Cannot duel yourself!"
    if "arena" in areas_locked: return "The arena is already in use!"
    booted_players = []
    for player in areas["arena"]["players"]:
        if player != user and player != target:
            current_players[player]["location"] = "town"
            booted_players.append(player)
    areas_locked.append("arena")
    if booted_players:
        message = " , ".join(p.capitalize() for p in booted_players)
        return f"{user.capitalize()} has initiated a duel with {target.capitalize()} in the arena! The following players were booted out of the arena: {message}"
    return f"{user.capitalize()} has initiated a duel with {target.capitalize()} in the arena!"

#___________________________________Action Checks___________________________________

def check_user_exists(user):
    if user in current_players or user in current_monsters: return None
    elif user in current_graveyard: return f"{user.capitalize()} is currently dead."
    else: return f"{user.capitalize()} is not a player! Type !join to begin playing or !load to load an existing character."

def check_target_exists(target, user, action_type):
    if target == "null": return f"No target! {action_type} failed!"
    user_data = current_players.get(user) or current_monsters.get(user)
    area = user_data["location"]
    if area == f"{user}_home" and target == user: return None
    if area == f"{user}_home" and target != user: return f"{user.capitalize()} cannot find {target}."
    if action_type == "revive":
        if target in current_graveyard:
            if current_graveyard[target]["location"] != user_data["location"]: return None
    if not target in (areas[area]["players"] + areas[area]["monsters"] + areas[area]["objects"]): return f"{user.capitalize()} cannot find {target}."
    if target in areas[area]["objects"]:
        if not target in library.INTERACTABLES: return f"{user.capitalize()} attempts to {action_type} the {target}, but it does nothing."
        if not action_type in library.INTERACTABLES[target]["required_action"]: return f"{user.capitalize()} attempts to {action_type} the {target}, but it does nothing."
    return None

def check_hit(user, target, action_type):
    return None if logic.hit_check(action_type) else f"{user.capitalize()} attempted to {action_type} {target.capitalize()}, but missed!"

def check_taunt(user_data, user, attack_type):
    if "taunted" in user_data["status"]:
        index = user_data["status"].index("taunted")
        taunt_target = user_data["status"][index + 1]
        if check_target_exists(taunt_target, user, attack_type) == None:
            return taunt_target
    return None

def parry_check(user, target, attack_type):
    user_data = current_players.get(user) or current_monsters.get(user)
    target_data = current_players.get(target) or current_monsters.get(target)
    if "parrying" in target_data["status"]:
        if attack_type in ["slash", "bash", "sweep", "stab", "punch", "kick", "slap"]:
            target_data["status"].remove("parrying")
            if "vulnerable" not in user_data["status"]:
                user_data["status"].append("vulnerable")
                logic.start_remove_status_timer(remove_status, user, "vulnerable")
                message = f"{user.capitalize()} attempted to {attack_type} {target.capitalize()}, but was parried! {user.capitalize()} is vulnerable!"
                return message
            return f"{user.capitalize()} attempted to {attack_type} {target.capitalize()}, but was parried!"
        else: target_data["status"].remove("parrying")
    return None

def interaction_check(user_data, action, target):
    if not target in areas[user_data["location"]]["objects"]: return None
    if target in library.INTERACTABLES:
        interaction = library.INTERACTABLES[target]
        if action in interaction["required_action"]:
            if interaction["required_item"]:
                required_item = interaction["required_item"]
                if not required_item in [user_data["main_hand"], user_data["off_hand"], user_data["armour"]] and not required_item in user_data["bag"]: return None
        logic.interact(interaction["results"], user_data["location"])
        return interaction["result_text"]
    return None

def check_target_survived(target):
    return target["hp"] > 0

def check_graveyard():
        if len(current_graveyard) > 0:
            print("People in graveyard, keep reviving.")
            logic.start_revive_timer(handle_player_revive)

def class_acquisition_check(user, class_name):
    user_data = current_players.get(user) or current_monsters.get(user)
    if not class_name in user_data["learned_classes"]:
        user_data["learned_classes"].append(class_name)
        logic.queue_action(logic.send_message, f"{user.capitalize()} has acquired the {class_name} class!")
    else: print("Test player already has class")

def mastery_check(user, target):
    user_data = current_players.get(user) or current_monsters.get(user)
    if not target in library.MASTERY_RESULTS: return None
    class_target = library.MASTERY_RESULTS[target]
    if class_target in user_data["learned_classes"] and target in library.MASTERY_REQUIREMENTS:
        mastery_requirements = library.MASTERY_REQUIREMENTS[target]
        pass_requirement = len(mastery_requirements)
        current_passes = 0
        for attribute, requirement in mastery_requirements.items():
            print(attribute, requirement)
            if attribute == "craft": current_passes += 1
            elif requirement == user_data[attribute]: current_passes += 1
        if current_passes >= pass_requirement:
            user_data["mastered_classes"].append(class_target)
            logic.queue_action(logic.send_message, f"{user.capitalize()} has mastered the {class_target} class!")
        else: print("Test checks failed do nothing")

def check_player_status(player, player_data):
    if player_data["class"] == "vampire":
        player_data["status"].append("bloodlust")
        logic.start_remove_status_timer(remove_status, player, "bloodlust")
        logic.queue_action(logic.send_message, f"{player.capitalize()} feels thirsty...")
    if player_data["class"] in library.TRANSFORMATION_CLASSES["revert_forms"]:
        player_data["status"].append("transformed")
        logic.start_remove_status_timer(remove_status, player, "transformed")
    if player_data["class"] == "hoarder": player_data["carry_capacity"] += 5
    if player_data["armour"] == "backpack": player_data["carry_capacity"] += 5

#___________________________________Helper Functions___________________________________

def add_player_to_cooldown(player, action):
    logic.players_on_action_cooldown[player] = library.ACTION_COOLDOWN_TIMES[action]

def get_weapon_damage(user, target, attack_type):
    user_data = current_players.get(user) or current_monsters.get(user)
    target_data = current_players.get(target) or current_monsters.get(target)
    main_hand = user_data["main_hand"]
    off_hand = user_data["off_hand"]
    if attack_type in library.DAMAGE_VALUES["empty"]: main_hand_damage = logic.get_damage(user_data, target_data, "empty", attack_type, True)
    elif attack_type in library.DAMAGE_VALUES[main_hand]: main_hand_damage = logic.get_damage(user_data, target_data, main_hand, attack_type, True)
    else: main_hand_damage = False
    if attack_type in library.DAMAGE_VALUES["empty"]: off_hand_damage = logic.get_damage(user_data, target_data, "empty", attack_type, False)
    elif attack_type in library.DAMAGE_VALUES[off_hand]: off_hand_damage = logic.get_damage(user_data, target_data, off_hand, attack_type, False)
    else: off_hand_damage = False
    print("Main hand damage:", main_hand_damage, "Off hand damage:", off_hand_damage)
    if isinstance(main_hand_damage, bool) and isinstance(off_hand_damage, bool): return f"{user.capitalize()} does not a weapon equipped that can perform the {attack_type} action!"
    if off_hand_damage > main_hand_damage:
        if off_hand in library.AMMO_TYPES: remove_item(user_data, library.AMMO_TYPES[off_hand])
        return off_hand_damage
    else:
        if main_hand in library.AMMO_TYPES: remove_item(user_data, library.AMMO_TYPES[main_hand])
        return main_hand_damage

def remove_item(user_data, item, amount = 1):
    if item in user_data["bag"]:
        user_data["bag"][item] -= amount
        if user_data["bag"][item] <= 0: del user_data["bag"][item]
    else: return False
    return True

def handle_player_death(player):
    current_graveyard[player] = current_players[player]
    current_graveyard[player]["status"] = []
    area = current_players[player]["location"]
    if area == "arena" and area in areas_locked: 
        areas_locked.remove(area)
        for monster in list(current_monsters):
            if current_monsters[monster]["location"] == "arena": del current_monsters[monster]
        areas[area]["monsters"] = []
    if area != f"{player}_home": areas[area]["players"].remove(player)
    else: current_graveyard[player]["location"] = "town"
    del current_players[player]
    if len(current_graveyard) == 1: logic.start_revive_timer(handle_player_revive)
    data.save_player_data("players.txt", current_players)
    data.save_player_data("graveyard.txt", current_graveyard)

def handle_player_revive():
    if len(current_graveyard) > 0:
        first_player = next(iter(current_graveyard))
        areas["town"]["players"].append(first_player)
        current_players[first_player] = current_graveyard[first_player]
        current_players[first_player]["location"] = "town"
        if current_players[first_player]["class"] in library.TRANSFORMATION_CLASSES["revert_forms"]:
            current_players[first_player]["status"].append("transformed")
            remove_status(first_player, "transformed")
        current_players[first_player]["hp"] = library.CLASS_HP_VALUES[current_graveyard[first_player]["class"]]
        if current_graveyard[first_player]["class"] in library.UNDEAD_CLASSES: logic.send_message(f"{first_player.capitalize()} rises from the grave! {first_player.capitalize()} returns as a {current_players[first_player]["class"].capitalize()}!")
        else: logic.send_message(f"{first_player.capitalize()} has been revived! {first_player.capitalize()} returns as a {current_players[first_player]["class"].capitalize()}. Remember to thank the necromancer!")
        del current_graveyard[first_player]
        data.save_graveyard_data("graveyard.txt", current_graveyard)
        data.save_player_data("players.txt", current_players)
        check_graveyard()

def spawn_monsters_in_area(area, notify_players = False):
    new_monsters = logic.generate_monsters(area)
    for monster in new_monsters:
        if not monster in current_monsters:
            spawn_monster(monster, area)
    check_monsters_and_players(area)
    if notify_players != False:
        print("This will probably need capitalize eventually, do something with new_monsters like a mini for loop or something?", new_monsters)
        logic.send_message(f"Monsters have spawned in the {area}! {new_monsters}")

def spawn_monster(monster, area):
    monster_data = library.MONSTER_VALUES[monster]
    new_monster = {"hp": library.CLASS_HP_VALUES[monster], "class" : monster, "mastery" : monster_data["mastery"], "gold": monster_data["gold"], "main_hand" : monster_data["main_hand"], "off_hand" : monster_data["off_hand"],
                   "armour" : monster_data["armour"], "bag" : monster_data["bag"], "actions": monster_data["actions"], "location" : area, "status" : monster_data["status"]}
    current_monsters[monster] = new_monster
    areas[area]["monsters"].append(monster)

def check_monsters_and_players(area):
    if areas[area]["monsters"] and areas[area]["players"]:
        for monster in areas[area]["monsters"]:
            monster_data = current_monsters[monster]
            print(monster, monster_data)
            logic.start_monster_action_timer(monster)

def handle_monster_death(monster, user):
    monster_checker = library.CLASS_AQUISITION_METHODS["slay_monster"]
    if user in current_players and monster in monster_checker: class_acquisition_check(user, monster_checker[monster])
    if user in current_players: mastery_check(user, monster)
    for id, quest in list(quests.items()):
        if monster == quest["target"]:
            user_data = current_players.get(user) or current_monsters.get(user)
            user_data["gold"] += quest["reward"]
            logic.queue_action(logic.send_message, f"{user} completed the quest: {quest["title"]}.")
            del quests[id]
            break
    monster_data = current_monsters[monster]
    area = current_monsters[monster]["location"]
    dropped_items = []
    if not area == "arena":
        gold_amount = monster_data["gold"]
        if gold_amount > 0:
            drop(monster, str(gold_amount), "gold" )
            dropped_items.append(f"{gold_amount} gold")
        for item, amount_or_random_item in list(monster_data.get("bag", {}).items()):
            if item == "random":
                random_item = logic.random_loot_drop(amount_or_random_item)
                drop(monster, "1", random_item)
                dropped_items.append(random_item)
            else:
                drop(monster, str(amount_or_random_item), item)
                dropped_items.append(f"{item} ({amount_or_random_item})")
    areas[area]["monsters"].remove(monster)
    del current_monsters[monster]
    if area == "arena" and not areas[area]["monsters"]: areas_locked.remove("arena")
    if area == "carriage" and not areas[area]["monsters"]:
        for user in areas[area]["players"]:
            user_data = current_players.get(user) or current_monsters.get(user)
            user_data["ticket"] = "station"
            board(user)
            user_data["ticket"] = "empty"
    if not areas[area]["monsters"] and not area == "arena": logic.start_monster_spawning_timer(spawn_monsters_in_area, area, True)
    if dropped_items: return f"The following items are dropped: {', '.join(dropped_items).capitalize()}."
    else: return f"No items were dropped."

def inflict_status(target, status):
    target_data = current_players.get(target) or current_monsters.get(target)
    if status not in target_data["status"]:
        target_data["status"].append(status)
        logic.start_remove_status_timer(remove_status, target, status)
        return f"{target.capitalize()} is inflicted with the {status} status!"
    return f"{target.capitalize()} already has the {status} status!"

def remove_status(target, status):
    target_data = current_players.get(target) or current_monsters.get(target)
    if target_data != None:
        if not status in target_data["status"]: return False
        if status == "taunted":
            index = target_data["status"].index("taunted")
            taunt_target = target_data["status"][index + 1]
            target_data["status"].remove(taunt_target)
            target_data["status"].remove(status)
            logic.send_message(f"{target.capitalize()} no longer has the {status} status.")
        elif status == "transformed":
            target_data["main_hand"] = "empty"
            target_data["off_hand"] = "empty"
            target_data["armour"] = "empty"
            target_data["status"].remove(status)
            target_data["hp"] = min([library.CLASS_HP_VALUES[target_data["class"]], target_data["hp"]])
            target_data["class"] = library.TRANSFORMATION_CLASSES["revert_forms"][target_data["class"]]
            logic.send_message(f"{target.capitalize()}'s transformation has worn off!")
        elif status == "infected":
            target_data["hp"] -= 3
            if target_data["hp"] > 0:
                logic.start_remove_status_timer(remove_status, target, status)
                logic.send_message(f"{target.capitalize()} takes 3 damage from the infection!")
            elif target in current_players:
                target_data["class"] = "zombie"
                handle_player_death(target)
                logic.send_message(f"{target.capitalize()} died from the infection of a zombie bite!")
            else:
                dropped_items = handle_monster_death(target, "")
                logic.send_message(f"{target.capitalize()} died from an infection! {dropped_items}")
        elif status == "anemia":
            target_data["status"].remove(status)
            logic.anemia_status_timeout(target, target_data)
        elif status == "bloodlust" and target_data["class"] == "vampire":
            if "satiated" in target_data["status"]:
                target_data["status"].remove("satiated")
                logic.start_remove_status_timer(remove_status, target, status)
                logic.send_message(f"{target.capitalize()} feels thirsty...")
            else:
                target_data["class"] = "none"
                handle_player_death(target)
                logic.send_message(f"{target.capitalize()} keels over from lack of blood!")
        elif status == "regenerating":
            if target_data["hp"] <= library.CLASS_HP_VALUES[target_data["class"]]:
                target_data["hp"] += 1
                logic.start_remove_status_timer(remove_status, target, status)
            if target_data["hp"] >= library.CLASS_HP_VALUES[target_data["class"]]:
                target_data["status"].remove(status)
                logic.send_message(f"{target.capitalize()} has max hp!")
        elif status in target_data["status"]:
            target_data["status"].remove(status)
            logic.send_message(f"{target.capitalize()} no longer has the {status} status.")

#___________________________________Data___________________________________

def add_player_to_current_players(player, player_data):
    current_players[player] = player_data
    areas["town"]["players"].append(player)
    check_player_status(player, player_data)

#___________________________________Initialization___________________________________

data.clear_log()
logic.queue_action(logic.send_message, "Twitch RPG is live! Type !start or !join to begin playing!")
areas = library.AREAS
spawn_monsters_in_area("plains")
spawn_monsters_in_area("forest")
spawn_monsters_in_area("cave")
spawn_monsters_in_area("glade")
spawn_monsters_in_area("graveyard")
spawn_monsters_in_area("crypt")
spawn_monsters_in_area("riverside")
spawn_monsters_in_area("tundra")
spawn_monsters_in_area("mountain")
spawn_monsters_in_area("steppes")
spawn_monsters_in_area("ruins")
spawn_monsters_in_area("carriage")
logic.generate_stock("weapons", True)
logic.generate_stock("armour", True)
logic.generate_stock("consumables", True)
logic.generate_stock("reagents", True)
logic.generate_stock("houses")
logic.generate_stock("fish", True)
logic.generate_quest()
current_town = data.load_town_data()
current_graveyard = data.load_all_player_data("graveyard.txt")
check_graveyard()
# current_players["test"] = logic.assign_stats()
# current_players["test"]["class"] = "ghoul"
# areas["town"]["players"].append("test")