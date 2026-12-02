################################################################################
## Визуальный слой: переходы, камера, атмосфера, анимации интерфейса, эффекты.
##
## Цветовая палитра проекта НЕ затрагивается: используются только нейтральные
## (чёрные / серые) полупрозрачные тени и зерно, никаких цветовых фильтров.
################################################################################

init offset = -1

## Переходы ####################################################################
##
## Более медленные и мягкие, чем стандартные, для кинематографичной подачи.

define fade = Fade(0.7, 0.15, 0.7)
define dissolve = Dissolve(0.6)
define slow_dissolve = Dissolve(1.2)
define slow_fade = Fade(1.4, 0.4, 1.4)
define blink = Fade(0.15, 0.0, 0.25)
define flash = Fade(0.08, 0.0, 0.45, color="#ffffff")
define dread_fade = Fade(1.0, 1.5, 1.2)

## Тряска экрана для напряжённых моментов (использовать через `with`).
## Быстрые колебания по горизонтали, затухающие сами: Move с bounce и циклами.
define tremor = Move((22, 0), (-22, 0), 0.5, bounce=True, cycles=6, delay=0.5)
define shudder = Move((8, 0), (-8, 0), 0.8, bounce=True, cycles=14, delay=0.8)


## Камера: фоны ################################################################
##
## Любое изображение с тегом "bg" автоматически получает очень медленный
## дрейф камеры (приближение), чтобы статичная сцена оставалась "живой".

transform bg_drift:
    xalign 0.5 yalign 0.5
    zoom 1.02
    linear 55.0 zoom 1.09

transform bg_drift_out:
    xalign 0.5 yalign 0.5
    zoom 1.09
    linear 55.0 zoom 1.02

transform bg_static:
    xalign 0.5 yalign 0.5 zoom 1.0

define config.tag_transform = {"bg": bg_drift}

## Резкое приближение для тревожных моментов (применять: `show layer master at bg_dread`).
transform bg_dread:
    zoom 1.0
    easein 6.0 zoom 1.12

## Дрожание всей сцены (ATL, для `show layer master at scene_tremble`).
transform scene_tremble:
    xoffset 0 yoffset 0
    block:
        linear 0.04 xoffset 10 yoffset -6
        linear 0.04 xoffset -9 yoffset 7
        linear 0.04 xoffset 6 yoffset 4
        linear 0.04 xoffset -7 yoffset -5
        repeat 5
    linear 0.06 xoffset 0 yoffset 0

transform scene_calm:
    xoffset 0 yoffset 0 zoom 1.0


## Атмосфера: виньетка и киноплёнка ############################################
##
## Нейтральная чёрная виньетка по краям + едва заметное серое зерно с
## "подёргиванием". Показывается один раз при старте игры (script.rpy).

transform grain_flicker:
    alpha 0.55
    block:
        xoffset -renpy.random.randint(0, 500) yoffset -renpy.random.randint(0, 500)
        pause 0.09
        repeat

transform vignette_breathe:
    alpha 0.80
    block:
        ease 5.0 alpha 0.92
        ease 5.0 alpha 0.80
        repeat

## Пылинки в воздухе: нейтральные, очень слабые.
transform dust_layer:
    alpha 0.35

## Медленное "дыхание" фона главного и игрового меню.
transform menu_bg_drift:
    xalign 0.5 yalign 0.5 zoom 1.02
    block:
        ease 14.0 zoom 1.06
        ease 14.0 zoom 1.02
        repeat

## Слоты сохранения: появление по очереди.
transform slot_in(delay=0.0):
    alpha 0.0 yoffset 24
    pause delay
    easein 0.45 alpha 1.0 yoffset 0

screen atmosphere():
    zorder -5
    add Transform("images/fx/vignette.png", xysize=(3840, 2160)) at vignette_breathe
    add SnowBlossom(Transform("images/fx/dust.png", zoom=1.4), count=22, border=60,
        xspeed=(-14, 14), yspeed=(-26, -6), start=8, fast=True) at dust_layer
    add Tile("images/fx/grain.png", size=(4352, 2672)) at grain_flicker


