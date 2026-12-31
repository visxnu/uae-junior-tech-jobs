"""Turn the short notes in data/ads.csv into values that can be counted."""
import re

# Skill name -> what it looks like in the notes. Word boundaries matter: "Java" must not
# match "JavaScript".
PATTERNS = {
    "Python": r"\bpython\b",
    "SQL": r"\bsql\b|\bpostgresql\b|\bqueries\b",
    "JavaScript or TypeScript": r"\bjavascript\b|\btypescript\b",
    "React": r"\breact\b",
    "Node.js": r"\bnode\b|\bexpress\b|\bnestjs\b",
    "Java": r"\bjava\b",
    "Go": r"\bgo\b",
    "HTML and CSS": r"\bhtml\b|\bcss\b",
    "APIs": r"\bapis?\b|\brest\b",
    "Git": r"\bgit\b|\bgithub\b|\bgitlab\b",
    "Cloud and DevOps": r"\bcloud\b|\bazure\b|\bdocker\b|\bkubernetes\b|\bjenkins\b|\bci/cd\b",
    "Linux": r"\blinux\b|\bcommand line\b",
    "Testing": r"\bplaywright\b|\btesting\b",
    "Excel": r"\bexcel\b|\bpower query\b",
    "Power BI and dashboards": r"\bpower bi\b|(?<!monitoring )\bdashboards\b|\bvisualisation\b",
    "Data pipelines": r"\bdata pipelines\b",
    "Machine learning": r"\bmachine learning\b|\btensorflow\b|\bpytorch\b|\bpredictive models\b",
    "AI agents and LLMs": r"\bai (apps and )?agents\b|\bllms?\b|\bgenerative ai\b|\bai models\b|\bopenai\b",
    "Automation": r"\b(ai|workflow) automation\b|\bn8n\b|\bworkflow tools\b|^automation\b",
    "Windows and Office 365": r"\bwindows\b|\boffice 365\b",
    "Active Directory": r"\bactive directory\b",
    "Networking": r"\bnetwork(ing)?\b",
}


def find_skills(notes):
    """The skills named in one ad's notes. Each skill counts once per ad."""
    parts = [part.strip().lower() for part in notes.split(";")]
    return [skill for skill, pattern in PATTERNS.items()
            if any(re.search(pattern, part) for part in parts)]


def minimum_years(text):
    """The fewest years an ad accepts, or None when it does not say."""
    text = text.lower()
    if match := re.search(r"(\d+)(?: to \d+)? years?\b", text):
        return int(match.group(1))
    if re.search(r"entry level|recent graduate|internship accepted", text):
        return 0
    return None
