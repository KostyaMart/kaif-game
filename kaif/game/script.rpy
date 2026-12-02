label start:

    show screen navigation_arrows

    call prologue
    call day_01
    $ day_01_result = _return
    if day_01_result != "dead":
        call day_02
        call day_03

    return