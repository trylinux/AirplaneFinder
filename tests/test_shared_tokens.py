"""Both shells — the public site and the management pages — take their fonts
and colours from one file, static/css/tokens.css, so the two cannot drift
apart, and neither loads fonts from a third party."""
import re

import pytest


def test_tokens_file_defines_the_palette_and_fonts(client):
    r = client.get("/assets/css/tokens.css")
    assert r.status_code == 200
    css = r.get_data(as_text=True)
    for token in ("--paper:", "--ink:", "--sign:", "--magenta:", "--display:", "--ui:", "--mono:",
                  "--bg:", "--text-dim:", "--primary:"):
        assert token in css, token
    assert "@font-face" in css


def test_every_font_file_the_tokens_reference_is_served(client):
    css = client.get("/assets/css/tokens.css").get_data(as_text=True)
    files = sorted(set(re.findall(r'url\("\.\./fonts/([^"]+)"\)', css)))
    assert len(files) > 10
    for f in files:
        assert client.get(f"/assets/fonts/{f}").status_code == 200, f


@pytest.mark.parametrize("sheet", ["style.css", "admin.css"])
def test_shell_stylesheets_do_not_redefine_the_palette(client, sheet):
    css = client.get(f"/assets/css/{sheet}").get_data(as_text=True)
    assert "--paper:" not in css and "--bg:" not in css and "@font-face" not in css


def test_public_shell_loads_tokens_before_its_stylesheet(client):
    body = client.get("/").get_data(as_text=True)
    assert body.index("css/tokens.css") < body.index("css/style.css")


def test_admin_shell_loads_tokens_and_no_third_party_fonts(admin_client):
    r = admin_client.get("/admin")
    assert r.status_code == 200
    body = r.get_data(as_text=True)
    assert body.index("css/tokens.css") < body.index("css/admin.css")
    assert "fonts.googleapis.com" not in body
    csp = r.headers.get("Content-Security-Policy", "")
    assert "googleapis" not in csp and "gstatic" not in csp
