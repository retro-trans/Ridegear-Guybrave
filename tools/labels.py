from script import *

game = "SLPS_009.05"


def file(n):
    return game if n == "main" else "EXEDAT/" + n + ".BIN"


def labels():
    data = collections.defaultdict(dict)

    def add(n, a, s, t):
        b = (root / file(n)).read_bytes()
        assert s.encode("cp932") == b[a : a + len(s) * 2], (
            n,
            hex(a),
            s,
            b[a : a + len(s) * 2],
        )
        assert len(t) <= len(s) * 2 and vwf.width(t) <= len(s) * 16, (s, t)
        data[file(n)][f"{a:x}"] = [s, t]

    def block(n, a, z, translations):
        b = (root / file(n)).read_bytes()
        ms = list(re.finditer(rb"(?:[\x81-\x9f\xe0-\xea][\x40-\xfc]){2,}", b[a:z]))
        if len(ms) != len(translations):
            raise ValueError(hex(a))
        for m, t in zip(ms, translations):
            add(n, a + m.start(), m[0].decode("cp932"), t)

    block(
        "main",
        0x56CC,
        0x58D0,
        ["Dr. Walter", "Guylita", "Adm. Gomez"]
        + ["Grunt " + str(i) for i in range(14, 10, -1)]
        + ["Sports Gear"]
        + ["Foe " + str(i) + j for i in range(5, -1, -1) for j in "CBA"]
        + [
            "Elixir Sgt.",
            "Elixir Troop",
            "Dahar Guard",
            "Homing Squad",
            "Laser Squad",
            "M. Dahar",
            "Col. Dahar",
            "Banlita",
            "Dr. Kemoo",
            "Momolita",
            "Weapon",
            "Walrus",
            "Jonny",
            "Raiden",
            "Scully",
        ],
    )
    block(
        "main",
        0x5A90,
        0x6080,
        "Stun Art;Whip Art;Lash Art;Nunchaku Art;Chakram Art;Disc Art;Axe Art;Soul Crush;Riza Sweep;Triple Nova;Plasma Upper;Heavy Slash;Riot Burst;Pegasus Meteor;Orion AP;Blade Cutter;Rish Sweep;Royce Burst;Triple Thrust;Radi Burst;Hurricane Throw;Lift;Air Throw;Izuna Drop;Diving Press;Heel Stomp;Piledriver;Foe Art;Edge Flip;Cycrope Head;Harpy Rave;Brave Upper;Ripper Hook;Metal Nunchaku;Chain Whip;Metal Lash;Chainsaw;Ram Attacker;Jet Mole;Stun Stick;Steel Pipe;Eagle Drone;Super Chakram;Magnet Disc;Burn Tomahawk;Gear Axe;Ray Hand Cannon;Pegasus Rifle;Riza Mini Mk2;Orion Assault;Rish Model B;Riot Gun;Royce Auto P9;Radi Revolver;Plasma Blade;Beam Blade;Masamune Soul;Heavy Blade;Normal Blade;Battle Knife;Gear Knife;Gear Fist;Pile Bunker;Gear Chopper;Crazy BBQ;Chaser 8S;Chaser 6S;Chaser 2M;Dragon Flap;Dragon Fang;Dragon Claw;Cepheus C72;Positron Cannon;Pegasus HRBG;Ganymede MRGB;Orion LRBG;Kilmeny 10A;Riza GPMG;Rish MMG;Royce LMG;Gravity Shell;Photon Shell;Photon Shield;Plasma Shield;Metal Shield".split(
            ";"
        ),
    )
    block(
        "main",
        0x6090,
        0x646C,
        "Ingot;Full Restore;Dual Repair;Stock Bomb;EN Canister;EN Tank;EN Bottle;Gear Revive;Repair;Gear Aid;Cyclone Arm;Magna Axion;Supernova AM;Hishi Arm II;Torque Arm;Andy ARM7;Power Arm;Basic Arm;Sonic Leg;Magna Tachyon;Supernova LM;Ouchi Leg II;Dash Torque B;Andy LEG7;Power Leg;Basic Leg;G-80;Dragon Tooth;Skull Warrior;Black Ogre;Blue Ogre;Red Ogre;Danger Kong;Mad Kong;King Goblin;Hobgoblin;Goblin;Rush Rig;Builder;Work Rig;Large Bear;Mid Bear;Little Bear;Elixir Sgt.;Elixir Troop;Dahar Guard;Homing Squad;Laser Squad;Mars Surveyor;Gegen;Dire Zauel;Zauel;Banlita;Gekko;Elixir;Walrus;Edge B;Cycrope B;Harpy B;Brave B;Cycrope;Harpy;Brave".split(
            ";"
        ),
    )
    block(
        "main",
        0x646C,
        0x675E,
        "Colosseum;Opening Demo;Lab Hangar;Walter's Room;Elixir Cocoon 4;Elixir Cocoon 3;Elixir Cocoon 2;Elixir Cocoon 1;East Rusty Town;Central Rusty;West Rusty Town;East Debris;Central Debris;West Debris;East Jungle;West Jungle;Starboard Mirror;Tower Hall;East Tower Beach;Engine Twr;West Tower Beach;Tebek Cave Entry;Tebek Cave Depths;Tebek Cave Exit;Guylita Room;Computer Room Hall;Colossus Hangar;Crash Site;East End;Outskirts;West End;Walter's Lab;Walter's Plant;Walter's Lab Gate;East Colossus;Central Colossus;West Colossus;Mid Dune;E. Tebek;W. Tebek".split(
            ";"
        ),
    )
    block(
        "main",
        0x6A08,
        0x6D10,
        "S Elixir;S Martians;S Skull;A Martians;A Skull;B Squad;C Squad;D Bear Kong;D Work Rigs;D Squad;E Squad;Testers;Elixir;Mecha Dahar;Dahar Guard;Homing Squad;Laser Squad;Banlita;Rusty Town;Debris Town;Colossus Town;G-82;G-81;G-80;Gekko;Dire Zauel;Zauel;Gegen;Elixir Sgt.;Elixir Troop;Dahar Guard;Dragon Tooth;Homing Squad;Laser Squad;Skull Warrior;Mars Surveyor;Black Ogre;Blue Ogre;Danger Kong;Red Ogre;Mad Kong;Big Bear;King Goblin;Rush Rig;Hobgoblin;Mid Bear;Builder;Goblin;Cub Bear;Work Rig".split(
            ";"
        ),
    )
    block(
        "SHOP",
        0x184,
        0x258,
        "Goblin Knight;Land Kong;Custom Bear;Rig Mk2;G-91;Test Gekko;Fake Gegen;Banlita MP;Zauel;Ogre Cannon;Skull Mania;Jonny;Raiden;Scully;Ken".split(
            ";"
        ),
    )
    block("SHOP", 0x858, 0x880, ["Missile Master", "Limited G-80"])
    block(
        "GAME",
        0x274,
        0x33C,
        "Ogre Knight;Kong Attacker;Death Goblin;Armor Bear;Hot Work Rig;G-80;Earth Surveyor;Ogre Cannon;Skull Mania;Melee Kong;Hell Goblin;Missile Master".split(
            ";"
        ),
    )
    co = "General Gekko;Elixir Trooper;Dire Zauel;Zauel;Gegen;Mars Surveyor;Banlita;Skull;Red Ogre;Kong;Goblin;Work Gear;Little Bear;G-80;Black Edge;Black Cycrope;Black Harpy;Black Brave;Edge;Cycrope;Harpy;Brave".split(
        ";"
    )
    block("COLOSS", 0x8C, 0x3D4, co + [s for i, s in enumerate(co) if i not in (2, 5)])
    for n, base, entries in [
        ("SHOP", 0xA8, "やめる:Leave"),
        ("SHOP", 0xB0, "購　入:Buy;売　却:Sell"),
        ("SHOP", 0xC0, "シールド:Shield;アイテム:Items"),
        ("SHOP", 0xD4, "主武器:Main;手武器:Hand"),
        ("SHOP", 0xE4, "所持金:Cash"),
        ("SHOP", 0xF8, "ケモー博士:Dr. Kemoo;やめる:Leave"),
        ("SHOP", 0x10C, "ライデン:Raiden;スカリー:Scully"),
        ("SHOP", 0x120, "　ケン:Ken;ジョニー:Jonny"),
        ("SHOP", 0x150, "バトルする:Fight;やめる:Pass"),
        ("SHOP", 0x164, "所持金:Cash"),
        ("COLOSS", 4, "エントリー済み:Entered"),
        ("COLOSS", 0x14, "ラウンド:Round"),
        ("COLOSS", 0x50, "　タイトルに戻る:Back to title"),
        ("MENU", 0xA4, "ステレオ:Stereo;モノラル:Mono;味方のヒット:Ally Hits"),
        ("MENU", 0xC4, "オプションメニュ－:Options;サウンド:Sound"),
        ("MENU", 0xE8, "あり:On;なし:Off;視点変更:Camera"),
        ("MENU", 0xFC, "ケン:Ken;スカリ－:Scully;ライデン:Raiden;ジョニ－:Jonny"),
        ("MAP", 4, "デブリタウン:Debris Town;ラスティ－タウン:Rusty Town"),
        ("MAP", 0x24, "ジャングル:Jungle;氷原:Ice"),
        ("MAP", 0x34, "テベク山の洞窟:Tebek Cave;エンジン塔の浜辺:Tower Beach"),
        ("MAP", 0x54, "街外れ:Fringe;墜落宇宙船:Wreck"),
        ("MAP", 0x68, "コロッサスタウン:Colossus Town;ヴァルタ－研究所:Walter Lab"),
        ("MAP", 0x8C, "テベク高原:Tebek High;砂漠:Des."),
        ("MAP", 0x200, "スロット１:Slot 1;　: ;スロット２:Slot 2"),
        ("main", 0x5088, "視点変更:Camera"),
        ("main", 0x50A0, "味方のヒット:Ally Hits;あり:On;　　: ;なし:Off"),
        ("main", 0x50BC, "サウンド:Sound;ステレオ:Stereo;モノラル:Mono"),
        ("main", 0x50E0, "オプションメニュー:Options"),
        ("main", 0x5118, "　ステータス:Status"),
        ("main", 0x5128, "レベル:Level"),
        ("main", 0x513C, "メック:Mec;　: ;経験値:EXP"),
        ("main", 0x5164, "　スキルリスト:Skills"),
        ("main", 0x5174, "レベル:Level"),
        ("main", 0x51B0, "パーツステータス:Part Stats"),
        ("main", 0x51C6, "全　高:Height;重　量:Mass"),
        ("main", 0x51D4, "レベル:Level"),
        ("main", 0x51E4, "最高出力:Power"),
        ("main", 0x51F8, "攻撃力:ATK;移動力:Speed"),
        ("main", 0x5208, "何も装備しない　:Unequip"),
        ("main", 0x52E4, "シールド装備:Shield"),
        ("main", 0x52F4, "手武器装備:Hand"),
        ("main", 0x5300, "主武器装備:Main"),
    ]:
        for e in entries.split(";"):
            src, t = e.split(":")
            if src.strip():
                add(n, base, src, t)
            base += len(src) * 2
    block("main", 0xB2538, 0xB256C, ["NPC", "Bunny", "Gomez", "Mars", "Gegen", "Ken"])
    block(
        "main",
        0xB2580,
        0xB25C0,
        ["Skull", "Kong", "Gun", "Edge", "Ice E", "Ice W", "Dry E", "Dry W"],
    )
    block("main", 0xB2690, 0xB26A8, ["Off", "Skull", "Kong"])
    for i, (left, right) in enumerate(
        [
            ("EN Can", "------"),
            ("EN Tank", "------"),
            ("EN Bottle", "Ingot"),
            ("Gear Revive", "Full Heal"),
            ("Repair", "Dual Repair"),
            ("Gear Aid", "Stock Bomb"),
        ]
    ):
        for j, t in enumerate([left, right]):
            offset = 0x4FB0 + i * 36 + j * 16
            src = (root / game).read_bytes()[offset : offset + 12].decode("cp932")
            add("main", offset, src, t)
    add("main", 0xB2530, "一般人", "Local")
    add("main", 0x5190, "経験値", "EXP")
    add("main", 0x515C, "動", "M")
    return data


if __name__ == "__main__":
    result = labels()
    print({k: len(v) for k, v in result.items()})
    if "--write" in sys.argv:
        (enroot / "labels.en.json").write_text(json.dumps(result, indent=1))
