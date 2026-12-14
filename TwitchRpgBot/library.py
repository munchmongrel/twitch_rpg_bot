# Contains game constants to be referenced when needed

#___________________________________Timer Values___________________________________

revive_time : int = 30
monster_spawn_time : int = 300
refresh_shop_time: int = 1200

ACTION_COOLDOWN_TIMES = {
    "sleep" : 60,
    "fish" : 10,
    "shapeshift" : 10,
    "pickpocket" : 5,
    "heal" : 15,
    "drain" : 20,
    "cleanse" : 10,
    "clot" : 10,
    "revive" : 30,
    "explosion" : 30,
    "slash" : 10,
    "bash" : 12,
    "stab" : 11,
    "parry" : 5,
    "feint" : 5,
    "feint" : 5,
    "taunt" : 10,
    "forage" : 5,
    "slap" : 5,
    "punch" : 6,
    "kick" : 7,
    "bite" : 8,
    "fireball" : 10,
    "sweep" : 15,
    "change_mastery" : 60,
    "shoot" : 5,
    "riposte" : 5,
}

REMOVE_STATUS_TIMES = {
    "taunted" : 60,
    "parrying" : 15,
    "vulnerable" : 5,
    "infected" : 30,
    "anemia" : 300,
    "bloodlust" : 600,
    "transformed" : 300,
    "drunk" : 300,
    "stunned" : 3,
    "regenerating" : 10,
}

#___________________________________Area Values___________________________________

AREAS = {
    "town" : {"players" : [], "monsters" : [], "items" : {}, "objects" : ["questboard"]},
    "inn" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []},
    "arena" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []},
    "docks" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []},
    "station" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []},
    "carriage" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []},
    
    "plains" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []},
    "steppes" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []},
    "ruins" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []},
    
    "forest" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []}, 
    "cave" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []}, 
    "riverside" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []}, 
    "glade" : {"players" : [], "monsters" : [], "items" : {}, "objects" : ["statue"]}, 
    "thicket" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []}, 

    "graveyard" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []}, 
    "crypt" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []}, 
    "tomb" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []},

    "tundra" : {"players" : [], "monsters" : [], "items" : {}, "objects" : ["icewall"]},
    "mountain" : {"players" : [], "monsters" : [], "items" : {}, "objects" : []},
    }

AREA_DESCRIPTIONS = {
    "town" : "town.",
    "inn" : "inn.",
    "arena" : "the arena. A bloodstained sign reads: Challenge the mighty paladin, monk and elementalist!",
    "plains" : "plains.",
    "forest" : "forest.",
    "cave" : "cave.",
    "riverside" : "riverside.",
    "glade" : "a small clearing in the forest. A statue of the mythical ice bear stands proudly under the trees.",
    "graveyard" : "graveyard.",
    "crypt" : "crypt.",
    "tomb" : "tomb.",
    "tundra" : "tundra.",
    "mountain" : "mountain.",
    "thicket" : "thicket.",
    "steppes" : "steppes.",
    "docks" : "docks",
    "station" : "station.",
    "ruins" : "ruins.",
    "carriage" : "a carriage upon the Rookie Express, hurtling along rickety rails. A terrible mistake."
}

DESTINATIONS_LIST = {
    "town": ["inn", "arena", "forest", "graveyard", "tundra", "plains", "docks", "station"],
    "plains" : ["town", "steppes", "forest"],
    "steppes" : ["plains", "riverside", "ruins"],
    "inn": ["town"],
    "arena": ["town"],
    "forest": ["town", "cave", "riverside", "glade", "plains"],
    "cave": ["forest"],
    "riverside": ["forest", "steppes"],
    "graveyard": ["town", "crypt"],
    "crypt": ["graveyard"],
    "tomb": ["crypt"],
    "glade": ["forest", "thicket"],
    "thicket": ["glade", "ruins"],
    "mountain": ["tundra"],
    "tundra": ["mountain", "town"],
    "home": ["town"],
    "docks" : ["town"],
    "station" : ["town"],
    "ruins" : ["steppes", "thicket"],
}

#___________________________________Monster Values___________________________________

