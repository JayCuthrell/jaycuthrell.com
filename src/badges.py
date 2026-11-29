from pathlib import Path
import html
import json
import urllib.error
import urllib.request

# Setup paths relative to this script's location
src_dir = Path(__file__).parent
project_root = src_dir.parent
badges_page_path = project_root / '_pages' / 'badges.md'

REQUEST_TIMEOUT_SECONDS = 15


def fetch_credly_data(username: str) -> list:
    """Fetches badge and skill data from the public Credly user JSON endpoint."""
    url = f"https://www.credly.com/users/{username}/badges.json"
    req = urllib.request.Request(
        url,
        headers={'User-Agent': 'Mozilla/5.0 (compatible; JayCuthrellSiteBot/1.0)'}
    )
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            data = json.loads(response.read().decode('utf-8'))
        return data.get('data', [])
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"Warning: Failed to fetch Credly data from {url}: {exc}")
        return []


def generate_unified_badges_page(badges: list) -> None:
    """Generates a single _pages/badges.md file containing both badges and skills."""
    badge_list = []
    unique_skills = set()

    for item in badges:
        template = item.get('badge_template', {})
        badge_name = template.get('name', 'Badge').strip()
        image_url = template.get('image', {}).get('url', '').strip()
        badge_id = str(item.get('id', '')).strip()
        badge_url = f"https://www.credly.com/badges/{badge_id}" if badge_id else ""

        # Build escaped badge image link
        if image_url and badge_url:
            safe_badge_url = html.escape(badge_url, quote=True)
            safe_image_url = html.escape(image_url, quote=True)
            safe_badge_name = html.escape(badge_name, quote=True)
            badge_list.append(
                f'<a href="{safe_badge_url}" target="_blank" rel="noopener noreferrer" title="{safe_badge_name}">'
                f'<img src="{safe_image_url}" alt="{safe_badge_name}" width="140" style="margin: 10px; display: inline-block;" />'
                f'</a>'
            )

        # Extract skills tied to this badge
        skills = template.get('skills', [])
        for skill in skills:
            skill_name = skill.get('name', '').strip()
            if skill_name:
                unique_skills.add(skill_name)

    sorted_skills = sorted(unique_skills)

    # Build Front Matter
    front_matter = (
        "---\n"
        "layout: post\n"
        "title: \"Certifications & Skills\"\n"
        "permalink: /badges/\n"
        "author_profile: true\n"
        "---\n\n"
    )

    # Assemble Markdown Content wrapped in {% raw %} to prevent Liquid parsing issues
    badges_section = (
        "## Verified Certifications & Badges\n\n"
        '<div style="text-align: center;">\n' + "\n".join(badge_list) + "\n</div>\n\n"
    )

    skills_lines = [f"* **{html.escape(skill)}**" for skill in sorted_skills]
    skills_section = (
        "## Verified Skills Wallet\n\n"
        "These skills have been independently verified and backed by my earned Credly certifications above.\n\n"
        + "\n".join(skills_lines) + "\n"
    )

    full_content = (
        f"{front_matter}"
        "{% raw %}\n"
        f"{badges_section}---\n\n{skills_section}"
        "{% endraw %}\n"
    )
    badges_page_path.write_text(full_content, encoding="utf-8")
    print(f"Successfully updated badges.md with {len(badge_list)} badges and {len(sorted_skills)} verified skills.")


if __name__ == "__main__":
    username = "jaycuthrell"
    print(f"Fetching Credly data for {username}...")
    badge_data = fetch_credly_data(username)

    if badge_data:
        generate_unified_badges_page(badge_data)
    else:
        print("No badge data found or error fetching data; leaving existing badges.md intact.")
