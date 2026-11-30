from pametni_dom.sporocila import PREDNOST_ALARM, sestavi_sporocilo


def e(entity_id, state, **attrs):
    return {"entity_id": entity_id, "state": state, "attributes": attrs}


def test_luc():
    s = sestavi_sporocilo(e("light.dnevna", "off"), e("light.dnevna", "on", friendly_name="Luč v dnevni"))
    assert s.besedilo == "Luč v dnevni je prižgana."


def test_brez_spremembe():
    assert sestavi_sporocilo(e("light.x", "on"), e("light.x", "on")) is None


def test_poplava_je_alarm():
    s = sestavi_sporocilo(None, e("binary_sensor.voda", "on", device_class="moisture", friendly_name="Kopalnica"))
    assert s.prednost == PREDNOST_ALARM
    assert "voda" in s.besedilo


def test_dim():
    s = sestavi_sporocilo(None, e("binary_sensor.dim", "on", device_class="smoke", friendly_name="Detektor dima"))
    assert s.prednost == PREDNOST_ALARM


def test_vrata():
    s = sestavi_sporocilo(None, e("binary_sensor.vrata", "on", device_class="door", friendly_name="Vhodna vrata"))
    assert s.besedilo == "Vhodna vrata: odprto."


def test_nedosegljivo():
    s = sestavi_sporocilo(None, e("lock.vhod", "unavailable", friendly_name="Ključavnica"))
    assert "ni dosegljiva" in s.besedilo
