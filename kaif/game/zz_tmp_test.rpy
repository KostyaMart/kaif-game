label splashscreen:
    show screen atmosphere
    scene bg day1_room
    show lerka_base at day1_single_center
    with dissolve
    $ renpy.pause(1.5, hard=True)
    lerka "Привет, Арсений. Это проверка нового нижнего бара: текст, шрифт и имя говорящего."
    return
screen zz_timer():
    timer 6.0 action Function(renpy.screenshot, "/private/tmp/claude-501/-Users-kostya-martynovichgmail-com-IdeaProjects-kaif/32ba7b67-edc3-43b4-a9c0-db83ea64aa02/scratchpad/shot_say.png")
    timer 8.0 action Quit(confirm=False)
init 10 python:
    config.overlay_screens.append("zz_timer")
