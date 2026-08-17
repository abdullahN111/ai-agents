from urllib.parse import urlparse, parse_qs


def extract_video_id(url: str) -> str:
    """
    Extract the YouTube video ID from a YouTube URL.
    """

    parsed_url = urlparse(url)

    # Example:
    # https://www.youtube.com/watch?v=eBN0lCTMfLw
    if parsed_url.hostname in (
        "www.youtube.com",
        "youtube.com",
    ):
        return parse_qs(parsed_url.query)["v"][0]

    # Example:
    # https://youtu.be/eBN0lCTMfLw
    elif parsed_url.hostname == "youtu.be":
        return parsed_url.path[1:]

    raise ValueError("Invalid YouTube URL")