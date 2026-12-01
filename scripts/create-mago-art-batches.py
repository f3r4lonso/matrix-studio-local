#!/usr/bin/env python3
"""Build Matrix Studio art batches from Mago Infinito's index.html."""
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

STYLE = (
    "Mago Infinito cohesive 2D fantasy cartoon game art, hand-drawn clean thick dark "
    "outlines, compact exaggerated proportions, readable silhouette at mobile size, "
    "three-tone cel shading, soft upper-left light, restrained material details, "
    "violet and turquoise magical accents with warm gold highlights. No pixel art, "
    "no photorealism, no lettering, no watermark, no frame, no scenery. "
    "Single isolated subject on uniform neutral gray background for later masking. "
)
BODY = (
    "Full body three-quarter game view facing right, fixed orthographic camera, "
    "entire silhouette inside the central 70 percent of a square canvas, ground "
    "contact anchored at (50%,85%), identical scale and equipment in every frame. "
    "One frame only, not a sprite sheet; no cast shadow baked into the background. "
)
DESIGNS = {
    "mage": "Elderly wizard, round spectacles, white beard, floppy violet hat with gold stars and crescent, violet robe, teal scarf, wooden staff with turquoise orb.",
    "archer": "Slender elf archer, pointed ears, forest green hood and cloak, leather bracers, curved wooden bow and ivory-feather quiver.",
    "necro": "Hooded necromancer, bone mask, charcoal violet robes, skeletal staff, luminous lime green soul crystal.",
    "dwarf": "Stocky dwarf gunner, copper beard, brass goggles, leather apron, oversized steel and brass rifle.",
    "barbarian": "Muscular green orc warrior, red warpaint, dark red leather armor, pair of broad steel axes.",
    "demon": "Agile demon hunter, swept horns, purple skin, dark armor, twin crescent glaives glowing fel green.",
    "priest": "Kind priest in ivory robes with gold trim, sun medallion, short ceremonial staff, warm golden magic.",
    "monk": "Round black and white panda martial artist, orange sash, dark loose trousers, wrapped paws, amber chi.",
    "paladin": "Dragon knight in ivory and bronze plate, dragon-shaped helmet, crimson cape, broad sword and dragon crest shield.",
    "troll": "Lean jungle troll hunter, long tusks, teal skin, orange feather crest, wooden spear, bone and leather ornaments.",
    "werewolf": "Broad gray-blue werewolf, silver mane, long claws, torn dark trousers, moon-blue eyes.",
    "druid": "Gentle massive bovine druid, curved horns, brown fur, moss-green robe, living oak staff and leaf ornaments.",
    "devourer": "Massive ochre quadrupedal abyssal beast, stone dorsal plates, heavy forelimbs, blunt horns, amber fissures.",
    "shaman": "Teal-skinned storm troll, ritual mask, turquoise feather mantle, copper rings, lightning-carved wooden staff.",
    "assassin": "Agile masked assassin, burgundy hood, charcoal leather armor, twin silver daggers, small green poison vials.",
    "alchemist": "Round green ogre alchemist, brass goggles, ochre apron, leather harness, glass acid flasks and copper mixing vessel.",
}
BOSS_DESIGNS = {
    "jabali": "Colossal wild boar, dark brown bristles, immense ivory tusks, bronze shoulder plates, amber eyes.",
    "escorpion": "Royal scorpion, ochre chitin with dark red joints, enormous gold-edged pincers, raised segmented tail and emerald venom sting.",
    "mantis": "Tall olive-green reaper mantis, twin ivory scythe forearms, amber compound eyes, angular leaf-shaped wings.",
    "vampiro": "Huge violet vampire bat, enormous pointed ears, crimson eyes, pale fangs, dark indigo wing membranes.",
    "ciclope_verde": "Swamp cyclops, moss-green skin, single amber eye, reed belt, heavy stone club, broad hunched shoulders.",
    "trex": "Massive red tyrannosaurus, ochre belly, charcoal dorsal plates, ivory teeth, heavy tail and small forelimbs.",
    "demonio": "Winged red demon, curled ivory horns, charcoal wings, bronze wrist guards, huge claws and orange inner glow.",
    "ciclope_oscuro": "Charcoal cyclops, one pale green eye, necklace of large ivory skulls, ragged purple loincloth, massive fists.",
    "trent_arbol": "Ancient hostile walking oak, twisted dark trunk, root legs, branch arms, neon-green eyes, sparse corrupted leaves.",
    "necro_boss": "Cursed necromancer lord, tall skeletal crown, black violet robes, massive bone staff, green soul lanterns.",
    "shaman_boss": "Storm shaman lord, broad teal troll body, towering feather headdress, carved ritual mask, copper storm staff.",
    "orco_boss": "Orc warlord, massive green body, dark red war banners, heavy bronze armor, double-headed steel axe.",
    "leon_boss": "War lion, golden fur, immense auburn mane, bronze battle harness, ivory fangs, powerful quadrupedal stance.",
    "rey_demonio": "Demon king, charcoal crimson skin, broken gold crown between massive horns, obsidian armor, violet void core.",
    "trent_buho": "Enormous forest owl spirit, golden eyes in a bark face, leaf-green wings, root talons, oak shoulder armor.",
}
BOSS_FX = {
    "charge": "Ground charge trail: amber speed streaks and a narrow dust wake pointing right.",
    "swoop": "Vampiric aerial dive: narrow violet wing-shaped streaks and a crimson crescent impact.",
    "slam": "Heavy melee slam: compact amber ground impact, radial stone chips and short cracks.",
    "combo": "Mantis melee combo: three distinct ivory-green scythe arcs, separated and readable.",
    "combo2": "Demon double claw strike: two crimson parallel crescent slashes with orange tips.",
    "stomp": "Heavy stomp: expanding elliptical earth shockwave with sparse stone chips.",
    "volley": "Venom volley: three luminous lime poison droplets with short tapered trails and splash tips.",
    "fireball": "Fireball volley: orange fire projectile, yellow core, red flame tail, expanding impact.",
    "nova": "Radial spell nova: open golden energy ring with discrete outward spark projectiles.",
    "leap": "Leap landing: compressed dust burst followed by a short amber ground shockwave.",
    "roots": "Root snare: three twisted roots erupting upward around an open ground ellipse.",
    "summon": "Undead summoning portal: green soul wisps rise from a dark violet open ritual ring.",
    "warcry": "Orc warcry: amber soundwave crescents and a red upward morale flash.",
    "voidorb": "Void projectile: violet orb with dark core and short spiral tail, followed by implosion.",
    "chain": "Chain lightning: cyan zigzag electrical arc with three branching contact sparks.",
    "heal": "Healing wave: turquoise elliptical ripple with rising soft golden motes.",
}
DRAGON_FX = {
    "crit": "Brief golden tooth-shaped critical impact burst; passive hit indicator.",
    "stun": "Amber impact ring with small orbiting stars indicating stun.",
    "life": "Crimson life-steal wisps curling inward toward a small warm healing glow.",
    "aspd": "Brief amber speed streaks following a dragon bite; passive attack-speed indicator.",
    "dmg": "Brief orange fang-shaped impact flash; passive damage indicator.",
    "tornado": "Spiral of pale blue wind with an open center, dragon flight wake and landing gust.",
    "tail": "Broad amber crescent from a tail sweep, ending in a ground impact.",
    "flame": "Horizontal cone of orange flame with yellow core and sparse embers.",
    "frost": "Horizontal cyan frost breath cone with chunky ice crystals and open wisps.",
    "scales": "Small overlapping diamond scale glints forming a protective arc; passive defense indicator.",
}
SUMMONS = {
    "golem": "Gólem aliado de piedra", "mummy": "Momia invocada",
    "vamp": "Vampiro aliado", "angel": "Ángel guardián",
    "wolf": "Lobo espectral", "raptor": "Raptor del cazador",
    "treant": "Retoño viviente", "abom": "Abominación invocada",
    "cub": "Cachorro de oso", "boar": "Jabalí aliado",
    "alpha": "Lobo alfa", "larva": "Larva invocada",
    "sbear": "Oso espiritual", "sclone": "Clon de sombra",
    "hawk": "Halcón compañero", "turret": "Torreta del artillero",
    "mine": "Mina del artillero", "totem_troll": "Tótem del cazador troll",
    "totem_thunder": "Tótem del trueno", "totem_tide": "Tótem de la marea",
    "dr_egg": "Huevo del dragón", "dr_t1": "Dragón joven verde",
    "dr_t2": "Dragón azul", "dr_t3": "Dragón violeta",
    "dr_t4": "Dragón rojo", "dr_t5": "Dragón ancestral dorado",
    "dr_skel": "Dragón esqueleto", "cyclops": "Cíclope aliado de piedra",
    "skeleton_warrior": "Soldado esqueleto aliado",
    "skeleton_archer": "Arquero esqueleto aliado",
    "fire_spirit": "Espíritu de fuego", "bear_form": "Forma de oso colosal del druida",
    "wolf_form": "Forma de lobo gigante del hombre lobo",
    "dragon_form": "Forma de dragón del caballero dragón",
    "demon_form": "Metamorfosis del cazador demonio",
}
POSES = {
    "idle": ["neutral relaxed stance", "gentle inhalation, chest slightly raised",
             "breath peak with subtle cloth motion", "exhalation returning toward neutral"],
    "walk": ["right limb forward contact", "weight settling onto right limb",
             "passing position, left limb moving forward", "left limb forward contact",
             "weight settling onto left limb", "passing position, right limb moving forward"],
    "attack": ["anticipation, draw weapon or attacking limb backward",
               "maximum wind-up", "attack release toward the right",
               "maximum forward extension at impact", "follow-through", "recover to neutral"],
    "cast": ["gather power near body", "raise focus with concentrated energy",
             "release spell toward right", "recover casting stance"],
    "hurt": ["brief recoil from impact without wounds", "regain balance"],
    "death": ["lose balance", "collapse downward", "settle on ground", "motionless final pose, no gore"],
}


