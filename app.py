import os

import streamlit as st
from dotenv import load_dotenv
from youtube_transcript_api import YouTubeTranscriptApi

from kairos_ark import Agent
from kairos_ark.connectors import ArkAIConnector

load_dotenv()

PROMPT = (
    "You are a YouTube video summarizer. You will be taking the transcript text "
    "and summarizing the entire video and providing the important summary in points "
    "within 250 words. Please provide the summary of the text given here: "
)


def extract_video_id(youtube_url: str) -> str:
    if "v=" in youtube_url:
        return youtube_url.split("v=")[1].split("&")[0]
    if "youtu.be/" in youtube_url:
        return youtube_url.split("youtu.be/")[1].split("?")[0]
    return youtube_url


def fetch_transcript(video_id: str) -> str:
    if hasattr(YouTubeTranscriptApi, "get_transcript"):
        transcript_text = YouTubeTranscriptApi.get_transcript(video_id)
        return " ".join(entry["text"] for entry in transcript_text)

    transcript = YouTubeTranscriptApi().fetch(video_id)
    if hasattr(transcript, "to_raw_data"):
        return " ".join(entry["text"] for entry in transcript.to_raw_data())
    return " ".join(getattr(entry, "text", "") for entry in transcript)


def build_agent(context: dict) -> Agent:
    agent = Agent(seed=42)

    def extract_node() -> dict:
        video_id = extract_video_id(context["youtube_url"])
        context["video_id"] = video_id
        context["transcript"] = fetch_transcript(video_id)
        print(f"Transcript fetched: {context['transcript'][:100]}...")
        return context

    def summarize_node() -> dict:
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            context["error"] = (
                "Missing GEMINI_API_KEY or GOOGLE_API_KEY. "
                "Set one of these environment variables to use Gemini."
            )
            return context

        model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-lite")
        connector = ArkAIConnector(model_name=model_name, api_key=api_key)
        context["summary"] = connector.generate(PROMPT + context["transcript"])
        return context

    def finalize_node() -> dict:
        summary = context.get("summary", "").strip()
        if summary:
            context["summary"] = summary
        return context

    agent.add_node("extract_transcript", extract_node)
    agent.add_node("summarize", summarize_node)
    agent.add_node("finalize", finalize_node)
    agent.connect("extract_transcript", "summarize")
    agent.connect("summarize", "finalize")
    return agent


def main() -> None:
    st.title("YouTube Transcript to Notes (Kairos ARK)")
    youtube_link = st.text_input(
        "Enter YouTube Video Link:",
        placeholder="https://www.youtube.com/watch?v=-Tgc_9uYJLI",
    )

    if youtube_link:
        video_id = extract_video_id(youtube_link)
        if video_id:
            st.image(
                f"https://img.youtube.com/vi/{video_id}/0.jpg",
                use_column_width=True,
            )

    if st.button("Get Detailed Notes"):
        if not youtube_link:
            st.error("Please enter a YouTube video link.")
            return

        video_id = extract_video_id(youtube_link)
        if not video_id:
            st.error("Invalid YouTube video link.")
            return

        context = {"youtube_url": youtube_link}
        try:
            agent = build_agent(context)
            agent.execute("extract_transcript")
        except Exception as exc:
            context["error"] = f"Failed to run agent: {exc}"

        if context.get("error"):
            st.error(context["error"])
        elif context.get("summary"):
            st.markdown("## Detailed Notes:")
            st.write(context["summary"])
        else:
            st.warning("No summary generated. Check the video link and API key.")


if __name__ == "__main__":
    main()
