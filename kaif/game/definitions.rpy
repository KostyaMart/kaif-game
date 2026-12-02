image bg black = Solid("#000")

image bg prologue_room = im.Scale("images/backgrounds/background_prologue_ars_room.png", 3840, 2160)
image bg prologue_outside = im.Scale("images/backgrounds/background_prologue_outside.png", 3840, 2160)
image bg prologue_busstop = im.Scale("images/backgrounds/background_prologue_busstop.png", 3840, 2160)
image bg prologue_bus = im.Scale("images/backgrounds/background_prologue_bus.jpg", 3840, 2160)

image bg day1_room = im.Scale("images/backgrounds/background_ars_room.png", 3840, 2160)
image bg day1_kitchen = im.Scale("images/backgrounds/background_ars_kitchen.png", 3840, 2160)
image bg day1_house = im.Scale("images/backgrounds/background_ars_house.png", 3840, 2160)
image bg day1_gate = im.Scale("images/backgrounds/background_playground_gate.png", 3840, 2160)
image bg day1_leopold = im.Scale("images/backgrounds/background_playground_leopold.png", 3840, 2160)
image bg day1_park = im.Scale("images/backgrounds/background_park_bogdan.png", 3840, 2160)
image bg day1_evening_park = im.Scale("images/backgrounds/background_park_100.png", 3840, 2160)
image bg day1_aleya = im.Scale("images/backgrounds/background_aleya.png", 3840, 2160)
image bg day1_krasnaya = im.Scale("images/backgrounds/background_krasnaya.png", 3840, 2160)
image bg day1_eco = im.Scale("images/backgrounds/background_eco.png", 3840, 2160)
image bg day1_mc = im.Scale("images/backgrounds/background_mc.png", 3840, 2160)
image bg day1_za_mc = im.Scale("images/backgrounds/background_za_mc.png", 3840, 2160)
image bg day1_atb_drink = im.Scale("images/backgrounds/background_atb_drink.png", 3840, 2160)
image bg day1_atb_other = im.Scale("images/backgrounds/background_atb_other.png", 3840, 2160)
image bg day1_atb_kassa = im.Scale("images/backgrounds/background_atb_kassa.png", 3840, 2160)
image bg day1_suhari = im.Scale("images/backgrounds/background_suhari_empty.png", 3840, 2160)
image bg day1_room_dark = im.Scale("images/backgrounds/background_ars_room_dark.png", 3840, 2160)
image bg day1_kitchen_dark = im.MatrixColor(
    im.Scale("images/backgrounds/background_ars_kitchen.png", 3840, 2160),
    im.matrix.brightness(-0.35)
)
image bg day2_109_dark = im.MatrixColor(
    im.Scale("images/backgrounds/background_playground_bench.png", 3840, 2160),
    im.matrix.brightness(-0.45)
)

