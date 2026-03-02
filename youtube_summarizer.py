import json
import os
import re
import sys
import argparse
import requests
from dotenv import load_dotenv
from google import genai

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    print("Error: GEMINI_API_KEY가 .env 파일에 없습니다.")
    sys.exit(1)

client = genai.Client(api_key=GEMINI_API_KEY)

CHANNELS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "youtube-channels.md")

SUMMARY_PROMPT = """이 유튜브 영상을 분석하고 한국어로 요약해주세요.

다음 형식으로 작성해주세요:

## 영상 제목
(영상 제목)

## 핵심 요약
(3-5문장으로 영상의 핵심 내용 요약)

## 주요 포인트
- (핵심 포인트 1)
- (핵심 포인트 2)
- (핵심 포인트 3)
...

## 인사이트
(마케팅/비즈니스 관점에서 주목할 만한 인사이트 1-2개)
"""

def load_channels() -> list[dict]:
    """youtube-channels.md에서 채널 목록을 파싱하여 반환한다."""
    channels = []
    with open(CHANNELS_FILE, "r", encoding="utf-8") as f:
        content = f.read()

    pattern = re.compile(
        r"\|\s*(.+?)\s*\|\s*(https://www\.youtube\.com/@[\w.\-]+)\s*\|\s*(.+?)\s*\|"
    )
    for match in pattern.finditer(content):
        name = match.group(1).strip()
        url = match.group(2).strip()
        desc = match.group(3).strip()
        if name in ("채널명",):
            continue
        channels.append({"name": name, "url": url, "description": desc})

    return channels


def check_latest_videos(channel_url: str, max_videos: int = 3) -> list[dict]:
    """채널 /videos 페이지 HTML을 파싱하여 최신 영상 목록을 반환한다."""
    videos_url = channel_url.rstrip("/") + "/videos"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    }
    resp = requests.get(videos_url, headers=headers, timeout=15)
    resp.raise_for_status()
    html = resp.text

    # YouTube embeds video data in ytInitialData JSON
    match = re.search(r"var ytInitialData\s*=\s*({.*?});</script>", html)
    if not match:
        return []

    try:
        data = json.loads(match.group(1))
    except json.JSONDecodeError:
        return []

    videos = []
    # Navigate the nested YouTube data structure
    try:
        tabs = data["contents"]["twoColumnBrowseResultsRenderer"]["tabs"]
        videos_tab = None
        for tab in tabs:
            renderer = tab.get("tabRenderer", {})
            if renderer.get("title") == "Videos":
                videos_tab = renderer
                break
        if not videos_tab:
            return []

        items = (
            videos_tab["content"]["richGridRenderer"]["contents"]
        )
        for item in items[:max_videos]:
            video_renderer = (
                item.get("richItemRenderer", {})
                .get("content", {})
                .get("videoRenderer", {})
            )
            if not video_renderer:
                continue
            video_id = video_renderer.get("videoId", "")
            title = video_renderer.get("title", {}).get("runs", [{}])[0].get("text", "")
            published = video_renderer.get("publishedTimeText", {}).get("simpleText", "")
            if video_id:
                videos.append({
                    "title": title,
                    "url": f"https://www.youtube.com/watch?v={video_id}",
                    "uploaded": published,
                })
    except (KeyError, IndexError, TypeError):
        return []

    return videos


def summarize_video(youtube_url: str) -> str:
    """개별 유튜브 영상을 요약한다."""
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=[
            genai.types.Content(
                parts=[
                    genai.types.Part(text=SUMMARY_PROMPT),
                    genai.types.Part(
                        file_data=genai.types.FileData(file_uri=youtube_url)
                    ),
                ]
            )
        ],
    )
    return response.text


def main():
    parser = argparse.ArgumentParser(description="YouTube 채널 체크 & 영상 요약 도구")
    parser.add_argument(
        "--check",
        action="store_true",
        help="youtube-channels.md의 모든 채널에서 최신 영상 목록을 확인",
    )
    parser.add_argument(
        "--summarize",
        metavar="URL",
        nargs="+",
        help="유튜브 영상 URL을 요약 (여러 개 가능)",
    )

    args = parser.parse_args()

    if not args.check and not args.summarize:
        parser.print_help()
        sys.exit(1)

    if args.check:
        channels = load_channels()
        print(f"총 {len(channels)}개 채널을 확인합니다.\n")
        for ch in channels:
            print(f"### {ch['name']} ({ch['description']})")
            print(f"채널: {ch['url']}")
            try:
                videos = check_latest_videos(ch["url"])
                if videos:
                    for v in videos:
                        print(f"  - [{v['uploaded']}] {v['title']}")
                        print(f"    {v['url']}")
                else:
                    print("  (최신 영상을 찾지 못했습니다)")
            except Exception as e:
                print(f"  오류 발생: {e}")
            print()

    if args.summarize:
        for url in args.summarize:
            print(f"영상 분석 중: {url}\n")
            try:
                result = summarize_video(url)
                print(result)
            except Exception as e:
                print(f"오류 발생: {e}")
            print()


if __name__ == "__main__":
    main()
