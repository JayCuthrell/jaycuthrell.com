from pathlib import Path
import html
import re
import feedparser

# Setup paths relative to this script's location
src_dir = Path(__file__).parent
project_root = src_dir.parent
podcast_page_path = project_root / '_pages' / 'podcast.md'


def fetch_podcast_episodes(rss_url: str) -> list:
    """Fetches episodes from the podcast RSS feed with diagnostic logging."""
    feed = feedparser.parse(rss_url)
    status = getattr(feed, "status", "unknown")
    if feed.bozo:
        print(f"Warning: Feed parser flagged an issue for {rss_url} (HTTP {status}): {feed.bozo_exception}")
    entries = feed.entries or []
    print(f"Fetched {len(entries)} podcast episodes from {rss_url} (HTTP {status})")
    return entries


def get_video_id(video_url: str) -> str | None:
    """Extracts a sanitized YouTube video ID from watch?v= or youtu.be/ URLs."""
    match = re.search(r"(?:v=|youtu\.be/)([A-Za-z0-9_-]{6,20})", video_url)
    if match:
        return match.group(1)
    return None


if __name__ == "__main__":
    podcast_feed_url = "https://fudge.org/podcast.xml"
    episodes = fetch_podcast_episodes(podcast_feed_url)

    if not episodes:
        raise ValueError(
            f"Zero podcast episodes were fetched from {podcast_feed_url}; "
            "aborting write to keep existing podcast.md intact."
        )

    # Define Jekyll Front Matter to ensure it maps to /podcast/
    front_matter = (
        "---\n"
        "layout: post\n"
        "title: \"Podcast\"\n"
        "permalink: /podcast/\n"
        "author_profile: true\n"
        "---\n\n"
        "## Recent Episodes\n\n"
    )

    # Build markdown list items from entries
    episode_list = []
    for episode in episodes:
        title = html.escape(episode.get('title', 'Unknown Episode').strip())
        link = episode.get('link', '').strip()
        description = episode.get('description', '').strip()

        # Extract the MP3 audio URL from the feed's enclosure tag
        audio_url = ""
        if 'enclosures' in episode and len(episode.enclosures) > 0:
            audio_url = episode.enclosures[0].get('href', '').strip()

        # Extract YouTube ID from the link tag
        video_id = get_video_id(link)

        # Build the HTML/Markdown output for the episode
        episode_html = f"### {title}\n\n"

        # Add an HTML5 Audio Player if the MP3 exists
        if audio_url:
            safe_audio_url = html.escape(audio_url, quote=True)
            episode_html += (
                f'<audio controls style="width: 100%; margin-bottom: 15px;">\n'
                f'  <source src="{safe_audio_url}" type="audio/mpeg">\n'
                f'  Your browser does not support the audio element.\n'
                f'</audio>\n\n'
            )

        # Add the YouTube embed if the video ID exists
        if video_id:
            safe_video_id = html.escape(video_id, quote=True)
            episode_html += (
                f'<div style="position: relative; padding-bottom: 56.25%; height: 0; overflow: hidden; max-width: 100%; height: auto; margin-bottom: 15px;">\n'
                f'  <iframe src="https://www.youtube.com/embed/{safe_video_id}" frameborder="0" allowfullscreen style="position: absolute; top: 0; left: 0; width: 100%; height: 100%;"></iframe>\n'
                f'</div>\n\n'
            )

        # Add the episode description
        if description:
            episode_html += f"{description}\n\n"

        episode_list.append(episode_html.strip())

    # Wrap dynamic body in {% raw %} so Liquid ignores any {{ or {% in titles/descriptions
    episodes_joined = "\n\n<hr>\n\n".join(episode_list)
    markdown_content = (
        f"{front_matter}"
        "{% raw %}\n"
        f"{episodes_joined}\n"
        "{% endraw %}\n"
    )

    podcast_page_path.write_text(markdown_content, encoding="utf-8")
    print(f"Successfully updated podcast.md with {len(episode_list)} episodes.")
