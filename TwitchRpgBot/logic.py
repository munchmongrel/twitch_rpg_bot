# Contains game logic, such as dice rolling or assigning stats to players

import random
import threading
import queue
import time
import library
import game
import data
from server import send_message

action_queue = queue.Queue()

players_on_action_cooldown = {}

#___________________________________Game Logic___________________________________

def assign_stats():
    gold : int = 0
    hp : int = 10
    stats = {"class": "none", "mastery" : "none", "hp": hp, "gold": gold, "main_hand" : "empty", "off_hand" : "empty", "armour" : "empty", "location" : "town", "ticket" : "empty", "status" : [], "carry_capacity" : 5, "bag" : {}, "learned_classes" : [], "mastered_classes" : []}
    return stats

def assign_player_housing(user, current_town, house_type):
    size = 0
    if house_type == "shack": size = 10
    elif house_type == "cottage": size = 15
    elif house_type == "townhouse": size = 20
    current_town["player_houses"][user] = {"storage" : {}, "pets" : [], "type" : house_type, "size" : size, "visitable" : False}
    data.save_town_data(current_town)

def hit_check(action_type):
    hit_chance = library.ACTION_HIT_CHANCES[action_type]
    return random.randint(0, 100) <= hit_chance

def crafting_check(crafting_chance):
    return random.randint(0, 100) <= crafting_chance

def get_damage(user_data, target_data, weapon, attack_type, is_main_hand = True,):
    if attack_type not in library.DAMAGE_VALUES[weapon]: return False
    if weapon in library.AMMO_TYPES:
        if not library.AMMO_TYPES[weapon] in user_data["bag"]: return False
    dice_amount, dice_type = library.DAMAGE_VALUES[weapon][attack_type]
    damage = roll_dice(dice_amount, dice_type)
    if is_main_hand == False: damage = damage // 2
    modified_damage = check_damage_modifiers(user_data, target_data, attack_type, damage)
    return modified_damage

def roll_dice(dice_amount: int, dice_type: int):
    i : int = 0
    total_score : int = 0
    while i < dice_amount:
        roll = random.randint(1, dice_type)
        total_score += roll
        i += 1
    return total_score

def check_damage_modifiers(user_data, target_data, attack_type, damage):
    user_class_checks = [user_data["class"], user_data["mastery"]]
    target_class_checks = [target_data["class"], target_data["mastery"]]
    if user_data["armour"] == "loincloth": damage += 1
    if "archer" in user_class_checks and attack_type == "shoot": damage += 3
    if "berserker" in user_class_checks: damage += min(library.CLASS_HP_VALUES[user_data["class"]] - user_data["hp"], 5)
    if "monk" in user_class_checks and attack_type in library.CLASS_ACTIONS["monk"]: damage += 5
    if "vampire" in user_class_checks and attack_type == "bite": damage += 6
    if "vampire" in user_class_checks and attack_type == "drain": damage += 3
    if "bear" in user_class_checks and attack_type == "bite": damage += 6
    if "paladin" in user_class_checks and attack_type == "cleanse": damage += 3
    if "drunkard" in user_class_checks and "drunk" in user_data["status"]: damage += 3
    if "drunkard" in target_class_checks: damage = max(damage - 3, 1)
    for item in [target_data["main_hand"], target_data["off_hand"], target_data["armour"]]:
        if item != "empty" and item in library.ARMOUR_VALUES:
            for category in library.DAMAGE_TYPES:
                if attack_type in library.DAMAGE_TYPES[category] and category in library.ARMOUR_VALUES[item]:
                    damage = max(damage - library.ARMOUR_VALUES[item][category], 1)
                    print("Test found relevant data:", attack_type, category, item)
    return damage

def random_loot_drop(loot):
    return random.choice(loot)

def forage_random_item(location):
    return random.choice(library.FORAGE_LOCATIONS[location])

def get_random_fish(location):
    return random.choice(library.FISHING_LOCATIONS[location])

