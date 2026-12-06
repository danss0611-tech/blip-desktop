import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "ferramentas"))

import sobras  # noqa: E402


def _criar(base, rel, tam=10):
    p = base / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"x" * tam)


def test_podar_tira_as_sobras_e_deixa_o_que_o_blip_usa(tmp_path):
    for rel in ("opengl32sw.dll", "Qt6Quick.dll", "Qt6QmlModels.dll", "Qt6Pdf.dll",
                "plugins/platforminputcontexts/qtvirtualkeyboardplugin.dll",
                "plugins/platforms/qminimal.dll", "translations/qtdeclarative_pt_BR.qm"):
        _criar(tmp_path, rel)
    fica = ("Qt6Core.dll", "Qt6Gui.dll", "Qt6Widgets.dll", "QtWidgets.pyd",
            "plugins/platforms/qwindows.dll", "plugins/imageformats/qico.dll",
            "translations/qtbase_pt_BR.qm")
    for rel in fica:
        _criar(tmp_path, rel)
    assert sobras.podar(str(tmp_path)) == 70
    restam = sorted(os.path.relpath(os.path.join(r, n), tmp_path).replace(os.sep, "/")
                    for r, _, ns in os.walk(tmp_path) for n in ns)
    assert restam == sorted(fica)
    assert not (tmp_path / "plugins" / "platforminputcontexts").exists()


def test_podar_pasta_ja_podada_nao_quebra(tmp_path):
    assert sobras.podar(str(tmp_path)) == 0