MONSTER_VALUES = {
    "goblin" : {"mastery" : "none", "gold" : 5, "main_hand" : "dagger", "off_hand" : "empty", "armour" : "empty", "bag" : {"dagger" : 1}, "actions" : ["pickpocket", "stab"], "status" : [], "decision_times" : [10, 20]},
    "kobold" : {"mastery" : "none", "gold" : 7, "main_hand" : "dagger", "off_hand" : "empty", "armour" : "empty", "bag" : {}, "actions" : ["slash", "parry"], "status" : [], "decision_times" : [10, 30]},
    "troll" : {"mastery" : "none", "gold" : 10, "main_hand" : "club", "off_hand" : "empty", "armour" : "empty", "bag" : {}, "actions" : ["punch", "kick", "bash", "regenerate"], "status" : [], "decision_times" : [2, 6]},
    "hobgoblin" : {"mastery" : "none", "gold" : 8, "main_hand" : "club", "off_hand" : "dagger", "armour" : "empty", "bag" : {}, "actions" : ["bash", "stab", "taunt"], "status" : [], "decision_times" : [10, 15]},
    "hemogoblin" : {"mastery" : "none", "gold" : 25, "main_hand" : "dagger", "off_hand" : "empty", "armour" : "empty", "bag" : {"potion" : 1}, "actions" : ["drain", "stab", "drain"], "status" : [], "decision_times" : [10, 15]},
    "slime" : {"mastery" : "none", "gold" : 3, "main_hand" : "empty", "off_hand" : "empty", "armour" : "empty", "bag" : {"calendula" : 1}, "actions" : ["slap"], "status" : [], "decision_times" : [30, 60]},
    "zombie" : {"mastery" : "none", "gold" : 3, "main_hand" : "empty", "off_hand" : "empty", "armour" : "empty", "bag" : {}, "actions" : ["bite"], "status" : [], "decision_times" : [25, 50]},
    "skeleton" : {"mastery" : "none", "gold" : 0, "main_hand" : "cutlass", "off_hand" : "empty", "armour" : "empty", "bag" : {}, "actions" : ["slash", "parry", "feint"], "status" : [], "decision_times" : [10, 15]},
    "ghoul" : {"mastery" : "none", "gold" : 0, "main_hand" : "club", "off_hand" : "empty", "armour" : "empty", "bag" : {}, "actions" : ["bash", "taunt", "bite"], "status" : [], "decision_times" : [10, 30]},
    "vampire" : {"mastery" : "none", "gold" : 50, "main_hand" : "rapier", "off_hand" : "empty", "armour" : "empty", "bag" : {"bloodvial" : 1}, "actions" : ["stab", "drain", "bite"], "status" : [], "decision_times" : [8, 13]},
    "monk" : {"mastery" : "none", "gold" : 0, "main_hand" : "empty", "off_hand" : "empty", "armour" : "empty", "bag" : {}, "actions" : ["kick", "punch", "slap"], "status" : [], "decision_times" : [5, 6]},
    "bear" : {"mastery" : "none", "gold" : 0, "main_hand" : "claw", "off_hand" : "claw", "armour" : "hide", "bag" : {"hide" : 1}, "actions" : ["slash", "bite"], "status" : [], "decision_times" : [10, 15]},
    "paladin" : {"mastery" : "none", "gold" : 0, "main_hand" : "warhammer", "off_hand" : "pavise", "armour" : "platemail", "bag" : {}, "actions" : ["bash", "heal"], "status" : [], "decision_times" : [11, 16]},
    "kelpie" : {"mastery" : "none", "gold" : 0, "main_hand" : "empty", "off_hand" : "empty", "armour" : "empty", "bag" : {"random" : ["trout", "sturgeon", "wishfish"]}, "actions" : ["kick", "bite", "kick"], "status" : [], "decision_times" : [10, 15]},
    "bugbear" : {"mastery" : "none", "gold" : 18, "main_hand" : "club", "off_hand" : "pavise", "armour" : "platemail", "bag" : {}, "actions" : ["bash", "taunt"], "status" : [], "decision_times" : [10, 15]},
    "elementalist" : {"mastery" : "none", "gold" : 0, "main_hand" : "staff", "off_hand" : "buckler", "armour" : "platemail", "bag" : {}, "actions" : ["fireball"], "status" : [], "decision_times" : [10, 15]},
    "banshee" : {"mastery" : "none", "gold" : 0, "main_hand" : "empty", "off_hand" : "empty", "armour" : "empty", "bag" : {"scripture" : 1}, "actions" : ["freeze"], "status" : [], "decision_times" : [13, 16]},
    "yeti" : {"mastery" : "monk", "gold" : 0, "main_hand" : "empty", "off_hand" : "empty", "armour" : "hide", "bag" : {}, "actions" : ["taunt", "kick", "punch"], "status" : [], "decision_times" : [10, 12]},
    "mammoth" : {"mastery" : "none", "gold" : 0, "main_hand" : "tusk", "off_hand" : "empty", "armour" : "hide", "bag" : {"hide" : 1}, "actions" : ["sweep", "bash"], "status" : [], "decision_times" : [15, 20]},
    "cryomancer" : {"mastery" : "none", "gold" : 10, "main_hand" : "empty", "off_hand" : "empty", "armour" : "parka", "bag" : {}, "actions" : ["freeze", "sweep"], "status" : [], "decision_times" : [8, 13]},
    "berserker" : {"mastery" : "none", "gold" : 15, "main_hand" : "hatchet", "off_hand" : "empty", "armour" : "loincloth", "bag" : {}, "actions" : ["slash"], "status" : [], "decision_times" : [14, 16]},
    "centaur" : {"mastery" : "none", "gold" : 5, "main_hand" : "bow", "off_hand" : "empty", "armour" : "empty", "bag" : {"arrow" : 15}, "actions" : ["shoot", "kick"], "status" : [], "decision_times" : [5, 8]},
    "hoarder" : {"mastery" : "none", "gold" : 5, "main_hand" : "dagger", "off_hand" : "empty", "armour" : "empty", "bag" : {"random" : ["wishfish", "dagger", "buckler", "tunic", "scripture", "potion"]}, "actions" : ["stab"], "status" : [], "decision_times" : [5, 18]},
    "conductor" : {"mastery" : "berserker", "gold" : 5, "main_hand" : "warhammer", "off_hand" : "staff", "armour" : "platemail", "bag" : {"trainpass" : 1}, "actions" : ["bash", "fireball", "heal"], "status" : [], "decision_times" : [10, 11]},
    }

