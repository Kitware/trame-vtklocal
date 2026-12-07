import pytest
from trame.app import get_server
from vtkmodules.vtkRenderingCore import vtkRenderer, vtkRenderWindow

import trame_vtklocal.module
from trame.widgets import vtklocal


class CountingRenderWindow(vtkRenderWindow):
    """Counts Render() calls without drawing, so the test needs no OpenGL."""

    def __init__(self):
        super().__init__()
        self.render_calls = 0

    def Render(self):
        self.render_calls += 1


@pytest.fixture
def server(monkeypatch, request):
    # Skip downloading the VTK.wasm files: these tests never reach a browser.
    monkeypatch.setattr(trame_vtklocal.module, "register_wasm", lambda *_, **__: {})
    return get_server(request.node.name, client_type="vue3")


@pytest.fixture
def render_window():
    window = CountingRenderWindow()
    window.AddRenderer(vtkRenderer())
    return window


def test_renders_on_init_by_default(server, render_window):
    vtklocal.LocalView(render_window, trame_server=server)
    assert render_window.render_calls == 1


def test_render_on_init_false_skips_the_render(server, render_window):
    view = vtklocal.LocalView(render_window, trame_server=server, render_on_init=False)
    assert render_window.render_calls == 0
    assert view.get_wasm_id(render_window) != 0
