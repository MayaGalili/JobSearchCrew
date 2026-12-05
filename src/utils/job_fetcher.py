import re
import requests
from bs4 import BeautifulSoup

def fetch_job_description(job_input: str, fallback_to_cli: bool = True) -> str:
    """
    If job_input is a URL, fetch and clean the page text deterministically.
    Falls back to terminal input in CLI mode, or raises a clear ValueError in
    non-CLI mode.
    """
    cleaned_input = job_input.strip()
    if not cleaned_input.startswith(("http://", "https://")):
        return cleaned_input

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
    }

    try:
        response = requests.get(cleaned_input, headers=headers, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        # Remove non-content elements
        for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
            tag.decompose()

        text = soup.get_text(separator="\n")
        # Collapse excessive blank lines
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        clean_text = "\n".join(lines)

        # Basic check: if too short or blocked by login wall
        if len(clean_text) < 250 or "Sign in" in clean_text[:300]:
            raise ValueError("Page content looks blocked or behind a login wall.")

        print(f"✅ Fetched {len(clean_text)} chars from URL.")
        return clean_text[:6000]

    except Exception as e:
        message = (
            "Could not scrape URL automatically. "
            "Please paste the full job description text directly."
        )
        if not fallback_to_cli:
            raise ValueError(message) from e

        print(f"⚠️ Could not scrape URL automatically ({e}).")
        print("Paste the job description text below (type 'END' on a new line when done):")
        pasted_lines = []
        while True:
            line = input()
            if line.strip() == "END":
                break
            pasted_lines.append(line)
        return "\n".join(pasted_lines).strip()