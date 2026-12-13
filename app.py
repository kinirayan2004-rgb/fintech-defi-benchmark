"""Launch the dashboard packaged in the repository's release archive."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import runpy

import streamlit as st


@st.cache_resource
def prepare_dashboard(archive, revision):
    workspace = TemporaryDirectory(prefix="fintech-defi-")
    with ZipFile(archive) as release:
        for name in ("app.py", "rules.json", "interface/index.html"):
            release.extract(name, workspace.name)
    return workspace


archive = Path(__file__).with_name("fintech-defi-streamlit.zip")
workspace = prepare_dashboard(archive, archive.stat().st_mtime_ns)
runpy.run_path(str(Path(workspace.name) / "app.py"), run_name="__main__")
