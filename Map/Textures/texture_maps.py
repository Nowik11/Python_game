from dataclasses import dataclass


@dataclass
class TextureMap:
    terrain = {
        "platform_left" : "cave/platform_left.png" ,
        "platform_right" : "cave/platform_right.png" ,
        "platform_mid" : "cave/platform_mid.png" ,
        "platform_single" : "cave/platform_single.png" ,
        "stone_bottom" : "cave/stone_bottom.png" ,
        "stone_bottom_left" : "cave/stone_bottom_left.png" ,
        "stone_bottom_right" : "cave/stone_bottom_right.png" ,
        "stone_center" : "cave/stone_center.png" ,
        "stone_inner_bottom_left" : "cave/stone_inner_bottom_left.png" ,
        "stone_inner_bottom_right" : "cave/stone_inner_bottom_right.png" ,
        "stone_inner_top_left" : "cave/stone_inner_top_left.png" ,
        "stone_inner_top_right" : "cave/stone_inner_top_right.png" ,
        "stone_left" : "cave/stone_left.png" ,
        "stone_right" : "cave/stone_right.png" ,
        "stone_top" : "cave/stone_top.png",
        "stone_top_left" : "cave/stone_top_left.png" ,
        "stone_top_right" : "cave/stone_top_right.png" ,
        "ore_crystal" : "cave/ore_crystal.png" ,
        "ore_gold" : "cave/ore_gold.png"
    }

    decorations = {
        "background_wall" : "cave/background_wall.png" ,
        "background_wall_dark" : "cave/background_wall_dark.png" ,
        "crystal_blue" : "cave/crystal_blue.png",
        "crystal_purple" : "cave/crystal_purple.png",
        "gravel" : "cave/gravel.png",
        "mushroom" : "cave/mushroom.png",
        "rocks" : "cave/rocks.png",
        "stalactite" : "cave/stalactite.png",
        "stalagmite" : "cave/stalagmite.png",

    }

    interactables = {
        "pedestal_heart" : "pedestals/pedestal_heart.png" ,
        "pedestal_sword" : "pedestals/pedestal_sword.png" ,
        "pedestal_empty" : "pedestals/pedestal_empty.png" ,
    }



