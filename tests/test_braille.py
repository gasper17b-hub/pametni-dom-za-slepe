from pametni_dom.braille import razdeli_na_vrstice, v_braille


def test_sumniki():
    assert v_braille("čšž") == "⠡⠱⠮"


def test_velike_crke():
    assert v_braille("Luč") == v_braille("luč") == "⠇⠥⠡"


def test_stevila():
    assert v_braille("21") == "⠼⠃⠁"
    assert v_braille("a 10 b") == "⠁⠀⠼⠁⠚⠀⠃"


def test_decimalno_stevilo():
    assert v_braille("21,5") == "⠼⠃⠁⠂⠑"


def test_vrstice():
    assert razdeli_na_vrstice("⠁" * 45, 20) == ["⠁" * 20, "⠁" * 20, "⠁" * 5]