image bg day1_stovetop = "bg day1_suhari"
image bg day1_evening_walk = "bg day1_evening_park"
image bg day2_room = "bg day1_room"
image bg day2_bathroom = im.Scale("images/backgrounds/background_ars_bathroom.png", 3840, 2160)
image bg day2_house = "bg day1_house"
image bg day2_outside = im.Scale("images/backgrounds/background_outside_1.png", 3840, 2160)
image bg day2_109_entrance = im.Scale("images/backgrounds/background_109_vhod.png", 3840, 2160)
image bg day2_109_main = im.Scale("images/backgrounds/background_109_main.png", 3840, 2160)
image bg day2_109_toilet = im.Scale("images/backgrounds/background_109_toilet.png", 3840, 2160)
image bg day2_atb_drink = "bg day1_atb_drink"
image bg day2_atb_other = "bg day1_atb_other"
image bg day2_atb_kassa = "bg day1_atb_kassa"
image bg day2_playground_gate = "bg day1_gate"
image bg day2_playground = im.Scale("images/backgrounds/background_playground_bench.png", 3840, 2160)
image bg day2_playground_leopold = "bg day1_leopold"
image bg day2_notarius = im.Scale("images/backgrounds/background_notarius.png", 3840, 2160)
image bg day2_room_dark = "bg day1_room_dark"
image bg day3_room = "bg day1_room"
image bg day3_bathroom = "bg day2_bathroom"
image bg day3_house = "bg day1_house"
image bg day3_outside_1 = im.Scale("images/backgrounds/background_outside_1.png", 3840, 2160)
image bg day3_outside_2 = im.Scale("images/backgrounds/background_outside_2.png", 3840, 2160)
image bg day3_bush = im.Scale("images/backgrounds/background_bush.png", 3840, 2160)
image bg day3_predslava = im.Scale("images/backgrounds/background_predslava.png", 3840, 2160)
image bg day3_park = "bg day1_park"
image bg day3_room_dark = "bg day1_room_dark"
image bg day3_kitchen = "bg day1_kitchen"
image bg day3_atb_drink = "bg day1_atb_drink"
image bg day3_atb_other = "bg day1_atb_other"
image bg day3_atb_kassa = "bg day1_atb_kassa"
image bg day3_park_evening = im.Scale("images/backgrounds/background_park_100.png", 3840, 2160)
image bg day3_val_1 = im.Scale("images/backgrounds/background_val_1.png", 3840, 2160)
image bg day3_val_2 = im.Scale("images/backgrounds/background_val_2.png", 3840, 2160)
image bg day3_rechport = im.Scale("images/backgrounds/background_rechport.png", 3840, 2160)
image bg day3_lera_outside = im.Scale("images/backgrounds/background_lera_outside.png", 3840, 2160)
image bg day3_notarius = "bg day2_notarius"
image bg day3_playground_night = "bg day2_109_dark"

## Спрайты - исходные изображения 4096x4096 без обрезки (фигура в центре холста).
## Расположение: верхний край нижнего бара с текстом проходит по паху персонажа,
## нижняя часть тела уходит под бар. Для этого каждая позиция ставит холст так,
## чтобы строка холста SPRITE_CROTCH (пах) оказалась на высоте SPRITE_BAR_Y.
define SPRITE_BAR_Y = 1620      # y верхнего края нижнего бара (2160 - 555 + неровность края)
define SPRITE_CROTCH = 2140     # строка холста 4096x4096, на которой у фигур пах
define SPRITE_CENTER_X = 0.507  # центр фигуры по горизонтали (доля ширины холста)

## Исходные холсты тяжёлые (4096x4096), увеличиваем кэш изображений.
define config.image_cache_size_mb = 1200

image liza_base = "images/characters/liza/liza_base.png"
image vovan_base = "images/characters/vovan/vovan_base.png"
image marpi_base = "images/characters/marpi/marpi_base.png"
image tina_base = "images/characters/tina/tina_base.png"
image dana_base = "images/characters/dana/dana_base.png"
image lerka_base = "images/characters/lerka/lerka_base.png"
image yulia_base = "images/characters/yulya/ukats_default.png"

## Каждая позиция: плавное появление со смещением снизу, затем лёгкое "дыхание"
## (микродвижение), и плавное исчезновение при hide.
## Параметры позиции записаны явно в каждом трансформе: события
## show/hide/replace в ATL не передаются во вложенные трансформы.

transform day1_single_center:
    xpos 1920 xanchor SPRITE_CENTER_X yanchor 0.0 ypos int(SPRITE_BAR_Y - SPRITE_CROTCH * 0.78) zoom 0.78
    on show:
        alpha 0.0 yoffset 40
        easein 0.7 alpha 1.0 yoffset 0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on replace:
        alpha 1.0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on hide:
        easeout 0.35 alpha 0.0

## Сидящая за диваном (109): ниже стоячей позиции, а нижнюю часть закрывает
## спинка дивана - слой fg_109_sofa рисуется поверх спрайта (zorder 1).
define SOFA_BACK_Y = 750

transform day2_109_seated:
    xpos 1920 xanchor SPRITE_CENTER_X yanchor 0.0 ypos -15 zoom 0.78
    on show:
        alpha 0.0 yoffset 40
        easein 0.7 alpha 1.0 yoffset 0
        block:
            ease 3.4 yoffset -5
            ease 3.4 yoffset 0
            repeat
    on replace:
        alpha 1.0
        block:
            ease 3.4 yoffset -5
            ease 3.4 yoffset 0
            repeat
    on hide:
        easeout 0.35 alpha 0.0

