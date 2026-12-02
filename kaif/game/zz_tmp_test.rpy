label splashscreen:
    $ config.main_menu = True
    show screen main_menu
    $ renpy.pause(3.0, hard=True)
    $ renpy.screenshot("/private/tmp/claude-501/-Users-kostya-martynovichgmail-com-IdeaProjects-kaif/32ba7b67-edc3-43b4-a9c0-db83ea64aa02/scratchpad/shot_menu.png")
    hide screen main_menu
    show screen atmosphere
    scene bg day1_room
    show lerka_base at day1_single_center
    with dissolve
    $ renpy.pause(2.0, hard=True)
    window show
    liza "Привет, Арсений. Это проверка нового нижнего бара с текстом и шрифтом."
    $ renpy.screenshot("/private/tmp/claude-501/-Users-kostya-martynovichgmail-com-IdeaProjects-kaif/32ba7b67-edc3-43b4-a9c0-db83ea64aa02/scratchpad/shot_say.png")
    $ renpy.quit()
    return
