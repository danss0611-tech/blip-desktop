import pytest

from blip_desktop.inicio_win import CHAVE, NOME, desligar, ligado, ligar


class RegFalso:
    HKEY_CURRENT_USER = "HKCU"
    KEY_SET_VALUE, KEY_READ, REG_SZ = 2, 1, 1

    def __init__(self, falha=False):
        self.valores, self.falha, self.chaves = {}, falha, []

    def OpenKey(self, raiz, chave, reservado=0, acesso=0):
        if self.falha:
            raise OSError("sem acesso")
        self.chaves.append((raiz, chave))
        return self

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def CloseKey(self, k):
        pass

    def SetValueEx(self, k, nome, reservado, tipo, valor):
        self.valores[nome] = valor

    def QueryValueEx(self, k, nome):
        if nome not in self.valores:
            raise FileNotFoundError(nome)
        return self.valores[nome], self.REG_SZ

    def DeleteValue(self, k, nome):
        if nome not in self.valores:
            raise FileNotFoundError(nome)
        del self.valores[nome]


@pytest.fixture
def reg_falso():
    return RegFalso()


def test_ligar_desligar(reg_falso):
    assert not ligado(reg_falso)
    assert ligar(r"C:\P\Blip.exe", reg_falso) and ligado(reg_falso)
    assert reg_falso.valores[NOME] == '"C:\\P\\Blip.exe"'
    assert reg_falso.chaves[-1] == ("HKCU", CHAVE)
    assert desligar(reg_falso) and not ligado(reg_falso)


def test_desligar_o_que_nao_existe_esta_ok(reg_falso):
    assert desligar(reg_falso) is True


def test_erros_viram_false():
    r = RegFalso(falha=True)
    assert ligar("x", r) is False and desligar(r) is False and ligado(r) is False


def test_sem_winreg():
    assert ligar("x", None) is False and desligar(None) is False and ligado(None) is False