def monster_action(monster):
    if monster in game.current_monsters and game.areas[game.current_monsters[monster]["location"]]["players"]:
        monster_data = game.current_players.get(monster) or game.current_monsters.get(monster)
        action = random.choice(library.MONSTER_VALUES[monster]["actions"])
        player = random.choice(game.areas[game.current_monsters[monster]["location"]]["players"])
        ally = random.choice(game.areas[game.current_monsters[monster]["location"]]["monsters"])
        if action == "heal": message = game.cast(monster, "heal", ally)
        elif action == "regenerate": message = game.cast(monster, "regenerate", monster)
        elif action in library.SPELLS: message = game.cast(monster, action, player)
        elif action == "bite": message = game.bite(monster, player)
        elif action == "pickpocket": message = game.pickpocket(monster, player)
        elif action == "parry": message = game.parry(monster)
        elif action == "feint": message = game.feint(monster, player)
        elif action == "taunt": message = game.taunt(monster, player)
        elif action == "sweep": message = game.attack(monster, player, action, "stunned")
        else: message = game.attack(monster, player, action)
        send_message(message)
        if monster in game.current_monsters:
            if game.areas[game.current_monsters[monster]["location"]]["players"]: start_monster_action_timer(monster)
    else: print("Monster or player do not exist.")

