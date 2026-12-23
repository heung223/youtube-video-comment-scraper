# YouTube Video and Comment Scraper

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

## How It Works

The collector uses each channel's automatically generated **uploads playlist**, whose ID is returned by `channels.list` as `contentDetails.relatedPlaylists.uploads`. It retrieves video IDs through `playlistItems.list`, following `nextPageToken` in batches of up to 50 items. It then requests video metadata through `videos.list` and collects comments and replies for the selected videos.

In the original research workflow, this uploads-playlist approach was used to collect metadata for up to the **20,000 most recent videos per news channel**. This describes the collection scope reported for that workflow. Availability depends on the items returned by YouTube, and the current API documentation does not guarantee a fixed 20,000-video limit.

The published notebook defaults to `MAX_PAGES_PER_CHANNEL = 50`, allowing up to **2,500 playlist entries per channel per run**. Setting it to `400` allows up to 20,000 entries in a fresh run. Actual saved records may be fewer when videos are unavailable. Each rerun resumes from the saved checkpoint, so this setting limits pages processed per run rather than the total number of stored videos.

- [Uploads-playlist workflow](https://developers.google.com/youtube/v3/guides/implementation/videos#videos-uploaded-by-a-channel)
- [Playlist pagination](https://developers.google.com/youtube/v3/docs/playlistItems/list)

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

## 작동 원리

각 채널에 자동으로 생성되는 **업로드 재생목록(uploads playlist)**을 이용합니다. `channels.list`의 `contentDetails.relatedPlaylists.uploads`에서 재생목록 ID를 확인하고, `playlistItems.list`로 영상 ID를 최대 50개씩 조회합니다. `nextPageToken`을 따라 다음 페이지를 조회한 뒤, `videos.list`로 영상 정보를 가져오고 선택한 영상의 댓글과 대댓글을 수집합니다.

원래 연구에서는 이 업로드 재생목록을 활용해 **뉴스 채널별 최신 최대 20,000개 영상의 정보**를 수집하는 방식을 사용했습니다. 이는 당시 연구의 수집 범위에 관한 설명입니다. 실제 조회 범위는 YouTube가 반환하는 항목에 따라 달라지며, 현재 API 문서에서 고정된 20,000개 제한을 보장하지는 않습니다.

공개 노트북의 기본값은 `MAX_PAGES_PER_CHANNEL = 50`으로, **한 번 실행할 때 채널별 재생목록 항목을 최대 2,500개** 처리합니다. 새로 수집할 때 값을 `400`으로 설정하면 최대 20,000개 항목을 조회할 수 있습니다. 접근할 수 없는 영상이 있으면 실제 저장 건수는 줄어들 수 있습니다. 재실행하면 저장된 체크포인트에서 이어가므로, 이 설정은 누적 영상 수가 아닌 실행당 처리 페이지 수를 제한합니다.

- [업로드 재생목록을 이용한 수집 방식](https://developers.google.com/youtube/v3/guides/implementation/videos#videos-uploaded-by-a-channel)
- [재생목록 페이지 조회](https://developers.google.com/youtube/v3/docs/playlistItems/list)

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