MONSTER_SPAWN_LOCATIONS = {
    "plains" : ["kobold", "slime"],
    "steppes" : ["centaur"],
    "forest" : ["goblin", "bugbear"],
    "cave" : ["hemogoblin", "hobgoblin"],
    "graveyard" : ["zombie", "skeleton"],
    "crypt" : ["vampire", "ghoul"],
    "riverside" : ["kelpie"],
    "glade" : ["troll", "bear"],
    "tundra" : ["banshee", "yeti"],
    "mountain" : ["cryomancer", "mammoth", "berserker"],
    "ruins" : ["hoarder"],
    "carriage" : ["conductor"]
}

ARENA_BOSSES = ["monk", "paladin", "elementalist"]

#___________________________________Class Values___________________________________

CLASS_HP_VALUES = {"none" : 10, "fencer": 15, "thief": 10, "warlock" : 5, "cleric" : 10, "sentinel" : 30, "monk" : 20, "herbalist" : 8, "druid" : 7, "drunkard" : 12, "paladin" : 20, "angler" : 10, "elementalist" : 10,
                   "goblin" : 7, "kobold" : 10, "troll" : 37, "hemogoblin" : 50, "hobgoblin" : 20, "slime" : 5, "zombie" : 15, "skeleton" : 15, "vampire" : 80, "ghoul" : 20, "bear" : 25, "kelpie" : 15, "bugbear" : 25,
                   "banshee" : 15, "yeti" : 30, "mammoth" : 40, "cryomancer" : 12, "berserker" : 10, "centaur" : 20, "archer" : 10, "alchemist" : 9, "tanner" : 13, "hoarder" : 10, "conductor" : 150}

CLASS_AQUISITION_METHODS = {
    "slay_monster" : {
        "goblin" : "thief", "skeleton" : "fencer", "hemogoblin" : "warlock", "troll" : "sentinel", "monk" : "monk", "bear" : "druid", "paladin" : "paladin", "elementalist" : "elementalist",
        "cryomancer" : "cryomancer", "berserker" : "berserker", "centaur" : "archer", "hoarder" : "hoarder",
    },
    "use_item" : {
        "scripture" : "cleric", "berry" : "herbalist", "beer" : "drunkard", "wishfish" : "angler",
    },
    "craft_item" : {
        "potion" : "alchemist", "loincloth" : "tanner",
    },
}

