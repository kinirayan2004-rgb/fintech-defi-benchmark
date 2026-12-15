"""Launch the dashboard and support releases predating the scrollable viewport."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import runpy
import json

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


def apply_audit(page):
    html = page.read_text(encoding='utf-8')
    marker = 'id="dataset">'
    start = html.index(marker) + len(marker)
    end = html.index('</script>', start)
    data = json.loads(html[start:end])
    if 'ngFull' in data['sources']:
        return
    s = data['sources'] = {k:v for k,v in data['sources'].items() if not k.startswith('ref')}
    s['maBank']=['AMDIE · texte législatif marocain', 'Loi 103-12 du 24 décembre 2014, art. 15, 16 et 34', 'https://amdie.gov.ma/wp-content/uploads/2024/01/Loi-103-12.pdf#page=24']
    s['maCrowd'][1]='Loi 15-18 · agréments et publication des circulaires le 31 août 2023'
    s['maAlert'][1]='Mise en garde conjointe du 5 avril 2022 sur les monnaies virtuelles'
    s['frMica'][1]='MiCA · règlement (UE) 2023/1114 du 31 mai 2023, considérant 22, art. 59 à 63 et 71'
    s['ngArip'][2]='https://sec.gov.ng/documents/1294/ARIP-Framework-for-the-Onboarding-of-VASPs_4624.pdf'
    s['egLaw']=['GAFIMOAN · rapport hébergé par le GAFI', 'Égypte, suivi de mai 2024, p. 10 · art. 206 et décision 1006/2023', 'https://www.fatf-gafi.org/content/dam/fatf-gafi/fsrb-fur/Egypt-FUR-MENAFATF-May-2024.pdf.coredownload.pdf#page=10']
    s['egPay']=['Central Bank of Egypt', 'Agrément des opérateurs et prestataires de paiement, 19 juin 2025', 'https://www.cbe.org.eg/en/news-publications/news/2025/06/19/08/20/psos-and-psps-licensing-rules']
    s['ngFull']=['SEC Nigeria', 'Enregistrement définitif de trois plateformes, 10 décembre 2026', 'https://sec.gov.ng/for-investors/keep-track-of-circulars/sec-nigeria-grants-approvals-to-digital-asset-exchanges-and-other-virtual-asset-service-providers/']
    s['wbBook']=['Banque mondiale', 'The Little Data Book on Financial Inclusion 2025, notes et fiches pays', 'https://thedocs.worldbank.org/en/doc/be6615202d1f08a25855c8ac2d615122-0050012025/related/Little-Data-Book-2025-Web.pdf']
    ma,fr,ng,eg=[data['country'][c] for c in ('MAR','FRA','NGA','EGY')]
    ma[1][1]='L’article 34 de la loi 103-12 impose un agrément préalable du wali de Bank Al-Maghrib après avis du comité des établissements de crédit. Pour le financement collaboratif, la loi 15-18 répartit les demandes entre Bank Al-Maghrib (prêt et don) et l’AMMC (investissement).'
    ma[3]=['Monnaies virtuelles et avant-projet 42.25', 'Les autorités marocaines qualifient de non autorisé l’usage des monnaies virtuelles visé par leur communiqué. Le SGG publie le texte 42.25 au stade d’avant-projet. L’OCDE relève en 2026 l’absence de régime spécifique d’agrément des prestataires sur crypto-actifs.', 'Mise en garde et avant-projet', ['maAlert', 'maDraft', 'maOecd']]
    fr[0][1]='Le considérant 22 de MiCA écarte en principe les services entièrement décentralisés sans intermédiaire. Une entreprise qui fournit ou contrôle un service partiellement décentralisé peut relever du règlement. Les services de paiement suivent leurs propres règles.'
    fr[1][1]='L’ACPR traite les demandes des établissements de paiement. Pour les crypto-actifs, les articles 59 à 63 de MiCA prévoient un agrément ou, pour certaines entités financières déjà habilitées, une notification préalable dans les limites de leur statut.'
    ng[1][1]+=' La SEC distingue cette étape de l’enregistrement définitif.'
    ng[1][3].append('ngFull')
    ng[3]=['Trois plateformes enregistrées le 10 décembre 2026', 'La SEC a annoncé l’enregistrement définitif de Quidax Technologies, Luno FinTech Nigeria et BC Access (Nigeria). L’ISA 2025 fonde sa compétence sur les activités concernées. La SEC décrit une coordination avec la CBN pour les usages de paiement. Le document Proposed Rules est cité comme projet.', 'Décisions, loi et projet', ['ngFull', 'ngIsa', 'ngCoord', 'ngDraft']]
    eg[0][3]=['egPay','egFra']
    eg[1][1]='Les règles de la CBE de juin 2025 prévoient notamment des exigences de capital et de garanties pour les établissements de paiement, avec des conditions propres aux acteurs étrangers. La FRA encadre les activités financières non bancaires visées par la loi 5/2022.'
    eg[3]=['Interdiction de fait', 'Selon l’OCDE, aucune autorisation spéciale n’avait été délivrée en septembre 2026. L’article 206 de la loi 194/2020 subordonne les activités visées à une autorisation du conseil de la CBE. Le GAFIMOAN documente la décision restrictive 1006/2023.', 'Interdiction de fait documentée en septembre 2026', ['egLaw', 'egAlert', 'maOecd']]
    data['cases'][1][3]=['Tenir compte de la position restrictive des autorités. Le texte 42.25 est présenté par le SGG comme avant-projet.', 'Vérifier le service fourni et la voie applicable sous MiCA, agrément ou notification selon le statut.', 'Contrôler l’enregistrement auprès de la SEC. Une admission à l’incubation ne suffit pas à prouver un enregistrement définitif.', 'La loi prévoit une autorisation spéciale. En septembre 2026, l’OCDE relevait une interdiction de fait et aucune autorisation délivrée.']
    data['findex']['metrics']['account'][1]='Adultes de 15 ans ou plus déclarant un compte individuel ou joint auprès d’une institution financière ou un usage personnel du mobile money dans les douze derniers mois.'
    data['findex']['insights']['account']['2024']='Au Maroc, les deux estimations s’arrondissent à 44,4 % en 2021 et 2024. Sur la même période, le Nigéria passe de 45,3 % à 63,3 %, soit 17,9 points de hausse estimée.'
    payload = json.dumps(data, ensure_ascii=False, separators=(',',':')).replace('<', r'\u003c')
    html = html[:start] + payload + html[end:]
    changes = {
        'Avant-projet 42.25':'Usage restreint · projet 42.25',
        'ISA 2025 · projets SEC':'SEC · 3 enregistrements en décembre',
        'Autorisation exigée':'Interdiction de fait',
        'Le Maroc documente un avant-projet. Les trois pays de comparaison appliquent des mécanismes distincts, de MiCA en France aux restrictions égyptiennes.':'L’avant-projet marocain coexiste avec des restrictions. La France applique MiCA, le Nigéria enregistre des plateformes et l’OCDE relève une interdiction de fait en Égypte.',
        "const signed=n=>n==null?'n. d.':(n>0?":"const signed=n=>n==null?'n. d.':Math.abs(n)<0.05?'0,0 pt':(n>0?",
        'const insight=findex.insights[m]?.[y];':'const insight=state.selected.length===4?findex.insights[m]?.[y]:null;',
        "'ngIsa','egLaw','egFra'":"'ngIsa','egFra'",
        "'frAmf','egPay']":"'frAmf','egPay','ngFull']",
        "['ngIsa','ngCoord'],['egLaw','egAlert']":"['ngFull','ngCoord'],['egLaw','egAlert','maOecd']",
        ",['ref','Références de méthode']":"",
        'Le choix des séries s’appuie sur les dimensions d’accès et d’usage de la GPFI. Les statistiques d’infrastructure et de transactions de la BRI et du FMI servent de repères méthodologiques. Les taux affichés proviennent tous de la même enquête.':'En 2024, les marges d’erreur globales publiées sont de 3,4 points au Maroc, 3,7 en France et en Égypte et 4,4 au Nigéria. Elles varient selon le sous-groupe. La connectivité mobile française provient du Gallup World Poll intégré au recueil de la Banque mondiale.',
        'Stable à 0,1 pt près':'Écart inférieur à 0,05 pt',
        'Teinte plus foncée pour un taux plus élevé':'Taux estimés · Les petits écarts peuvent tenir à l’échantillonnage',
    }
    for old, new in changes.items():
        html = html.replace(old, new)
    page.write_text(html, encoding='utf-8')


@st.cache_resource
def prepare_dashboard(archive, revision, final_html):
    workspace = TemporaryDirectory(prefix="fintech-defi-")
    with ZipFile(archive) as release:
        for name in ("app.py", "rules.json", "interface/index.html"):
            release.extract(name, workspace.name)
    adapt_legacy_release(Path(workspace.name))
    page = Path(workspace.name) / "interface/index.html"
    if final_html:
        page.write_bytes(final_html)
    else:
        apply_audit(page)
    return workspace


archive = Path(__file__).with_name("fintech-defi-streamlit.zip")
dashboard = archive.with_name("benchmark_Dash1.html")
final_html = dashboard.read_bytes() if dashboard.is_file() else None
workspace = prepare_dashboard(archive, archive.stat().st_mtime_ns, final_html)
runpy.run_path(str(Path(workspace.name) / "app.py"), run_name="__main__")
