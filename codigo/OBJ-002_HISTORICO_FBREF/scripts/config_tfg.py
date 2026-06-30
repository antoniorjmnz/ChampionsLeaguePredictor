# config_tfg.py
# --- ÚNICA FUENTE DE VERDAD PARA EL TFG ---

# 1. BOMBOS PARA LA SIMULACIÓN ACTUAL (2025/26)
BOMBOS = {
    "Manchester City": 1, "Real Madrid": 1, "Bayern München": 1, 
    "Paris Saint-Germain": 1, "Liverpool": 1, "Inter": 1, 
    "Chelsea": 1, "Borussia Dortmund": 1, "Barcelona": 1,
    "Arsenal": 2, "Bayer Leverkusen": 2, "Atlético de Madrid": 2, 
    "Benfica": 2, "Atalanta": 2, "Villarreal": 2, "Juventus": 2, 
    "Eintracht Frankfurt": 2, "Club Brugge": 2,
    "Tottenham": 3, "PSV": 3, "Ajax": 3, "Napoli": 3, "Sporting CP": 3, 
    "Olympiacos": 3, "Slavia Praha": 3, "Bodo/Glimt": 3, "Marseille": 3,
    "FC Copenhagen": 4, "Monaco": 4, "Galatasaray": 4, "Union Saint-Gilloise": 4, 
    "Qarabag": 4, "Athletic Club": 4, "Newcastle": 4, "Pafos": 4, "Kairat Almaty": 4
}

# 2. ALIAS PARA LIMPIEZA DE NOMBRES
ALIAS = {
    "Man City": "Manchester City", "Manchester Utd": "Manchester United", "Man Utd": "Manchester United",
    "Real Madrid CF": "Real Madrid", "FC Barcelona": "Barcelona", "Barça": "Barcelona",
    "Bayern Munich": "Bayern München", "Paris S-G": "Paris Saint-Germain", "PSG": "Paris Saint-Germain",
    "Atleti": "Atlético de Madrid", "Atletico Madrid": "Atlético de Madrid", "Atlético": "Atlético de Madrid",
    "Inter Milan": "Inter", "AC Milan": "Milan", "Spurs": "Tottenham", "Tottenham Hotspur": "Tottenham", "Internazionale": "Inter",
    "Leverkusen": "Bayer Leverkusen", "Brugge": "Club Brugge", "Brujas": "Club Brugge",
    "Sporting": "Sporting CP", "Sporting Lisbon": "Sporting CP", "Salzburg": "Red Bull Salzburg",
    "Red Star": "Crvena", "Crvena Zvezda": "Crvena", "RB Leipzig": "Leipzig"
}

