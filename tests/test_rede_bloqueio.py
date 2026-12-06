import socket
import time

from blip_desktop.rede import Par, Rede, montar_carta

ID_A, ID_B = "a" * 16, "b" * 16


def rede_com_pares():
    r = Rede("eu" * 8, "PC")
    agora = time.monotonic()
    r._pares = {ID_A: Par(ID_A, "Ana", "PC-A", "10.0.0.2", 1, agora),
                ID_B: Par(ID_B, "Bia", "PC-B", "10.0.0.3", 1, agora)}
    return r


def receber(r, de_id, ip):
    a, b = socket.socketpair()
    a.sendall(montar_carta(de_id, [{"tipo": "papel", "texto": "oi"}]))
    a.shutdown(socket.SHUT_WR)
    r._receber(b, ip)
    a.close()


def test_bloqueado_some_da_lista():
    r = rede_com_pares()
    r.definir_bloqueados([ID_A])
    assert [p.id for p in r.pares()] == [ID_B]


def test_carta_de_bloqueado_nao_chega():
    r = rede_com_pares()
    r.definir_bloqueados([ID_A])
    receber(r, ID_A, "10.0.0.2")
    receber(r, ID_B, "10.0.0.3")
    assert [e[1] for e in r.eventos() if e[0] == "chegou"] == ["Bia"]


def test_desbloquear_volta():
    r = rede_com_pares()
    r.definir_bloqueados([ID_A])
    r.definir_bloqueados([])
    assert len(r.pares()) == 2