MASTERY_REQUIREMENTS = {
    "bear" : {"class" : "slime"},
    "monk" : {"main_hand" : "empty", "off_hand" : "empty"},
    "berserker" : {"hp" : 1},
    "panacea" : {"craft" : True},
    "hoarder" : {"carry_capacity" : 15},
}

MASTERY_RESULTS = {
    "bear" : "druid", "monk" : "monk", "berserker" : "berserker", "panacea" : "alchemist", "hoarder" : "hoarder",
}

TEACHABLE_CLASSES = ["fencer", "monk", "druid", "alchemist", "sentinel"]

# Probably look at redoing this. Create a separate script that has each class value and for actions have a
# damage modifier section and a magic caster section etc.
# Something like CLASS_VALUES = {"monk" : {"class_actions" : [], "damage_modifiers" : ["slap", etc], "magic_caster" : False, other stuff maybe}}
CLASS_ACTIONS = {
    "none" : [],
    "magic_casters" : ["cleric", "warlock", "vampire", "druid", "paladin", "elementalist", "cryomancer"],
    "cleric" : ["heal", "cleanse", "revive"],
    "thief" : ["pickpocket"],
    "warlock" : ["drain", "explosion", "clot"],
    "fencer" : ["parry", "feint", "riposte"],
    "sentinel" : ["taunt"],
    "monk" : ["punch", "kick", "slap"],
    "herbalist" : ["forage"],
    "vampire" : ["drain", "bite"],
    "druid" : ["shapeshift"],
    "drunkard" : ["taunt"],
    "paladin" : ["heal", "cleanse"],
    "slime" : [],
    "angler" : [],
    "elementalist" : ["fireball"],
    "cryomancer" : ["freeze"],
    "archer" : ["shoot"],
    "berserker" : [],
    "alchemist" : [],
    "tanner" : [],
    "ghoul" : [],
    "hoarder" : [],
}

CLASS_DESCRIPTIONS = {
    "none" : "Only access to universal skills, such as slap, kick, punch, forage, and craft.",
    "thief" : "!pickpocket (target)",
    "cleric" : "!cast heal (target) | !cast cleanse (target) | !cast revive (target)",
    "warlock" : "!cast drain (target) | !cast explosion | !cast clot (target)",
    "fencer" : "!parry, !feint (target) | !riposte (target)",
    "sentinel" : "!taunt (target)",
    "monk" : "+5 damage to unarmed attacks",
    "herbalist" : "Can forage for specifc items.",
    "zombie" : "!bite (target) causes infection",
    "vampire" : "!cast drain (target) without a catalyst, !bite (target) causes anemia",
    "ghoul" : "!bite (target) causes infection",
    "druid" : "!shapeshift (form)",
    "drunkard" : "+3 damage and -3 damage taken while drunk | !taunt (target)",
    "bear" : "+6 damage to !bite (target)",
    "paladin" : "!cast heal (target) and !cast cleanse (target) without a catalyst",
    "slime" : "You are slime.",
    "angler" : "You are better at fishing.",
    "elementalist" : "!cast fireball (target)",
    "cryomancer" : "!cast freeze (target)",
    "berserker" : "Damage increases as health decreases.",
    "archer" : "+3 damage on ranged attacks.",
    "alchemist" : "Can craft many items.",
    "tanner" : "Can craft some leather armour.",
    "hoarder" : "Increase carry capacity by 5."
}

CLASS_BYPASS_CATALYST_LIST = {
    "vampire" : ["drain"],
    "paladin" : ["heal", "cleanse"],
}

UNDEAD_CLASSES = ["zombie", "vampire", "ghoul", "skeleton"]

INFECTORS = {
    "zombie" : "infected",
    "vampire" : "anemia",
    "ghoul" : "infected",
}

TRANSFORMATION_CLASSES = {
    "revert_forms" : {"bear" : "druid", "slime" : "druid"},
    "druid" : ["bear", "slime"],
}

#___________________________________Damage Values___________________________________