## Полоса "кино": чёрные панели сверху и снизу на время сцены (опционально) ####

transform letterbox_top:
    yalign 0.0 yoffset -200
    easein 0.8 yoffset 0

transform letterbox_bottom:
    yalign 1.0 yoffset 200
    easein 0.8 yoffset 0

screen letterbox():
    zorder -4
    add Solid("#000") xsize 3840 ysize 150 at letterbox_top
    add Solid("#000") xsize 3840 ysize 150 at letterbox_bottom


## Хоррор-удар: короткая вспышка/затемнение с тряской ###########################
##
## Использование в сценарии: `call hit` или `show screen hit_pulse` ...

screen hit_pulse():
    zorder 150
    add Solid("#000") at hit_pulse_fx
    timer 1.0 action Hide("hit_pulse")

transform hit_pulse_fx:
    alpha 0.0
    linear 0.06 alpha 0.85
    linear 0.5 alpha 0.0

label horror_hit:
    show screen hit_pulse
    show layer master at scene_tremble
    pause 0.5
    show layer master at scene_calm
    return


## Интерфейс: анимации ########################################################

## Плавное появление блока слева (кнопки меню).
transform menu_slide_in:
    alpha 0.0 xoffset -90
    easein 0.9 alpha 1.0 xoffset 0

## Плавное появление блока справа (заголовок).
transform title_fade_in:
    alpha 0.0 yoffset 40
    pause 0.4
    easein 1.2 alpha 1.0 yoffset 0

## Появление содержимого игрового меню.
transform content_in:
    alpha 0.0 yoffset 30
    easein 0.5 alpha 1.0 yoffset 0

## Варианты выбора: поочерёдное появление и плавное исчезновение после выбора.
transform choice_in(delay=0.0):
    on show:
        alpha 0.0 yoffset 50 zoom 0.98
        pause delay
        easein 0.55 alpha 1.0 yoffset 0 zoom 1.0
    on hide:
        easeout 0.3 alpha 0.0 yoffset -24

## Hover/idle для кнопок: лёгкое смещение и увеличение (события hover/idle
## получают только трансформы, висящие на кнопке).
transform btn_hover:
    on idle:
        easeout 0.22 xoffset 0 zoom 1.0
    on hover:
        easein 0.22 xoffset 24 zoom 1.03
    on selected_idle:
        easeout 0.22 xoffset 0 zoom 1.0
    on selected_hover:
        easein 0.22 xoffset 24 zoom 1.03

transform btn_hover_center:
    on idle:
        easeout 0.22 zoom 1.0
    on hover:
        easein 0.22 zoom 1.04
    on selected_idle:
        easeout 0.22 zoom 1.0
    on selected_hover:
        easein 0.22 zoom 1.04

## Окно диалога: выезжает снизу и мягко исчезает.
transform say_window_in:
    on show:
        alpha 0.0 yoffset 90
        easein 0.45 alpha 1.0 yoffset 0
    on hide:
        easeout 0.3 alpha 0.0 yoffset 60

## Имя говорящего: небольшой въезд слева, исчезает вместе с окном.
transform namebox_in:
    on show:
        alpha 0.0 xoffset -40
        pause 0.12
        easein 0.4 alpha 1.0 xoffset 0
    on hide:
        easeout 0.2 alpha 0.0

## Индикатор "дальше" (если появится): пульсация.
transform pulse:
    alpha 0.5
    block:
        ease 1.0 alpha 1.0
        ease 1.0 alpha 0.5
        repeat

## Стрелки навигации.
transform arrow_idle:
    alpha 0.55
    on hover:
        easein 0.2 alpha 1.0 zoom 1.15
    on idle:
        easeout 0.2 alpha 0.55 zoom 1.0