image fg_109_sofa = Composite(
    (3840, 2160),
    (0, SOFA_BACK_Y), Crop((0, SOFA_BACK_Y, 3840, 2160 - SOFA_BACK_Y), "images/backgrounds/background_109_main.png")
)

transform day1_pair_left:
    xpos 1228 xanchor SPRITE_CENTER_X yanchor 0.0 ypos int(SPRITE_BAR_Y - SPRITE_CROTCH * 0.74) zoom 0.74
    on show:
        alpha 0.0 yoffset 40
        easein 0.7 alpha 1.0 yoffset 0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on replace:
        alpha 1.0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on hide:
        easeout 0.35 alpha 0.0

transform day1_pair_right:
    xpos 2612 xanchor SPRITE_CENTER_X yanchor 0.0 ypos int(SPRITE_BAR_Y - SPRITE_CROTCH * 0.74) zoom 0.74
    on show:
        alpha 0.0 yoffset 40
        easein 0.7 alpha 1.0 yoffset 0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on replace:
        alpha 1.0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on hide:
        easeout 0.35 alpha 0.0

transform day1_mac_left:
    xpos 1145 xanchor SPRITE_CENTER_X yanchor 0.0 ypos int(SPRITE_BAR_Y - SPRITE_CROTCH * 0.74) zoom 0.74
    on show:
        alpha 0.0 yoffset 40
        easein 0.7 alpha 1.0 yoffset 0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on replace:
        alpha 1.0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on hide:
        easeout 0.35 alpha 0.0

transform day1_mac_right:
    xpos 2695 xanchor SPRITE_CENTER_X yanchor 0.0 ypos int(SPRITE_BAR_Y - SPRITE_CROTCH * 0.74) zoom 0.74
    on show:
        alpha 0.0 yoffset 40
        easein 0.7 alpha 1.0 yoffset 0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on replace:
        alpha 1.0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on hide:
        easeout 0.35 alpha 0.0

transform day2_group_left:
    xpos 767 xanchor SPRITE_CENTER_X yanchor 0.0 ypos int(SPRITE_BAR_Y - SPRITE_CROTCH * 0.66) zoom 0.66
    on show:
        alpha 0.0 yoffset 40
        easein 0.7 alpha 1.0 yoffset 0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on replace:
        alpha 1.0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on hide:
        easeout 0.35 alpha 0.0

transform day2_group_left_center:
    xpos 1343 xanchor SPRITE_CENTER_X yanchor 0.0 ypos int(SPRITE_BAR_Y - SPRITE_CROTCH * 0.66) zoom 0.66
    on show:
        alpha 0.0 yoffset 40
        easein 0.7 alpha 1.0 yoffset 0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on replace:
        alpha 1.0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on hide:
        easeout 0.35 alpha 0.0

transform day2_group_center:
    xpos 1920 xanchor SPRITE_CENTER_X yanchor 0.0 ypos int(SPRITE_BAR_Y - SPRITE_CROTCH * 0.66) zoom 0.66
    on show:
        alpha 0.0 yoffset 40
        easein 0.7 alpha 1.0 yoffset 0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on replace:
        alpha 1.0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on hide:
        easeout 0.35 alpha 0.0

transform day2_group_right_center:
    xpos 2497 xanchor SPRITE_CENTER_X yanchor 0.0 ypos int(SPRITE_BAR_Y - SPRITE_CROTCH * 0.66) zoom 0.66
    on show:
        alpha 0.0 yoffset 40
        easein 0.7 alpha 1.0 yoffset 0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on replace:
        alpha 1.0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on hide:
        easeout 0.35 alpha 0.0

transform day2_group_right:
    xpos 3073 xanchor SPRITE_CENTER_X yanchor 0.0 ypos int(SPRITE_BAR_Y - SPRITE_CROTCH * 0.66) zoom 0.66
    on show:
        alpha 0.0 yoffset 40
        easein 0.7 alpha 1.0 yoffset 0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on replace:
        alpha 1.0
        block:
            ease 3.4 yoffset -7
            ease 3.4 yoffset 0
            repeat
    on hide:
        easeout 0.35 alpha 0.0