DAMAGE_VALUES = {
    "empty" : {"slap" : [1, 2], "punch" : [1, 6], "kick" : [2, 4], "bite" : [1, 10], "sweep" : [1, 5]},
    "cutlass" : {"slash" : [2, 6], "stab" : [2, 4]},
    "dagger" : {"slash" : [1, 4], "stab" : [3, 4]},
    "rapier" : {"stab" : [4, 4]},
    "staff" : {"bash" : [1, 4]},
    "chalice" : {"bash" : [1, 3]},
    "club" : {"bash" : [2, 8]},
    "warhammer" : {"bash" : [3, 8]},
    "claw" : {"slash" : [2, 6]},
    "buckler" : {"bash" : [1, 4]},
    "targe" : {"bash" : [1, 6]},
    "pavise" : {"bash" : [2, 4]},
    "rod" : {"bash" : [1, 2]},
    "tusk" : {"bash" : [3, 4]},
    "hatchet" : {"slash" : [2, 6], "bash" : [2, 2]},
    "bow" : {"bash" : [1, 4], "shoot" : [2, 3]},
    "crossbow" : {"bash" : [1, 4], "shoot" : [2, 5]},
    "erahammer" : {"bash" : [1, 1]}
    }

ARMOUR_VALUES = {
    "tunic" : {"pierce" : 1, "blunt" : 1, "fire" : 1, "slash" : 1},
    "parka" : {"slash" : 1, "frost" : 7},
    "robes" : {"necrotic" : 5, "divine" : 5},
    "platemail" : {"slash" : 5, "stab" : 4, "blunt" : 2, "fire" : -5},
    "hide" : {"slash" : 3, "stab" : 3, "blunt" : 3, "frost" : 5},
    "buckler" : {"slash" : 1, "stab" : 1, "blunt" : 1,},
    "targe" : {"slash" : 2, "stab" : 2, "blunt" : 2,},
    "pavise" : {"slash" : 3, "stab" : 3, "blunt" : 3,},
    "loincloth" : {"slash" : -1, "stab" : -1, "blunt" : -1, "necrotic" : -1, "divine" : -1, "fire" : -1, "frost" : -3},
    "backpack" : {"pierce" : 1, "blunt" : 1, "fire" : 1, "slash" : 1}
}

DAMAGE_TYPES = {
    "slash" : ["slash"],
    "pierce" : ["stab", "shoot"],
    "blunt" : ["bash", "slap", "punch", "kick", "sweep"],
    "necrotic" : ["drain"],
    "divine" : ["heal", "cleanse", "clot"],
    "fire" : ["explosion", "fireball"],
    }

ACTION_HIT_CHANCES = {"slash" : 80, "stab" : 70, "slap" : 99, "pickpocket" : 80, "explosion" : 85, "punch" : 90, "kick" : 80, "bash" : 65, "bite" : 65, "sweep" : 70, "shoot" : 65}

#___________________________________Item Values___________________________________

ITEM_TYPES = {
    "weapons" : ["cutlass", "dagger", "rapier", "staff", "chalice", "club", "warhammer", "buckler", "targe", "pavise", "rod", "hatchet", "bow", "crossbow"],
    "armour" : ["platemail", "tunic", "robes", "loincloth", "backpack"],
    "consumables" : ["potion", "scripture", "bloodvial", "beer", "wishfish", "berry", "remedy", "bandage", "panacea", "salve"],
    "reagents" : ["calendula", "turmeric", "angelica", "hops", "barley", "aloe", "garlic", "gauze", "aloe", "hide", "trainpass"],
    # At some point add a sling for the pebble
    "ammo" : ["arrow", "bolt", "pebble"]
    }

AMMO_TYPES = {
    "bow" : "arrow",
    "crossbow" : "bolt"
}

INTERACTABLES = {
    "icewall" : {"required_action" : ["fireball"], "required_item" : None, "results" : {"destroy" : "icewall", "unlock" : "mountain"}, "result_text" : "The icewall melts! A path to the mountain is revealed!"},
    # "questboard" : {"required_action" : [], "required_item" : None, "results" : {}, "result_text" : ""},
}

MARKET_ITEM_POOL = {
    "weapons" : {"cutlass" : 16, "dagger" : 10, "rapier" : 22, "warhammer" : 30, "staff" : 25, "chalice" : 15, "buckler" : 20, "targe" : 30, "rod" : 10, "hatchet" : 15, "bow" : 20},
    "armour" : {"tunic" : 10, "platemail" : 60, "robes" : 25, "parka" : 20, "backpack" : 50},
    "consumables" : {"potion" : 10, "scripture" : 20, "beer" : 15},
    "reagents" : {"calendula" : 3, "turmeric" : 4, "hops" : 4, "barley" : 3, "angelica" : 6, "guano" : 12, "gauze" : 5},
    "houses" : {"shack" : 100, "cottage" : 300, "townhouse" : 500},
    "fish" : {"bluegill" : 2, "carp" : 4, "catfish" : 6, "perch" : 10, "bass" : 12, "walleye" : 14, "trout" : 18, "sturgeon" : 20, "wishfish" : 40}
    }

