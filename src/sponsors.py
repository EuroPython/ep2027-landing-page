"""Conference sponsors, loaded from content/sponsors/<slug>/index.md."""

import re
import shutil
from pathlib import Path

import markdown
import yaml
from pydantic import BaseModel, Field

TIERS = (
    "Keystone",
    "Diamond",
    "Platinum",
    "Platinum X",
    "Gold",
    "Silver",
    "Startups",
    "Bronze",
    "Patron",
    "Special Event",
    "Financial Aid",
    "Supporters",
)

_SOCIAL_LABELS = {
    "linkedin": "LinkedIn",
    "twitter": "X / Twitter",
    "github": "GitHub",
    "youtube": "YouTube",
}
_BARE_URL = re.compile(r"(?<![(<\"'=])(https?://[^\s<>)\"']+?)(?=[.,;:!?]?(?:\s|$))")
_HEADING = re.compile(r"^(#{1,5}) ", re.MULTILINE)


class Sponsor(BaseModel):
    slug: str
    name: str = Field(min_length=1)
    url: str = Field(pattern=r"^https?://")
    tier: str
    logo: str
    logo_path: Path
    logo_padding: str | None = None
    meta: str = ""
    description: str | None = None
    socials: dict[str, str] = Field(default_factory=dict)
    body_html: str = ""
    display: str | None = None
    display_path: Path | None = None
    has_page: bool = Field(default=False, alias="page")


def load_sponsors(root: Path) -> dict[str, list[Sponsor]]:
    """Load sponsors from <root>/<slug>/index.md, grouped in tier order."""
    if not root.is_dir():
        return {}
    sponsors = [_load_sponsor(p) for p in sorted(root.glob("*/index.md"))]
    by_tier: dict[str, list[Sponsor]] = {}
    for tier in TIERS:
        if matched := [s for s in sponsors if s.tier == tier]:
            by_tier[tier] = matched
    return by_tier


def copy_sponsor_assets(tiers: dict[str, list[Sponsor]], out: Path) -> None:
    """Copy sponsor logos and display banners into out/img/sponsors/."""
    if not tiers:
        return
    dest = out / "img" / "sponsors"
    dest.mkdir(parents=True, exist_ok=True)
    for sponsors in tiers.values():
        for s in sponsors:
            shutil.copy2(s.logo_path, dest / Path(s.logo).name)
            if s.has_page and s.display and s.display_path:
                shutil.copy2(s.display_path, dest / Path(s.display).name)


def _load_sponsor(index_md: Path) -> Sponsor:
    text = index_md.read_text()
    parts = text.split("---", 2)
    if not text.startswith("---") or len(parts) < 3:
        raise ValueError(f"Missing YAML frontmatter in {index_md}")
    data = yaml.safe_load(parts[1])
    if not isinstance(data, dict):
        raise ValueError(f"Frontmatter in {index_md} must be a mapping")
    folder = index_md.parent
    slug = folder.name
    logo = _find_image(folder, (slug, "logo"))
    if not logo:
        raise FileNotFoundError(f"No logo found for sponsor {slug!r} in {folder}")
    display = _find_image(folder, ("display",))
    raw_socials = data.get("socials") or {}
    socials = {
        _SOCIAL_LABELS.get(k, k.title()): v.strip() for k, v in raw_socials.items() if isinstance(v, str) and v.strip()
    }
    meta = " · ".join(v for k in ("industry", "location") if isinstance(v := data.get(k), str) and v.strip())
    body = parts[2].strip()
    sponsor = Sponsor.model_validate(
        {
            **data,
            "slug": slug,
            "logo": f"img/sponsors/{slug}{logo.suffix}",
            "logo_path": logo,
            "meta": meta,
            "socials": socials,
            "body_html": _render_markdown(body) if body else "",
            "display": f"img/sponsors/{slug}-display{display.suffix}" if display else None,
            "display_path": display,
        }
    )
    if sponsor.tier not in TIERS:
        raise ValueError(f"Unknown sponsor tier {sponsor.tier!r} in {index_md}")
    return sponsor


def _find_image(folder: Path, stems: tuple[str, ...]) -> Path | None:
    for stem in stems:
        for ext in (".svg", ".png", ".jpg", ".jpeg", ".webp"):
            if (path := folder / f"{stem}{ext}").is_file():
                return path
    return None


def _render_markdown(body: str) -> str:
    # Shift headings down one level so the sponsor card owns the page's single <h1>.
    shifted = _HEADING.sub(r"#\1 ", body)
    linked = _BARE_URL.sub(r"<\1>", shifted)
    return markdown.markdown(linked)
