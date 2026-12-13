"""Launch the dashboard and support releases predating the scrollable viewport."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import runpy

import streamlit as st


SCROLL_STYLE = """
@media screen {
  html,body{height:100%;margin:0;overflow:hidden}
  #viewport{height:100%;overflow:auto;overscroll-behavior-y:contain;scroll-padding-top:60px;outline:none}
  body:has(dialog[open]) #viewport{overflow:hidden}
  dialog{overflow-y:auto;overscroll-behavior:contain;max-height:88dvh}
  .matrix-scroll,.data-scroll{overflow-x:auto;overflow-y:hidden}
  .matrix-layout>*{min-width:0}
  .matrix-cell,.data-table button{touch-action:auto}
  .controls,.actions,.control,.map-head,.map-foot,.reading-title,.reference-entry>*{min-width:0;max-width:100%}
  .reference-entry,.byline,.map-foot,.source-list{overflow-wrap:anywhere}
  @media(max-width:850px){
    #viewport{scroll-padding-top:8px}
    .data-table th:first-child{width:140px;min-width:140px}
    .filter-menu{left:auto;right:0}
    .heading .filter-menu{left:0;right:auto}
  }
}
"""
HOST_STYLE = """
[data-testid="stMain"]{overflow:hidden}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]{gap:0}
iframe[title$=".atlas"]{width:100%;height:100vh!important;height:100dvh!important;border:0;display:block}
"""


def adapt_legacy_release(root):
    page = root / "interface/index.html"
    html = page.read_text(encoding="utf-8")
    if 'id="viewport"' in html:
        return
    region = '<div id="viewport" role="region" aria-label="Comparatif Fintech et DeFi" tabindex="0">'
    html = html.replace("</style>", SCROLL_STYLE + "</style>", 1)
    html = html.replace("<body>", "<body>" + region, 1)
    html = html.replace("</footer>", "</footer></div>", 1)
    html = html.replace("window.scrollTo(0,0)", "document.getElementById('viewport').scrollTop=0")
    html = html.replace("{height:850}", "{height:window.innerHeight}")
    page.write_text(html, encoding="utf-8")
    script = root / "app.py"
    source = script.read_text(encoding="utf-8")
    source = source.replace("iframe{width:100%;height:100dvh!important;border:0;display:block}", HOST_STYLE)
    script.write_text(source, encoding="utf-8")


@st.cache_resource
def prepare_dashboard(archive, revision):
    workspace = TemporaryDirectory(prefix="fintech-defi-")
    with ZipFile(archive) as release:
        for name in ("app.py", "rules.json", "interface/index.html"):
            release.extract(name, workspace.name)
    adapt_legacy_release(Path(workspace.name))
    return workspace


archive = Path(__file__).with_name("fintech-defi-streamlit.zip")
workspace = prepare_dashboard(archive, archive.stat().st_mtime_ns)
runpy.run_path(str(Path(workspace.name) / "app.py"), run_name="__main__")