CRAFTABLES = {
    "potion" : {"required_reagents" : ["turmeric", "calendula"], "crafting_chance" : 80, "classes" : ["herbalist"]},
    "beer" : {"required_reagents" : ["hops", "barley"], "crafting_chance" : 60, "classes" : ["brewer"]},
    "panacea" : {"required_reagents" : ["bloodvial"], "crafting_chance" : 10, "classes" : ["alchemist"]},
    "remedy" : {"required_reagents" : ["angelica", "calendula"], "crafting_chance" : 50, "classes" : ["alchemist"]},
    "bandage" : {"required_reagents" : ["gauze", "garlic"], "crafting_chance" : 60, "classes" : ["alchemist"]},
    "salve" : {"required_reagents" : ["calendula", "aloe"], "crafting_chance" : 60, "classes" : ["alchemist"]},
    "tunic" : {"required_reagents" : ["hide"], "crafting_chance" : 30, "classes" : ["tanner"]},
    "loincloth" : {"required_reagents" : ["hide"], "crafting_chance" : 50, "classes" : ["tanner"]},
}

ITEM_DESCRIPTIONS = {
    "cutlass" : "A curved, one sided blade. Deals moderate slashing and minor stabbing damage.",
    "dagger" : "A simple but effective blade. Deals moderate stabbing and minor slashing damage.",
    "rapier" : "A straight and lightweight stabbing weapon.",
    "staff" : "A magical catalyst, capable of casting heal in the hands of a cleric.",
    "chalice" : "A magical catalyst, capable of casting drain in the hands of a warlock.",
    "club" : "A thick wooden branch. Crude, but effective at bashing anyone in arm's reach.",
    "warhammer" : "A sofisticated metal hammer of great size and heft. Bashes good.",
    "platemail" : "A set of metal plates overlapping to cover the wearer. Grants excellent physical defense.",
    "tunic" : "A leather tunic. Provides minimal defense.",
    "robes" : "A set of magic robes. Provides excellent magical defense.",
    "potion" : "A mixture of turmeric and calendula, ground into a bizarre concotion. Lord knows you probably won't enjoy drinking it, but it provides HP.",
    "scripture" : "An ancient holy scripture. Reading this provides insight into beliefs long since buried.",
    "calendula" : "A herb often found in the plains.",
    "turmeric" : "A herb often found in the forest.",
    "bloodvial" : "A vial full of blood. You probably shouldn't drink this.",
    "beer" : "An alcoholic beverage made from fermented grains and flavored with hops.",
    "buckler" : "A small circular shield, lightweight but only provides a small area of defense.",
    "targe" : "A medium shield made of wood with a leather coating and reinforced with metal studs.",
    "pavise" : "A large, rectangular shield designed to cover the whole body. Heavy.",
    "wishfish" : "A legendary fish that is rumoured to grant eternal life.",
    "statue" : "A statue of a mighty bear. A mighty ice bear even.",
    "hatchet" : "A simple hatchet used for cutting wood. Deals moderate slashing damage.",
    "loincloth" : "A thin strip of leather that barely covers a person's modesty. Protects against less than nothing, but increases ferver in battle.",
    "bow" : "A carved bow with course sinew for a drawstring. Deals piercing damage. Requires arrows.",
    "crossbow" : "A complex ranged weapon with a powerful piercing punch. Requires bolts.",
    "arrow" : "A fletched wooden arrow.",
    "bolt" : "A wooden bolt with a sharpened point.",
    "gold" : "Gold piece used for currency.",
    "guano" : "A small foul smelling piece of fecal matter. Who would want this?",
    "bluegill" : "TBD",
    "carp" : "TBD",
    "catfish" : "TBD", 
    "perch" : "TBD", 
    "bass" : "TBD", 
    "walleye" : "TBD", 
    "trout" : "TBD", 
    "sturgeon" : "TBD",
    "berry" : "A small berry. Probably safe to eat.",
    "aloe" : "TBD",
    "garlic" : "TBD",
    "hide" : "A strip of flesh, used to craft leather products.",
    "trainpass" : "A legendary artifact pulled from the clutches of the deadly conductor. Allows the user to stowaway on the train with no risk of bodily harm."
}

