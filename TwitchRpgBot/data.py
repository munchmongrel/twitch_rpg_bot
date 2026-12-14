# Contains the all functions relating to saving and loading data to be used in the game.

import os
import json

# Add the base folder path here that contains all of the txt files for save data etc
folder_path = r""
song_data_path = os.path.join(folder_path, "song.txt")
town_data_path = os.path.join(folder_path, "town.txt")
action_cooldown_path = os.path.join(folder_path, "action_cooldown_timer.txt")
nightbot_token_data_path = os.path.join(folder_path, "access_token.txt")
chatlog_path = os.path.join(folder_path, "chat_log.txt")

chatlog = []

#___________________________________Chat Log___________________________________

def update_chat_log(new_message):
    with open(chatlog_path, "w", encoding="utf-8") as file:
        file.write("-" * 40 + "\n")
        file.write("Log\n")
        file.write("-" * 40 + "\n")
        for message in chatlog:
            file.write(f"{message}\n")
            file.write("-" * 40 + "\n")
        file.write(f"{new_message}\n")
        chatlog.append(new_message)
        if len(chatlog) >= 5:
            chatlog.pop(0)
        print(chatlog)

def clear_log():
    with open(chatlog_path, "w", encoding="utf-8") as file:
        file.write("-" * 40 + "\n")
        file.write("Log\n")
        file.write("-" * 40 + "\n")

#___________________________________Saving___________________________________

def save_action_cooldown(cooldown_dict):
    with open(action_cooldown_path, "w", encoding="utf-8") as file:
        file.write("Players on cooldown\n")
        for user, time_left in cooldown_dict.items():
            file.write(f"{user}: {time_left} | ")

def save_graveyard_data(txt_file, data):
    path = os.path.join(folder_path, txt_file)
    with open(path, "w", encoding = "utf-8") as file:
        for name, stats in data.items():
            bag_contents = ",".join(f"{item}={amount}" for item, amount in stats["bag"].items()) if stats["bag"] else ""
            learned_classes = ",".join(stats["learned_classes"]) if stats["learned_classes"] else ""
            mastered_classes = ",".join(stats["mastered_classes"]) if stats["mastered_classes"] else ""
            file.write(f"{name}|{stats["class"]}|{stats["mastery"]}|{stats["hp"]}|{stats["gold"]}|{stats["main_hand"]}|{stats["off_hand"]}|{stats["armour"]}|{bag_contents}|{learned_classes}|{mastered_classes}\n")

def save_player_data(txt_file, data):
    existing_data = load_all_player_data(txt_file)
    existing_data.update(data)
    path = os.path.join(folder_path, txt_file)
    with open(path, "w", encoding="utf-8") as file:
        for name, stats in existing_data.items():
            bag_contents = ",".join(f"{item}={amount}" for item, amount in stats["bag"].items()) if stats["bag"] else ""
            learned_classes = ",".join(stats["learned_classes"]) if stats["learned_classes"] else ""
            mastered_classes = ",".join(stats["mastered_classes"]) if stats["mastered_classes"] else ""
            file.write(f"{name}|{stats["class"]}|{stats["mastery"]}|{stats["hp"]}|{stats["gold"]}|{stats["main_hand"]}|{stats["off_hand"]}|{stats["armour"]}|{bag_contents}|{learned_classes}|{mastered_classes}\n")

def save_town_data(data):
    if data is None: data = {"player_houses": {}}
    with open(town_data_path, "w", encoding = "utf-8") as file: json.dump(data, file)

def save_song_track(now_playing):
        with open(song_data_path, "w", encoding = "utf-8") as file:
            file.write(now_playing)
        print(f"Data successfully written to {song_data_path}")

#___________________________________Loading___________________________________

def load_all_player_data(txt_file):
    path = os.path.join(folder_path, txt_file)
    data = {}
    with open(path, "r", encoding = "utf-8") as file:
        for line in file:
            parts = line.strip().split("|")
            name = parts[0]
            class_type = parts[1]
            mastery = parts[2]
            hp = int(parts[3])
            gold = int(parts[4])
            main_hand = parts[5]
            off_hand = parts[6]
            armour = parts[7]
            bag = {}
            if parts[8]:
                for entry in parts[8].split(","):
                    if "=" in entry:
                        item, amount = entry.split("=")
                        bag[item] = int(amount)
                    else: print("Error: No = to separate item and amount")
            else: print("Nothing in bag saved data")
            learned_classes = parts[9].split(",") if parts[9] else []
            mastered_classes = parts[10].split(",") if parts[10] else []
            data[name] = {"class": class_type, "mastery" : mastery, "hp": hp, "gold": gold, "ticket" : "empty", "main_hand": main_hand, "off_hand" : off_hand, "armour": armour,
                          "location" : "town", "status" : [], "carry_capacity" : 5, "bag": bag, "learned_classes" : learned_classes, "mastered_classes" : mastered_classes}
    return data

def load_player(player, txt_file):
    path = os.path.join(folder_path, txt_file)
    with open(path, "r", encoding = "utf-8") as file:
        for line in file:
            parts = line.strip().split("|")
            name = parts[0]
            if name == player:
                return {
                    "class" : parts[1],
                    "mastery" : parts[2],
                    "hp" : int(parts[3]),
                    "gold" : int(parts[4]),
                    "main_hand" : parts[5],
                    "off_hand" : parts[6],
                    "armour" : parts[7],
                    "location" : "town",
                    "ticket" : "empty",
                    "status" : [],
                    "carry_capacity" : 5,
                    "bag" : {item: int(amount) for item, amount in (entry.split("=") for entry in parts[8].split(","))} if parts[8] else {},
                    "learned_classes" : parts[9].split(",") if parts[9] else [],
                    "mastered_classes" : parts[10].split(",") if parts[10] else [],
                }
        return None

def load_town_data():
    if not os.path.exists(town_data_path) or os.path.getsize(town_data_path) == 0: return {"player_houses": {}}
    with open(town_data_path, "r", encoding = "utf-8") as file: return json.load(file)

def load_access_token():
    with open(nightbot_token_data_path, "r", encoding = "utf-8") as file:
        data = file.read().strip()
        return f"{data}"

def load_discord_access_token():
    with open(r"D:\Streaming\Server\SaveData\DiscordWebhooks\access_token.txt", "r", encoding = "utf-8") as file:
        data = file.read().strip()
        return f"{data}"

# def load_discord_webhook():
#     with open(discord_url_path, "r", encoding = "utf-8") as file:
#         data = file.read().strip()
#         return f"{data}"

def load_discord_location_webhook(location):
    # webhook = discord_webhooks[location]
    webhook = rf"D:\Streaming\Server\SaveData\DiscordWebhooks\{location}_webhook.txt"
    with open(webhook, "r", encoding = "utf-8") as file:
        data = file.read().strip()
        return f"{data}"