# 3. BASE DE DATOS HISTÓRICA (2010-2024) - ¡Indispensable para validar!
DB_BOMBOS = {
    '2010-2011': {1:['Inter','Barcelona','Manchester Utd','Chelsea','Arsenal','Bayern','Milan','Lyon'], 2:['Werder Bremen','Real Madrid','Roma','Shakhtar','Benfica','Valencia','Marseille','Panathinaikos'], 3:['Tottenham','Rangers','Ajax','Schalke','Basel','Braga','Copenhagen','Spartak'], 4:['Hapoel','Twente','Rubin','Auxerre','Cluj','Partizan','Zilina','Bursaspor']},
    '2011-2012': {1:['Barcelona','Manchester Utd','Chelsea','Bayern','Real Madrid','Arsenal','Porto','Inter'], 2:['Milan','Lyon','Shakhtar','Valencia','Benfica','Villarreal','CSKA','Marseille'], 3:['Zenit','Ajax','Leverkusen','Olympiacos','Manchester City','Lille','Basel','BATE'], 4:['Dortmund','Napoli','Dinamo Zagreb','APOEL','Trabzonspor','Genk','Plzen','Otelul']},
    '2012-2013': {1:['Chelsea','Barcelona','Manchester Utd','Bayern','Real Madrid','Arsenal','Porto','Milan'], 2:['Valencia','Benfica','Shakhtar','Zenit','Schalke','Manchester City','Braga','Dynamo Kyiv'], 3:['Olympiacos','Ajax','Anderlecht','Juventus','Spartak','PSG','Galatasaray','Lille'], 4:['Celtic','Dortmund','BATE','Dinamo Zagreb','Cluj','Malaga','Montpellier','Nordsjaelland']},
    '2013-2014': {1:['Bayern','Barcelona','Chelsea','Real Madrid','Manchester Utd','Arsenal','Porto','Benfica'], 2:['Atletico','Shakhtar','Milan','Schalke','Marseille','CSKA','PSG','Juventus'], 3:['Zenit','Manchester City','Ajax','Dortmund','Basel','Olympiacos','Galatasaray','Leverkusen'], 4:['Copenhagen','Napoli','Anderlecht','Celtic','Steaua','Plzen','Real Sociedad','Austria Wien']},
    '2014-2015': {1:['Real Madrid','Barcelona','Bayern','Chelsea','Benfica','Atletico','Arsenal','Porto'], 2:['Schalke','Dortmund','Juventus','PSG','Shakhtar','Basel','Zenit','Manchester City'], 3:['Leverkusen','Olympiacos','CSKA','Ajax','Liverpool','Sporting','Galatasaray','Athletic'], 4:['Anderlecht','Roma','APOEL','BATE','Ludogorets','Maribor','Monaco','Malmo']},
    '2015-2016': {1:['Barcelona','Chelsea','Bayern','Juventus','Benfica','PSG','Zenit','PSV'], 2:['Real Madrid','Atletico','Porto','Arsenal','Manchester Utd','Valencia','Leverkusen','Manchester City'], 3:['Shakhtar','Sevilla','Lyon','Dynamo Kyiv','Olympiacos','CSKA','Galatasaray','Roma'], 4:['BATE','Gladbach','Wolfsburg','Dinamo Zagreb','Maccabi','Gent','Malmo','Astana']},
    '2016-2017': {1:['Real Madrid','Barcelona','Leicester','Bayern','Juventus','Benfica','PSG','CSKA'], 2:['Atletico','Dortmund','Arsenal','Manchester City','Sevilla','Porto','Napoli','Leverkusen'], 3:['Basel','Tottenham','Dynamo Kyiv','Lyon','PSV','Sporting','Brugge','Gladbach'], 4:['Celtic','Monaco','Besiktas','Legia','Dinamo Zagreb','Ludogorets','Copenhagen','Rostov']},
    '2017-2018': {1:['Real Madrid','Bayern','Juventus','Benfica','Chelsea','Shakhtar','Monaco','Spartak'], 2:['Barcelona','Atletico','PSG','Dortmund','Sevilla','Manchester City','Porto','Manchester Utd'], 3:['Napoli','Tottenham','Basel','Olympiacos','Anderlecht','Liverpool','Roma','Besiktas'], 4:['Celtic','CSKA','Sporting','APOEL','Feyenoord','Maribor','Qarabag','Leipzig']},
    '2018-2019': {1:['Real Madrid','Atletico','Bayern','Barcelona','Juventus','PSG','Manchester City','Lokomotiv'], 2:['Dortmund','Porto','Manchester Utd','Shakhtar','Benfica','Napoli','Tottenham','Roma'], 3:['Liverpool','Schalke','Lyon','Monaco','Ajax','CSKA','PSV','Valencia'], 4:['Plzen','Brugge','Galatasaray','Young Boys','Inter','Hoffenheim','Crvena','AEK']},
    '2019-2020': {1:['Liverpool','Chelsea','Barcelona','Manchester City','Juventus','Bayern','PSG','Zenit'], 2:['Real Madrid','Atletico','Dortmund','Napoli','Shakhtar','Tottenham','Ajax','Benfica'], 3:['Lyon','Leverkusen','Salzburg','Olympiacos','Brugge','Valencia','Inter','Dinamo Zagreb'], 4:['Lokomotiv','Genk','Galatasaray','Leipzig','Slavia','Crvena','Atalanta','Lille']},
    '2020-2021': {1:['Bayern','Sevilla','Real Madrid','Liverpool','Juventus','PSG','Zenit','Porto'], 2:['Barcelona','Atletico','Manchester City','Manchester Utd','Shakhtar','Dortmund','Chelsea','Ajax'], 3:['Dynamo Kyiv','Salzburg','Leipzig','Inter','Olympiacos','Lazio','Krasnodar','Atalanta'], 4:['Lokomotiv','Marseille','Brugge','Gladbach','Istanbul','Midtjylland','Rennes','Ferencvaros']},
    '2021-2022': {1:['Chelsea','Villarreal','Atletico','Manchester City','Bayern','Inter','Lille','Sporting'], 2:['Real Madrid','Barcelona','Juventus','Manchester Utd','PSG','Liverpool','Sevilla','Dortmund'], 3:['Porto','Ajax','Shakhtar','Leipzig','Salzburg','Benfica','Atalanta','Zenit'], 4:['Besiktas','Dynamo Kyiv','Brugge','Young Boys','Milan','Malmo','Wolfsburg','Sheriff']},
    '2022-2023': {1:['Real Madrid','Frankfurt','Manchester City','Milan','Bayern','PSG','Porto','Ajax'], 2:['Liverpool','Chelsea','Barcelona','Juventus','Atletico','Sevilla','Leipzig','Tottenham'], 3:['Dortmund','Salzburg','Shakhtar','Inter','Napoli','Benfica','Sporting','Leverkusen'], 4:['Rangers','Dinamo Zagreb','Marseille','Copenhagen','Brugge','Celtic','Plzen','Maccabi']},
    '2023-2024': {1:['Manchester City','Sevilla','Barcelona','Napoli','Bayern','PSG','Benfica','Feyenoord'], 2:['Real Madrid','Manchester Utd','Inter','Dortmund','Atletico','Leipzig','Porto','Arsenal'], 3:['Shakhtar','Salzburg','Milan','Braga','PSV','Lazio','Crvena','Copenhagen'], 4:['Young Boys','Real Sociedad','Galatasaray','Celtic','Newcastle','Union Berlin','Antwerp','Lens']},
    '2024-2025': {
        1: ['Real Madrid', 'Manchester City', 'Bayern Munich', 'PSG', 'Liverpool', 'Inter', 'Dortmund', 'Leipzig', 'Barcelona'],
        2: ['Leverkusen', 'Atletico', 'Atalanta', 'Juventus', 'Benfica', 'Arsenal', 'Brugge', 'Shakhtar', 'Milan'],
        3: ['Feyenoord', 'Sporting', 'PSV', 'Dinamo Zagreb', 'Salzburg', 'Lille', 'Crvena', 'Young Boys', 'Celtic'],
        4: ['Slovan Bratislava', 'Monaco', 'Sparta Prague', 'Aston Villa', 'Bologna', 'Girona', 'Stuttgart', 'Sturm Graz', 'Brest']
    }
}

def normalizar_nombre(nombre):
    n = str(nombre).strip()
    if n in BOMBOS: return n
    if n in ALIAS: return ALIAS[n]
    for alias, oficial in ALIAS.items():
        if alias.lower() in n.lower(): return oficial
    return n

def obtener_bombo(nombre):
    oficial = normalizar_nombre(nombre)
    return BOMBOS.get(oficial, 4)