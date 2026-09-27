label start:

    show screen navigation_arrows

    $ day_01_dead = False
    call prologue
    call day_01
    if not day_01_dead:
        call day_02
        call day_03

    return