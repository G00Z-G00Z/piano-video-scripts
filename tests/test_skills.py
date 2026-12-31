"""The skills: sources in skills/, installed copies in .claude/skills/."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = sorted(path.parent.name for path in ROOT.glob("skills/*/SKILL.md"))


def test_every_skill_is_installed_and_up_to_date():
    assert SKILLS == sorted(json.loads((ROOT / "skills-lock.json").read_text())["skills"])
    for name in SKILLS:
        source = (ROOT / "skills" / name / "SKILL.md").read_text()
        assert source.startswith(f"---\nname: {name}\ndescription: "), name
        installed = ROOT / ".claude" / "skills" / name / "SKILL.md"
        assert installed.read_text() == source, f"reinstall: npx skills add ./skills -a claude-code -y ({name})"


def test_links_to_files_and_skills_exist():
    for name in SKILLS:
        text = (ROOT / "skills" / name / "SKILL.md").read_text()
        # relative links are written from the installed copy, three folders down
        for target in re.findall(r"\]\((\.\./[^)#]+)", text):
            assert (ROOT / ".claude" / "skills" / name / target).resolve().exists(), (name, target)
        for other in re.findall(r"`([a-z]+-[a-z]+)`", text):
            assert other in SKILLS or other in ("piano-video", "piano-videos", "piano-scripts"), (name, other)
