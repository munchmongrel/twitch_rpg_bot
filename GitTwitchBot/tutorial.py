import server
import logic

players_in_tutorial = {}

steps = ["start", "stats", "inventory", "search", "areas", "enter", "punch", "take", "forage", "use", "change", "classes", "skills", "browse", "read", "end"]

tutorial_message = [
    "Welcome to Twitch RPG, a text based RPG that can be played directly in Twitch chat. First, type !stats",
    "Type !bag to check your inventory.",
    "Type !search or !look to check your surroundings.",
    "Type !map to see what areas you can travel to.",
    "To move to new areas, type !enter or !explore followed by the location you wish you travel to. Type !enter plains",
    "While adventuring you may come across monsters. Without a weapon, you'll be forced to fight unnarmed. Try to !slap, !punch, or !kick a target. Try to !punch something and don't stop until you've defeated it!",
    "Slain monsters will sometimes drop gold and items. Type !take to pick up items. You can also take multiple items by typing an amount. You can also use !drop to drop items in the same fashion. Try !take 3 gold",
    "While out in the wilds, you can forage for items. Type !forage",
    "Keep foraging until you acquire a berry. Type !use berry to eat it",
    "There are many classes out in the wilds, which grant various abilities. Change into a class by typing !change class. Try !change class herbalist",
    "You can always see what classes you have available by typing !classes. Try it now.",
    "You can check the abilities of a class with !skills. Try it now.",
    "Gold can be used to purchase items from the stores in town. Return to town with !enter town and type !browse to see the different stores.",
    "Items can be bought and sold with !buy and !sell followed by the item name. But items are expensive, and for that you'll need work. Check the questboard with !read quests or !read questboard while in town.",
    "Monsters on the questboard are usually extremely difficult, but come with unique rewards and classes. That's all I've got for you right now, so get out there and good luck!"
]

def toggle_tutorial(user):
    if user in players_in_tutorial:
        del players_in_tutorial[user]
        return "Stop tutorial"
    else:
        players_in_tutorial[user] = 1
        return tutorial_message[0]

def progress_tutorial(user, func):
    print(user, func)
    if user not in players_in_tutorial: return
    step = players_in_tutorial[user]
    if not func == steps[step]: return
    players_in_tutorial[user] += 1
    logic.queue_action(server.send_message, tutorial_message[step])
    if steps[players_in_tutorial[user]] == "end": del players_in_tutorial[user]