def enter_player_home(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    if user not in game.current_town["player_houses"]: return f"{user.capitalize()} does not own a house!"
    if user_data["location"] == f"{user}_home": return f"{user.capitalize()} is already at home!"
    game.areas["town"]["players"].remove(user)
    user_data["location"] = f"{user}_home"
    return f"{user.capitalize()} has entered their home."

def interact(results, target_location):
    print(results, target_location)
    for result, result_target in results.items():
        if result == "destroy":
            game.areas[target_location]["objects"].remove(result_target)
        elif result == "unlock":
            if result_target in game.areas_locked:
                game.areas_locked.remove(result_target)
        elif result == "read":
            print("Test")
        

#___________________________________Spells___________________________________

def catalyst_bypass_check(user_class, user_mastery, spell):
    bypass_catalyst_list = library.CLASS_BYPASS_CATALYST_LIST
    if not user_class in bypass_catalyst_list and not user_mastery in bypass_catalyst_list: return False
    if not spell in bypass_catalyst_list[user_class]: return False
    if user_class in bypass_catalyst_list and spell in bypass_catalyst_list[user_class]: return True
    if user_mastery in bypass_catalyst_list and spell in bypass_catalyst_list[user_mastery]: return True

def spell_damage_result(user, spell, damage, target, target_data):
    damage_result = f"{user.capitalize()} casts {spell} on {target.capitalize()}, dealing {damage} damage!"
    if target_data["hp"] <= 0:
        if target in game.current_players:
            game.handle_player_death(target)
            damage_result = f"{user.capitalize()} cast {spell}, dealing {damage} damage and slaying {target.capitalize()}!"
            return damage_result
        elif target in game.current_monsters:
            dropped_items = game.handle_monster_death(target, user)
            damage_result = " ".join([damage_result, dropped_items])
            return damage_result
    return damage_result

def regenerate(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    if "regenerating" in user_data["status"]: return f"{user.capitalize()} is already regenerating!"
    user_data["status"].append("regenerating")
    start_remove_status_timer(game.remove_status, user, "regenerating")
    return f"{user.capitalize()} begins regenerating."

def freeze(user, target):
    freeze_duration = 10
    target_data = game.current_players.get(target) or game.current_monsters.get(target)
    if target_data["armour"] != "empty":
        if "frost" in library.ARMOUR_VALUES[target_data["armour"]]: freeze_duration -= library.ARMOUR_VALUES[target_data["armour"]]["frost"]
    print("Freeze duration: ", freeze_duration)
    if target in players_on_action_cooldown: players_on_action_cooldown[target] += freeze_duration
    else: players_on_action_cooldown[target] = freeze_duration
    return f"{user.capitalize()} casts freeze on {target.capitalize()}! {target.capitalize()} is frozen for {freeze_duration} seconds!"

def fireball(user, target):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    target_data = game.current_players.get(target) or game.current_monsters.get(target)
    damage = 15
    modified_damage = check_damage_modifiers(user_data, target_data, "fireball", damage)
    target_data["hp"] -= modified_damage
    damage_result = spell_damage_result(user, "fireball", modified_damage, target, target_data)
    return damage_result

def heal(user, target):
    target_data = game.current_players.get(target) or game.current_monsters.get(target)
    max_hp_value = library.CLASS_HP_VALUES[target_data["class"]]
    heal_amount = random.randint(1, 10)
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    if user_data["class"] == "paladin": heal_amount = max(1, heal_amount - 3)
    if target_data["class"] in library.UNDEAD_CLASSES:
        heal_damage = heal_amount + 5
        if user_data["class"] == "paladin": heal_damage = heal_damage + 3
        user_data = game.current_players.get(user) or game.current_monsters.get(user)
        modified_damage = check_damage_modifiers(user_data, target_data, "heal", heal_damage)
        target_data["hp"] -= modified_damage
        damage_result = spell_damage_result(user, "heal", modified_damage, target, target_data)
        return damage_result
    if target_data["hp"] < max_hp_value:
        actual_heal = min(heal_amount, max_hp_value - target_data["hp"])
        target_data["hp"] += actual_heal
        if user == target: return f"{user.capitalize()} heals themselves for {actual_heal}!"
        return f"{user.capitalize()} casts heal on {target.capitalize()}, restoring {actual_heal} hp!"
    return f"{user.capitalize()} attempts to cast heal on {target.capitalize()}, but {target.capitalize()} was already at max hp!"

def clot(user, target):
    target_data = game.current_players.get(target) or game.current_monsters.get(target)
    if "anemia" in target_data["status"]:
        target_data["status"].remove("anemia")
        return f"{user.capitalize()} casts clot on {target.capitalize()}, curing the anemia status!"
    elif target_data["class"] not in library.UNDEAD_CLASSES:
        damage = int(library.CLASS_HP_VALUES[target_data["class"]] / 5)
        user_data = game.current_players.get(user) or game.current_monsters.get(user)
        modified_damage = check_damage_modifiers(user_data, target_data, "clot", damage)
        target_data["hp"] -= modified_damage
        damage_result = spell_damage_result(user, "clot", modified_damage, target, target_data)
        return damage_result
    else: return f"{user.capitalize()} cast clot on {target.capitalize()}, but nothing happened!"

def cleanse(user, target):
    target_data = game.current_players.get(target) or game.current_monsters.get(target)
    if "infected" in target_data["status"]:
        target_data["status"].remove("infected")
        return f"{user.capitalize()} casts cleanse on {target.capitalize()}, curing the infected status!"
    elif target_data["class"] in library.UNDEAD_CLASSES:
        damage = int(library.CLASS_HP_VALUES[target_data["class"]] / 5)
        user_data = game.current_players.get(user) or game.current_monsters.get(user)
        modified_damage = check_damage_modifiers(user_data, target_data, "cleanse", damage)
        target_data["hp"] -= modified_damage
        damage_result = spell_damage_result(user, "cleanse", modified_damage, target, target_data)
        return damage_result
    else: return f"{user.capitalize()} cast cleanse on {target.capitalize()}, but nothing happened!"

def revive(user, target):
    if target in game.current_graveyard:
        target_data = game.current_graveyard.get(target)
        game.current_players[target] = target_data
        game.areas[target_data["location"]]["players"].append(target)
        del game.current_graveyard[target]
        if target_data["class"] in library.UNDEAD_CLASSES:
            target_data["class"] = "none"
            return f"{user.capitalize()} revives {target.capitalize()}, cleansing them of their undead status!"
        return f"{user.capitalize()} revives {target.capitalize()}!"
    if not target in game.current_players and not target in game.current_monsters: return f"{user.capitalize()} cannot find {target.capitalize()}!"
    target_data = game.current_players.get(target) or game.current_monsters.get(target)
    if not target_data["class"] in library.UNDEAD_CLASSES: return f"{user.capitalize()} cast revive on {target.capitalize()}, which has no effect!"
    if random.randint(0, 100) <= 75:
        if target in game.current_players:
            target_data["class"] = "none"
            game.handle_player_death(target)
            return f"{user.capitalize()} cast revive on {target.capitalize()}, instantly vaporizing them!"
        game.handle_monster_death(target, user)
        return f"{user.capitalize()} cast revive on {target.capitalize()}, instantly vaporizing them!"
    return f"{user.capitalize()} cast revive on {target.capitalize()}, but the spell failed to purge the vile undead!"

def drain(user, target):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    taunt_target = game.check_taunt(user_data, user, "drain")
    if taunt_target != None: target = taunt_target
    target_data = game.current_players.get(target) or game.current_monsters.get(target)
    if user_data == None or target_data == None: return f"{user.capitalize()} or {target.capitalize()} do not exist!"
    drain_damage = roll_dice(2, 3)
    modified_damage = check_damage_modifiers(user_data, target_data, "drain", drain_damage)
    actual_damage = min(target_data["hp"], modified_damage)
    target_data["hp"] -= actual_damage
    damage_result = f"{user.capitalize()} successfully cast drain on {target.capitalize()} for {actual_damage} damage!"
    drain_result = f"{user.capitalize()} gains {actual_damage} hp!"
    if target_data["hp"] <= 0:
        damage_result = f"{target.capitalize()} was slain by {user.capitalize()}'s drain!"
        if target in game.current_players:
            game.handle_player_death(target)
        elif target in game.current_monsters:
            dropped_items = game.handle_monster_death(target, user)
            damage_result = " ".join([damage_result, dropped_items])
    user_updated_hp = user_data["hp"] + actual_damage
    user_max_drain_hp = library.CLASS_HP_VALUES[user_data["class"]] + 20
    if user_data["hp"] >= user_max_drain_hp: drain_result = f"{user.capitalize()}'s hp has reached the drain limit!"
    elif user_updated_hp > user_max_drain_hp:
        drain_result = f"{user.capitalize()} drains {user_max_drain_hp - user_data["hp"]} hp! {user.capitalize()}'s hp has reached the drain limit!"
        user_data["hp"] = user_max_drain_hp
    else: user_data["hp"] += actual_damage
    final_message = " ".join([damage_result, drain_result])
    if user in game.current_players or target in game.current_players: data.save_player_data("players.txt", game.current_players)
    return final_message

def explosion(user):
    user_data = game.current_players.get(user) or game.current_monsters.get(user)
    user_location = game.areas[user_data["location"]]
    explosion_damage = random.randint(10, 20)
    if not hit_check("explosion"):
        modified_damage = check_damage_modifiers(user_data, user_data, "explosion", explosion_damage)
        user_data["hp"] -= modified_damage
        if user_data["hp"] <= 0:
            if user in game.current_players:
                game.handle_player_death(user)
            elif user in game.current_monsters:
                dropped_items = game.handle_monster_death(user, "")
                return f"{user.capitalize()} attempted to cast explosion. They exploded. {dropped_items}"
            return f"{user.capitalize()} attempted to cast explosion. They exploded. RIP in pieces."
        return f"{user.capitalize()} attempted to cast explosion. The spell backfired, dealing {modified_damage} damage!"
    dead_monsters = []
    dead_players = []
    cumulative_damage = 0
    filtered_players = [p for p in user_location["players"] if p != user]
    filtered_monsters = [m for m in user_location["monsters"] if m != user]
    if not filtered_players and not filtered_monsters: return f"{user.capitalize()} cast explosion, but it hit no one."
    if user_location["monsters"]:
        for monster in filtered_monsters:
            monster_data = game.current_monsters[monster]
            modified_damage = check_damage_modifiers(user_data, monster_data, "explosion", explosion_damage)
            monster_data["hp"] -= modified_damage
            cumulative_damage += modified_damage
            if monster_data["hp"] <= 0:
                dead_monsters.append(monster)
    if user_location["players"]:
        for player in filtered_players:
            player_data = game.current_players[player]
            modified_damage = check_damage_modifiers(user_data, player_data, "explosion", explosion_damage)
            player_data["hp"] -= modified_damage
            cumulative_damage += modified_damage
            if player_data["hp"] <= 0:
                dead_players.append(player)
    if dead_monsters:
        for monster in dead_monsters:
            dropped_items = game.handle_monster_death(monster, user)
            queue_action(send_message, f"{monster.capitalize()} was slain. {dropped_items}")
    if dead_players:
        for player in dead_players:
            game.handle_player_death(player)
            queue_action(send_message, f"{player.capitalize()} was slain by {user.capitalize()}'s explosion!")
    return f"{user.capitalize()} cast explosion, dealing a total of {cumulative_damage} damage!"

#___________________________________Timers___________________________________

def start_revive_timer(callback):
    threading.Timer(library.revive_time, queue_action, args = (callback,)).start()

def start_monster_spawning_timer(callback, area, notify_players = False):
    threading.Timer(library.monster_spawn_time, queue_action, args = (callback, area, notify_players)).start()

def start_monster_action_timer(monster):
    if monster in game.current_monsters:
        times = library.MONSTER_VALUES[monster]["decision_times"]
        decision_time = random.randint(times[0], times[1])
        print(monster, "Decision time:", decision_time)
        threading.Timer(decision_time, queue_action, args = (monster_action, monster)).start()

def start_remove_status_timer(callback, target, status):
    threading.Timer(library.REMOVE_STATUS_TIMES[status], queue_action, args = (callback, target, status)).start()

def start_fishing_timer(player):
    fishing_time = random.randint(10, 60)
    player_data = game.current_players.get(player) or game.current_monsters.get(player)
    player_data["status"].append("fishing...")
    threading.Timer(fishing_time, queue_action, args = (finish_fishing_timer, player)).start()

#___________________________________Get Information___________________________________

def generate_shop_message(stock):
    stock_list = " | ".join(f"{item.capitalize()} x{data['amount']} ({data['price']}g)" for item, data in stock.items())
    return f"{stock_list}"

def get_guide_information(category):
    if category == "null" or category == "general": return "Welcome to the guide, please specify a topic to learn more. Type !guide topics to see the available topics to read."
    if not category in library.GUIDES: return f"{category.capitalize()} is not an available topic at the moment, the guide is still under construction."
    information = library.GUIDES[category]
    return information

def get_travel_options(user_location):
    return " | ".join(library.DESTINATIONS_LIST[user_location])

#___________________________________Timeouts___________________________________

def anemia_status_timeout(target, target_data):
    if random.randint(1, 100) >= 80:
        target_data["class"] = "vampire"
        target_data["hp"] = library.CLASS_HP_VALUES["vampire"]
        target_data["status"].append("bloodlust")
        start_remove_status_timer(game.remove_status, target, "bloodlust")
        send_message(f"{target.capitalize()} has contracted vampirism! {target.capitalize()} feels thirsty...")
    else:
        target_data["class"] = "ghoul"
        target_data["hp"] = library.CLASS_HP_VALUES["ghoul"]
        send_message(f"{target.capitalize()} has become a ghoul!")

def finish_fishing_timer(player):
    player_data = game.current_players.get(player) or game.current_monsters.get(player)
    if "fishing..." in player_data["status"]:
        if player_data["class"] == "angler": threading.Timer(5, remove_fishing_status, args = (player,)).start()
        else: threading.Timer(3, remove_fishing_status, args = (player,)).start()
        player_data["status"].remove("fishing...")
        player_data["status"].append("FISH!!!")
        send_message(f"{player.capitalize()} feels a bite! Type !fish now!!!")

def remove_fishing_status(player):
    player_data = game.current_players.get(player) or game.current_monsters.get(player)
    player_data["status"].remove("FISH!!!")

#___________________________________Generators___________________________________

def generate_quest():
    monsters = ["vampire", "monk", "paladin", "hemogoblin", "mammoth", "berserker"]
    target = random.choice(monsters)
    gold = random.randint(25, 50)
    id = len(game.quests)
    game.quests[id] = {"title": f"Defeat the {target.capitalize()}", "target": target, "reward": gold}

def generate_monsters(area):
    monster_amount = random.randint(1, len(library.MONSTER_SPAWN_LOCATIONS[area]))
    selected_monsters = random.sample(library.MONSTER_SPAWN_LOCATIONS[area], monster_amount)
    return selected_monsters

def generate_stock(shop, restock = False, notify_players = False):
    stock_amount = random.randint(1, min(5, len(library.MARKET_ITEM_POOL[shop])))
    if shop == "fish": stock_amount = 0
    selected_items = random.sample(list(library.MARKET_ITEM_POOL[shop].keys()), stock_amount)
    stock_quantity = random.randint(1, 5)
    new_stock = {item: {"price": library.MARKET_ITEM_POOL[shop][item], "amount": stock_quantity} for item in selected_items}
    game.shops_stock[shop] = new_stock
    if restock:
        new_restock_shop = random.choice(list(library.MARKET_ITEM_POOL.keys()))
        threading.Timer(library.refresh_shop_time, queue_action, args = (generate_stock, new_restock_shop, True, False)).start()
    stock_list = " | ".join(f"{item.capitalize()} x{data['amount']} ({data['price']}g)" for item, data in new_stock.items())
    restock_message = f"The {shop} have restocked! New stock: {stock_list}"
    if shop == "fish": restock_message = "The fishmonger needs more fish!"
    if notify_players == True: send_message(restock_message)
    return restock_message

#___________________________________Queues___________________________________

def cooldown_worker():
    while True:
        to_remove = []
        for user in list(players_on_action_cooldown):
            players_on_action_cooldown[user] -= 1
            if players_on_action_cooldown[user] <= 0:
                to_remove.append(user)
        for user in to_remove:
            del players_on_action_cooldown[user]
        data.save_action_cooldown(players_on_action_cooldown)
        time.sleep(1)

def action_worker():
    while True:
        if not action_queue.empty():
            func, args, kwargs = action_queue.get()
            func(*args, **kwargs)
            action_queue.task_done()
            time.sleep(6)
        else:
            time.sleep(1)

def queue_action(func, *args, **kwargs):
    action_queue.put((func, args, kwargs))

threading.Thread(target = action_worker, daemon = True).start()
threading.Thread(target = cooldown_worker, daemon = True).start()
