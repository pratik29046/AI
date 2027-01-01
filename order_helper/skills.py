"""Skills: written procedures that Claude loads only when it needs them."""
from pathlib import Path

SKILLS_FOLDER = Path(__file__).resolve().parent.parent / ".claude" / "skills"


def _read(path: Path) -> tuple[dict, str]:
    """Split a SKILL.md file into its details and its steps."""
    _, details, steps = path.read_text(encoding="utf-8").split("---", 2)
    pairs = (line.split(":", 1) for line in details.strip().splitlines())
    return {key.strip(): value.strip() for key, value in pairs}, steps.strip()


# The app uses only these. The other skills in the folder are for Claude Code.
REPLY_SKILLS = ("order-reply", "complaint-reply")

SKILLS = {}
for name in REPLY_SKILLS:
    info, steps = _read(SKILLS_FOLDER / name / "SKILL.md")
    SKILLS[info["name"]] = {"description": info["description"], "steps": steps}


def list_skills() -> str:
    """Names and descriptions only. Claude sees these from the start."""
    return "\n".join(f"- {n}: {s['description']}" for n, s in SKILLS.items())


def load_skill(name: str) -> dict:
    """The full steps. Claude asks for these when it needs them."""
    if name not in SKILLS:
        return {"error": f"Unknown skill: {name}"}
    return {"steps": SKILLS[name]["steps"]}