def slug(value):
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")


def field(line, key):
    match = re.search(r"\b" + key + r":'((?:\\.|[^'\\])*)'", line)
    return match.group(1).replace("\\'", "'") if match else ""


def extract(text):
    heroes, bosses, enemies, skills = {}, {}, {}, {}
    section = owner = None
    initial = False
    for line in text.splitlines():
        if line.startswith("const HEROES={"):
            section = "heroes"
        elif line.startswith("const EN=["):
            section = "enemies"
        elif line.startswith("const FB={"):
            section = "bosses"
        elif line.startswith("const CLS={"):
            section, initial = "skills", True
        elif re.match(r"const (SK|SPS|DRSK)=\[", line):
            owner = "dragon" if "DRSK" in line else "tower"
            section = "skills"
        match = re.match(r"HEROES\.(\w+)=\{", line)
        if match:
            heroes[match[1]] = {"name": field(line, "n"), "description": field(line, "desc")}
        match = re.match(r"CLS\.(\w+)(?:=\[|\.(?:push|splice)\()", line)
        if match:
            owner, section, initial = match[1], "skills", False
        if section == "heroes":
            match = re.match(r"\s+(\w+):\{n:", line)
            if match:
                heroes[match[1]] = {"name": field(line, "n"), "description": field(line, "desc")}
        elif section == "bosses":
            match = re.match(r"\s+(\w+):\{n:", line)
            if match:
                bosses[match[1]] = {"name": field(line, "n")}
        elif section == "enemies" and re.match(r"\s+\{n:", line):
            name = field(line, "n")
            enemies[slug(name)] = {"name": name, "material": field(line, "armor")}
        elif section == "skills":
            match = re.match(r"\s+(\w+):\[", line)
            if initial and match:
                owner = match[1]
            sid = field(line, "id")
            name, desc = field(line, "n"), field(line, "desc")
            ci = re.search(r"_ci\('([^']+)','([^']+)','[^']*','([^']*)'", line)
            if ci:
                sid, name, desc = ci.groups()
            if sid and name and owner:
                skills.setdefault(owner, {})[sid] = {"name": name, "description": desc}
        if line.strip() in ("};", "];", ");") and not (initial and line.strip() == "];"):
            section, initial = None, False
    # Boss actions are shared by several bosses; keep their original IDs.
    block = text.split("const FBAB={", 1)[1].split("\n};", 1)[0]
    for line in block.splitlines():
        match = re.match(r"\s+(\w+):\{", line)
        if match:
            skills.setdefault("boss_shared", {})[match[1]] = {
                "name": field(line, "txt").strip("¡!"), "description": BOSS_FX[match[1]]
            }
    for key, entry in skills.get("dragon", {}).items():
        entry["description"] = DRAGON_FX[key]
    return heroes, bosses, enemies, skills


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=Path("docs/arte/mago-infinito"))
    args = parser.parse_args()
    text = args.source.read_text()
    heroes, bosses, enemies, skills = extract(text)
    assert len(heroes) == 16 and len(bosses) == 15, "Revisar cambios en el catálogo fuente"
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    inventory = []

    def write(relative, name, prompts, **metadata):
        path = out / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        # Exact guide schema; production metadata belongs in a separate manifest.
        path.write_text(json.dumps({"name": name, "prompts": prompts},
                                   ensure_ascii=False, indent=2) + "\n")
        inventory.append({"file": relative, "name": name, "images": len(prompts), **metadata})

    def character(folder, key, data, design, kind):
        prompts = []
        for state, poses in POSES.items():
            for i, pose in enumerate(poses, 1):
                special = ""
                if any(word in key for word in ("hawk", "angel", "vamp", "dr_t", "dragon", "fire_spirit")):
                    special = "Airborne creature: use wing or hovering motion instead of footfalls. "
                if any(word in key for word in ("totem", "mine", "egg", "turret")):
                    special = "Stationary prop: movement is subtle wobble or mechanism motion; never invent limbs. "
                prompts.append({"name": f"{key}__{state}__{i:02d}",
                                "prompt": STYLE + BODY + design + " " + special +
                                f"Animation {state}, frame {i}/{len(poses)}: {pose}."})
        write(f"{folder}/{key}.json", f"{kind} — {data['name']}", prompts,
              source_id=key, kind=kind, animations={
                  k: {"frames": len(v), "fps": 8 if k == "idle" else 12,
                      "loop": k in ("idle", "walk"), "anchor": [0.5, 0.85]}
                  for k, v in POSES.items()})

    for key, data in heroes.items():
        character("heroes", key, data, DESIGNS[key], "Héroe")
    for key, data in bosses.items():
        character("bosses", key, data,
                  BOSS_DESIGNS[key] + " Visibly more imposing than ordinary creatures.", "Boss")
    for key, data in enemies.items():
        character("criaturas/enemigos", key, data,
                  f"Enemy creature: {data['name']}. Main material: {data['material']}. "
                  "Simple recognizable anatomy and equipment appropriate to its species.", "Enemigo")
    for key, name in SUMMONS.items():
        character("criaturas/invocaciones", key, {"name": name},
                  f"Friendly summoned creature or construct: {name}. "
                  "Turquoise magical binding accents, readable friendly silhouette.", "Invocación o forma")

    for owner, entries in skills.items():
        for key, data in entries.items():
            desc = data["description"]
            passive = bool(re.search(r"pasiva|passive|probabilidad|prob\.", desc, re.I))
            prompts = []
            phases = (
                ["faint initial glimmer", "small concentrated glow", "clear symbolic energy shape",
                 "maximum readable flash", "softening glow", "few fading particles"]
                if passive else
                ["tiny anticipation spark", "gathering energy", "compressed charge",
                 "release onset", "expanding effect", "full characteristic shape",
                 "maximum impact", "impact follow-through", "fragmentation",
                 "fading wisps", "sparse particles", "final tiny remnant"]
            )
            for i, phase in enumerate(phases, 1):
                prompts.append({
                    "name": f"{owner}__{key}__fx__{i:02d}",
                    "prompt": STYLE +
                    f"Isolated game VFX for {owner}, skill '{data['name']}'. "
                    f"Gameplay reference: {desc}. " +
                    ("Subtle passive activation indicator, not an offensive projectile. " if passive else
                     "Depict the visible spell or attack effect only, not the caster or targets. ") +
                    "Fixed square canvas, effect centered at (50%,50%), full extent within 80 percent "
                    "of canvas, identical camera and maximum bounding box for the sequence. "
                    "Directional effects face right; ground areas are horizontal perspective ellipses; "
                    "vertical beams descend from above. Preserve open transparent-intended gaps, "
                    "avoid opaque fog covering gameplay. One frame only, no grid. "
                    f"Frame {i}/{len(phases)}: {phase}."
                })
            write(f"skills/{owner}/{key}.json", f"Skill — {owner} — {data['name']}",
                  prompts, source_id=key, owner=owner, kind="VFX",
                  animation={"fps": 12, "loop": False, "anchor": [0.5, 0.5],
                             "passive_indicator": passive})

    pilot = [
        {"name": "01_mago", "prompt": STYLE + BODY + DESIGNS["mage"] + "Neutral idle pose."},
        {"name": "02_jabali_colosal", "prompt": STYLE + BODY +
         "Colossal wild boar boss, dark brown bristles, large ivory tusks, bronze shoulder plates. Neutral idle pose."},
        {"name": "03_golpe_gelido", "prompt": STYLE +
         "Isolated cyan ice spell impact, chunky ice shards and open frost ring, centered, no character, no ground, one frame."},
    ]
    write("00_prueba_estilo.json", "Mago Infinito — prueba de coherencia", pilot, kind="Prueba")
    manifest = {
        "source": "https://github.com/f3r4lonso/mago-infinito",
        "source_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "counts": {"heroes": len(heroes), "bosses": len(bosses), "enemies": len(enemies),
                   "summons_and_forms": len(SUMMONS), "skills": sum(map(len, skills.values())),
                   "batches": len(inventory), "images": sum(x["images"] for x in inventory)},
        "skills_by_owner": {k: list(v) for k, v in skills.items()},
        "batches": inventory,
    }
    (out / "manifest.catalog.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(manifest["counts"], indent=2))


if __name__ == "__main__":
    main()
