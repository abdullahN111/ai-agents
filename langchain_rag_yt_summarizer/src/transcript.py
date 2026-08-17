from youtube_transcript_api import (
    YouTubeTranscriptApi,
    TranscriptsDisabled,
)

from src.utils import extract_video_id


def get_transcript(url: str) -> str:
    """
    Download transcript from YouTube.
    """

    video_id = extract_video_id(url)

    yt = YouTubeTranscriptApi()

    try:
        transcript_list = yt.fetch(
            video_id=video_id,
            languages=["en"],
        )

    except TranscriptsDisabled:
        raise Exception("This video has no transcript.")

    transcript = " ".join(
        chunk.text
        for chunk in transcript_list
    )

    return transcript