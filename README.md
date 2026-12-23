# YouTube Video and Comment Collector

A Python-based crawler that collects YouTube video metadata, comments, and replies using the YouTube Data API v3. It was used to collect data from news channels for research on moralized content and moralization.

## Key Features

- Video metadata collection from channel upload playlists
- Exact channel lookup by handle or channel ID
- Collection of public top-level comments and paginated replies
- Resumable page-level checkpoints and duplicate prevention
- Quota-aware error handling and local CSV export
- API credentials supplied through environment variables or concealed input

## Data Coverage

| Data | Fields |
|---|---|
| Video metadata | Video ID, channel ID, publication date, title, description, thumbnail URL, comment count |
| Comments and replies | Comment ID, video ID, parent comment ID, text, publication date, like count |
| Collection status | Retrieval timestamp, page checkpoint, completion or unavailability status |

The target channels and video ranges are configurable. Commenter display names and channel IDs are omitted from the collected records.

## Collection Pipeline

Channel Lookup → Video Metadata Collection → Comment & Reply Collection → Checkpoint Validation → CSV Export

## Tech Stack

Python, Requests, Pandas, SQLite, Jupyter Notebook, YouTube Data API v3

## Installation & Usage

```bash
pip install -r requirements.txt
jupyter notebook
```

1. Enable YouTube Data API v3 in your Google Cloud project and create a restricted API key.
2. Open `Youtube_video_info_scraper.ipynb`, specify the desired channels, and enable collection.
3. Open `Youtube_comment_scraper.ipynb`, specify the video range, and enable collection.
4. Enter the API key using the concealed input prompt or set the `YOUTUBE_API_KEY` environment variable. Rerun the same notebook to resume incomplete collection.

SQLite checkpoints and CSV exports are stored under `data/`. For a fresh collection, use a new data directory. Run `python -m unittest discover` to execute the offline tests.

## Data & Copyright

This repository provides research code. The YouTube Data API is the original data source. Research datasets, API credentials, and stored user comments are excluded. Collected text can contain personal information, so handle it securely and use it only for an authorized purpose. Follow the YouTube API Services Developer Policies, including the applicable data retention, refresh, and deletion requirements.

- [YouTube Data API documentation](https://developers.google.com/youtube/v3)
- [YouTube API Services Developer Policies](https://developers.google.com/youtube/terms/developer-policies)
- [YouTube Terms of Service](https://www.youtube.com/t/terms)

## License

To be determined.

---

# 유튜브 영상·댓글 수집기

YouTube Data API v3를 이용해 유튜브 영상 정보, 댓글 및 대댓글을 수집하는 Python 기반 크롤러입니다. 도덕화된 콘텐츠와 도덕화 연구를 위해 뉴스 채널의 데이터를 수집하는 데 사용했습니다.

## 주요 기능

- 채널 업로드 재생목록 기반 영상 정보 수집
- 채널 핸들 또는 채널 ID를 이용한 정확한 채널 조회
- 공개 댓글 및 페이지네이션 기반 대댓글 수집
- 페이지 단위 체크포인트 및 중복 방지
- API 할당량 오류 처리 및 로컬 CSV 저장
- 환경 변수 또는 비공개 입력을 통한 API 인증정보 관리

## 데이터 범위

| 데이터 | 수집 항목 |
|---|---|
| 영상 정보 | 영상 ID, 채널 ID, 게시일, 제목, 설명, 썸네일 URL, 댓글 수 |
| 댓글 및 대댓글 | 댓글 ID, 영상 ID, 상위 댓글 ID, 내용, 게시일, 좋아요 수 |
| 수집 상태 | 수집 시각, 페이지 체크포인트, 완료 또는 접근 불가 상태 |

수집 대상 채널과 영상 범위를 설정할 수 있습니다. 댓글 작성자의 표시 이름과 채널 ID는 수집 데이터에서 제외됩니다.

## 수집 과정

채널 조회 → 영상 정보 수집 → 댓글 및 대댓글 수집 → 체크포인트 검증 → CSV 저장

## 사용 기술

Python, Requests, Pandas, SQLite, Jupyter Notebook, YouTube Data API v3

## 설치 및 실행

```bash
pip install -r requirements.txt
jupyter notebook
```

1. Google Cloud 프로젝트에서 YouTube Data API v3를 활성화하고 사용 제한이 설정된 API 키를 발급받습니다.
2. `Youtube_video_info_scraper.ipynb`에서 대상 채널을 설정한 뒤 수집을 활성화합니다.
3. `Youtube_comment_scraper.ipynb`에서 대상 영상 범위를 설정한 뒤 수집을 활성화합니다.
4. 비공개 입력 창을 통해 API 키를 입력하거나 `YOUTUBE_API_KEY` 환경 변수를 설정합니다. 중단 시 같은 노트북을 재실행하면 수집을 이어갈 수 있습니다.

SQLite 체크포인트와 CSV 결과는 `data/`에 저장됩니다. 새롭게 수집하려면 별도의 데이터 폴더를 사용합니다. `python -m unittest discover`로 오프라인 테스트를 실행할 수 있습니다.

## 데이터 및 저작권

본 저장소는 연구용 코드를 제공합니다. 원본 데이터 출처는 YouTube Data API이며, 연구 데이터, API 인증정보 및 댓글 원문은 포함하지 않습니다. 수집한 텍스트에 개인정보가 포함될 수 있으므로 안전하게 관리하고 허용된 목적으로 이용해야 합니다. 데이터 보관, 갱신 및 삭제에 관한 YouTube API Services 개발자 정책을 준수해야 합니다.

- [YouTube Data API 문서](https://developers.google.com/youtube/v3)
- [YouTube API Services 개발자 정책](https://developers.google.com/youtube/terms/developer-policies)
- [YouTube 서비스 약관](https://www.youtube.com/t/terms)

## 라이선스

추후 결정.