FORAGE_LOCATIONS = {
    "plains" : ["calendula", "barley", "berry"],
    "forest" : ["turmeric", "hops", "angelica", "berry"],
    "glade" : ["berry", "aloe"],
    "cave" : ["guano"],
    "steppes" : ["garlic", "berry"],
    "thicket" : ["berry"]
}

FISHING_LOCATIONS = {
    "riverside" : ["bass", "walleye", "trout", "sturgeon", "wishfish"],
    "docks" : ["bluegill", "carp", "catfish", "perch"],
}

#_________________________________________________________________________

SPELLS = {
    "heal" : {"catalyst" : "staff", "reagent" : None, "target_required" : True},
    "drain" : {"catalyst" : "chalice", "reagent" : None, "target_required" : True},
    "explosion" : {"catalyst" : None, "reagent" : None, "target_required" : False},
    "clot" : {"catalyst" : None, "reagent" : None, "target_required" : True},
    "cleanse" : {"catalyst" : None, "reagent" : None, "target_required" : True},
    "revive" : {"catalyst" : "staff", "reagent" : "angelica", "target_required" : True},
    "fireball" : {"catalyst" : "staff", "reagent" : "guano", "target_required" : True},
    "freeze" : {"catalyst" : None, "reagent" : None, "target_required" : True},
    "regenerate" : {"catalyst" : None, "reagent" : None, "target_required" : False},
    }

#_________________________________________________________________________

GUIDES = {
    "topics" : "Available topics: basics, stats, class, hp, gold, status, bag, map, movement, weapons, armour, combat",
    "basics" : "To begin playing, type !start or !join. If you already have a save file, type !load to load into the world. To save, type !save. To save and quit, type !quit",
    "stats" : "Type !stats to get your stats. You will see your username, HP, current class, and any status effects.",
    "class" : "Your class determines what abilities you can use. You start out with no classes, but will naturally accrue classes as you play. Once you have learned a class, you may type !change (class name) to change your current class.",
    "hp" : "HP, or hit points, represent your health. If you reach 0 hp, you die! If you have at least 10 gold, you will be revived in 60 seconds. However, if you lack the funds, you will lose your character permanently!",
    "gold" : "Gold is required to purchase various things from town. Use !browse to see what what wares are available.",
    "status" : "There are various status afflictions within the game. Some good, most bad. Most if not all can be cured, good luck figuring out how!",
    "bag" : "Typing !bag, !items or !inventory will show the contents of your inventory, including what you have equipped. Certain items, such as weapons and armour, can be equipped and unequipped using the !equip and !unequip commands.",
    "map" : "Typing !map will give you a basic layout of where you are and where you can travel to. Additionally, you can use !search to check your immediate surroundings for things like monsters or other players.",
    "movement" : "Typing !enter or !explore (location) will cause you to travel to the location if possible. Some locations are interiors, meaning they can only be accessed from certain locations. You can also use !exit to leave interiors.",
    "weapons" : "Weapons can be purchased in town or found out in the world, and can be equipped to grant access to unique attacks. A weapon can be equipped in the main hand, or offhand. Weapons in the offhand do less damage.",
    "armour" : "Armour can be equipped to grant a reduction to certain damage types.",
    "combat" : "Any creature in the same area as you can attack, and be attacked. Beware, enemies can and will attack without warning, so be prepared to attack back if you enter an area with monsters. To attack, watch what monsters or other players do.",
}

#_________________________________________________________________________

def get_successful_attack_message(action_type, user, target, damage):
    return {
        "slash" : f"{user.capitalize()} successfully slashed {target.capitalize()} for {damage} damage!",
        "stab" : f"{user.capitalize()} successfully stabbed {target.capitalize()} for {damage} damage!",
        "slap" : f"{user.capitalize()} successfully slapped {target.capitalize()} for {damage} damage! Rude.",
        "punch" : f"{user.capitalize()} successfully punched {target.capitalize()} for {damage} damage!",
        "kick" : f"{user.capitalize()} successfully kicked {target.capitalize()} for {damage} damage!",
        "bash" : f"{user.capitalize()} successfully bashed {target.capitalize()} for {damage} damage!",
        "bite" : f"{user.capitalize()} successfully bit {target.capitalize()} for {damage} damage!",
        "sweep" : f"{user.capitalize()} successfully swept the legs of {target.capitalize()} for {damage} damage!",
        "shoot" : f"{user.capitalize()} successfully shot {target.capitalize()} for {damage} damage!",
    }[action_type]
