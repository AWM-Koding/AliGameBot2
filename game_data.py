ITEMS = {
    "wooden_sword": {"name": "Yog'och qilich", "type": "weapon", "atk": 5, "def": 0, "price": 50},
    "iron_sword": {"name": "Temir qilich", "type": "weapon", "atk": 15, "def": 0, "price": 180},
    "steel_blade": {"name": "Po'lat tig'", "type": "weapon", "atk": 26, "def": 2, "price": 380},
    "dragon_slayer": {"name": "Ajdaho qilichi", "type": "weapon", "atk": 45, "def": 6, "price": 750},
    "leather_armor": {"name": "Charm zirh", "type": "armor", "atk": 0, "def": 4, "price": 60},
    "chainmail": {"name": "Halqali sovut", "type": "armor", "atk": 0, "def": 9, "price": 160},
    "steel_armor": {"name": "Po'lat sovut", "type": "armor", "atk": 0, "def": 15, "price": 320},
    "dragon_plate": {"name": "Ajdaho qalqoni", "type": "armor", "atk": 4, "def": 25, "price": 800},
}

MONSTERS = [
    {"id": "slime", "name": "Shilliqurt", "min_lvl": 1, "hp": 35, "atk": 6, "def": 1, "exp": 25, "gold": 18},
    {"id": "goblin", "name": "Goblin", "min_lvl": 1, "hp": 55, "atk": 10, "def": 2, "exp": 45, "gold": 32},
    {"id": "wolf", "name": "Qora bo'ri", "min_lvl": 2, "hp": 85, "atk": 15, "def": 4, "exp": 75, "gold": 55},
    {"id": "skeleton", "name": "Skelet ritsar", "min_lvl": 3, "hp": 115, "atk": 19, "def": 6, "exp": 105, "gold": 75},
    {"id": "orc", "name": "Ork jangchisi", "min_lvl": 4, "hp": 155, "atk": 24, "def": 9, "exp": 150, "gold": 110},
    {"id": "golem", "name": "Tosh Golem", "min_lvl": 5, "hp": 220, "atk": 30, "def": 14, "exp": 230, "gold": 175},
    {"id": "dragon", "name": "Qizil Ajdaho", "min_lvl": 6, "hp": 350, "atk": 45, "def": 20, "exp": 450, "gold": 350},
]

BOSSES = [
    {"id": "boss_lich", "name": "👑 Nekromant Qirol", "min_lvl": 3, "hp": 260, "atk": 28, "def": 10, "exp": 320, "gold": 250},
    {"id": "boss_titan", "name": "👑 Olov Titani", "min_lvl": 5, "hp": 480, "atk": 48, "def": 22, "exp": 700, "gold": 550},
]

QUESTS = [
    {"id": "q_kills_5", "title": "Ilk ov: 5 ta dushmanni yenging", "target_kills": 5, "reward_gold": 120, "reward_exp": 80},
    {"id": "q_kills_20", "title": "Tajribali ovchi: 20 ta dushmanni yenging", "target_kills": 20, "reward_gold": 350, "reward_exp": 250},
    {"id": "q_kills_50", "title": "Qirollik qahramoni: 50 ta dushmanni yenging", "target_kills": 50, "reward_gold": 900, "reward_exp": 700},
]
