"""Render the public CV from the portfolio's structured content."""
from html import escape
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate

ROOT = Path(__file__).resolve().parents[1]
NAVY = colors.HexColor("#13263c")
TEAL = colors.HexColor("#125d5c")
GRAY = colors.HexColor("#526271")

def read(name):
    return json.loads((ROOT / "content" / (name + ".json")).read_text())

styles = {
    "name": ParagraphStyle("name", fontName="Helvetica-Bold", fontSize=31, leading=34, textColor=NAVY, spaceAfter=7),
    "role": ParagraphStyle("role", fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=TEAL, spaceAfter=7),
    "section": ParagraphStyle("section", fontName="Helvetica-Bold", fontSize=15, leading=20, textColor=TEAL, spaceBefore=15, spaceAfter=7, keepWithNext=True),
    "entry": ParagraphStyle("entry", fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=NAVY, spaceBefore=4, spaceAfter=2, keepWithNext=True),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14, textColor=NAVY, spaceAfter=7, alignment=TA_LEFT),
    "meta": ParagraphStyle("meta", fontName="Helvetica", fontSize=9, leading=13, textColor=GRAY, spaceAfter=4),
}

def line(value, style="body", markup=False):
    return Paragraph(value if markup else escape(value), styles[style])

def anchor(url, label):
    return f'<link href="{escape(url,quote=True)}" color="#125d5c">{escape(label)}</link>'

profile = read("profile")
projects = read("projects")
papers = read("publications")
story = [
    line("Qi Chen","name"), line(profile["title"],"role"),
    line("Chicago, IL &nbsp; · &nbsp; "
         + anchor(profile["github"],"GitHub") + " &nbsp; · &nbsp; " + anchor(profile["linkedin"],"LinkedIn"), "meta", True),
    line(profile["intro"]),
    line("Research and Clinical Experience","section"),
]
for role,org,year,description in profile["timeline"]:
    story.extend([line(role,"entry"),line(f"{org} · {year}","meta"),line(description)])

story.append(line("Education","section"))
for degree,org,year in profile["education"]:
    story.extend([line(degree,"entry"),line(f"{org} · {year}","meta")])
    
story.append(line("Selected Technical Skills","section"))
for label,value in profile["skills"][:3]:
    story.append(line(f"<b>{escape(label)}</b> &nbsp; {escape(value)}",markup=True))

story.extend([PageBreak(),line("Selected Publications","section")])
for pub in papers:
    authors = ", ".join("<b>Qi Chen</b>" if name == "Qi Chen" else escape(name) for name in pub["authors"])
    doi = pub["doi"]
    publication = f"{escape(pub['venue'])} · {pub['year']} · {escape(pub['role'])}"
    if doi:
        publication += " · " + (anchor("https://doi.org/" + doi, doi) if pub.get("doi_link",True) else escape(doi))
    story.extend([line(pub["title"],"entry"),line(authors + "<br/>" + publication,"body",True)])
story.append(line("Selected Projects","section"))
for slug in ["chest-xray-classification","lung-cancer-radiomics","county-health-rankings"]:
    project = next(p for p in projects if p["id"] == slug)
    story.extend([line(project["title"],"entry"),line(project["summary"] + " " + project["finding"])])

def footer(canvas, doc):
    canvas.setStrokeColor(colors.HexColor("#d9e4e2"))
    canvas.line(54,44,558,44)
    canvas.setFont("Helvetica",8)
    canvas.setFillColor(GRAY)
    canvas.drawString(54,31,"QI CHEN  /  CURRICULUM VITAE")
    canvas.drawRightString(558,31,str(doc.page))

doc = SimpleDocTemplate(str(ROOT / "assets" / "qi-chen-cv.pdf"),
    pagesize=letter, topMargin=47,bottomMargin=59,leftMargin=54,rightMargin=54,
    title="Qi Chen | Curriculum Vitae", author="Qi Chen")
doc.build(story,onFirstPage=footer,onLaterPages=footer)
