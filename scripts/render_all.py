"""Render public artwork, including the first-run state before live activity is available."""
from pathlib import Path
from common import ROOT, load
import render_header_svg, render_globe_svg, render_info_card, render_tech_sphere_svg
import render_heatmap_svg, render_skyline_svg, render_activity
from config import USERNAME

if __name__ == '__main__':
    data = load("contributions.json")
    if data and data['username'] != USERNAME:
        raise ValueError("Run fetch_github.py for the configured user first.")
    for mod in (render_header_svg,render_info_card,render_globe_svg,render_tech_sphere_svg):
        mod.main()
    if data:
        render_skyline_svg.main()
        render_heatmap_svg.main()
        render_activity.live(data,load("profile.json"))
        # Reveal the full activity section once all graphics have been built.
        path = Path(ROOT) / "README.md"
        text = path.read_text(encoding="utf-8")
        if "<!-- FIRST-RUN -->" in text:
            start, rest = text.split("<!-- FIRST-RUN -->", 1)
            block, end = rest.split("<!-- END-FIRST-RUN -->", 1)
            art = block.split("<!-- ARTWORK", 1)[1].split("ARTWORK -->",1)[0]
            path.write_text(start + art.strip() + end, encoding="utf-8")
    else:
        render_activity.pending()
