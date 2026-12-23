# YouTube Video and Comment Scraper

Python code for collecting YouTube video information, comments, and replies through the YouTube Data API v3. I used it to collect news-channel data for research on moralized content and moralization.

## What It Does

- Collects video information from each channel's uploads playlist
- Finds channels by handle or channel ID
- Collects public comments and follows additional pages to retrieve replies
- Saves progress after each page and avoids duplicate records
- Reports API quota errors and exports results to CSV
- Reads the API key from an environment variable or a hidden input prompt

## Data Coverage

| Data | Fields |
|---|---|
| Video metadata | Video ID, channel ID, publication date, title, description, thumbnail URL, comment count |
| Comments and replies | Comment ID, video ID, parent comment ID, text, publication date, like count |
| Collection status | Retrieval timestamp, page checkpoint, completion or unavailability status |

You can choose the channels and videos to collect. The saved comment records do not include commenters' display names or channel IDs.

## How It Works

YouTube automatically creates an **uploads playlist** for each channel. The code gets this playlist's ID from `contentDetails.relatedPlaylists.uploads` in the `channels.list` response, then uses `playlistItems.list` to read video IDs in batches of up to 50. It follows `nextPageToken` to the next page and uses `videos.list` to fetch information about the videos. Those video IDs are then used to collect comments and replies.

For the original research, I used this uploads playlist to collect information on up to the **20,000 most recent videos from each news channel**. The number available depends on what YouTube returns. The current API documentation does not specify a guaranteed 20,000-video limit.

The notebook is currently set to `MAX_PAGES_PER_CHANNEL = 50`, or up to **2,500 playlist entries per channel in one run**. Set it to `400` to request up to 20,000 entries when starting a new collection. Unavailable videos can reduce the number saved. Rerunning the notebook continues from the last saved page, so this setting controls how much each run collects.

- [Uploads-playlist workflow](https://developers.google.com/youtube/v3/guides/implementation/videos#videos-uploaded-by-a-channel)
- [Playlist pagination](https://developers.google.com/youtube/v3/docs/playlistItems/list)

## Collection Steps

Channel Lookup → Video Metadata Collection → Comment & Reply Collection → Checkpoint Validation → CSV Export

## Built With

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

The code uses the YouTube Data API. Research datasets, API keys, and collected comments are not included in this repository. Comments may contain personal information and need to be stored and used with care. Anyone using the code should follow the YouTube API Services Developer Policies, including the rules for storing, refreshing, and deleting data.

- [YouTube Data API documentation](https://developers.google.com/youtube/v3)
- [YouTube API Services Developer Policies](https://developers.google.com/youtube/terms/developer-policies)
- [YouTube Terms of Service](https://www.youtube.com/t/terms)

## License

To be determined.

---

# 유튜브 영상·댓글 수집기

YouTube Data API v3로 영상 정보와 댓글, 대댓글을 수집하는 Python 코드입니다. 도덕화된 콘텐츠와 도덕화에 관한 연구를 하면서 뉴스 채널의 데이터를 모으는 데 사용했습니다.

## 주요 기능

- 채널의 업로드 재생목록에서 영상 정보 수집
- 핸들 또는 채널 ID로 수집할 채널 조회
- 공개 댓글 수집 및 다음 페이지를 따라 대댓글 조회
- 페이지마다 진행 상황 저장 및 중복 기록 방지
- API 할당량 오류 확인 및 CSV 저장
- 환경 변수나 화면에 표시되지 않는 입력 창으로 API 키 입력

## 데이터 범위

| 데이터 | 수집 항목 |
|---|---|
| 영상 정보 | 영상 ID, 채널 ID, 게시일, 제목, 설명, 썸네일 URL, 댓글 수 |
| 댓글 및 대댓글 | 댓글 ID, 영상 ID, 상위 댓글 ID, 내용, 게시일, 좋아요 수 |
| 수집 상태 | 수집 시각, 페이지 체크포인트, 완료 또는 접근 불가 상태 |

수집할 채널과 영상 범위를 직접 정할 수 있습니다. 댓글 작성자의 표시 이름과 채널 ID는 저장하지 않습니다.

## 작동 원리

YouTube는 채널마다 **업로드 재생목록(uploads playlist)**을 자동으로 만듭니다. 코드는 `channels.list` 응답의 `contentDetails.relatedPlaylists.uploads`에서 이 재생목록의 ID를 찾고, `playlistItems.list`로 영상 ID를 최대 50개씩 가져옵니다. `nextPageToken`으로 다음 페이지를 조회하면서 목록을 모은 뒤, `videos.list`로 영상 정보를 가져옵니다. 이렇게 모은 영상 ID로 댓글과 대댓글도 수집합니다.

연구 당시에는 이 목록을 이용해 **뉴스 채널마다 최신 최대 20,000개 영상의 정보**를 모았습니다. 실제로 가져올 수 있는 수는 YouTube가 반환하는 목록에 따라 달라집니다. 현재 API 문서에는 20,000개가 고정된 제한으로 명시되어 있지 않습니다.

현재 노트북의 기본 설정은 `MAX_PAGES_PER_CHANNEL = 50`입니다. **한 번 실행할 때 채널마다 최대 2,500개 항목**을 조회하며, 새로 수집할 때 값을 `400`으로 바꾸면 최대 20,000개 항목을 조회합니다. 접근할 수 없는 영상은 저장되지 않을 수 있습니다. 다시 실행하면 마지막으로 저장한 페이지부터 이어서 수집하므로, 이 값은 한 번 실행할 때 가져올 분량을 정합니다.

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

YouTube Data API를 사용하며, 저장소에는 연구 데이터와 API 키, 수집한 댓글 원문을 올리지 않았습니다. 댓글에는 개인정보가 들어 있을 수 있으므로 보관과 이용에 주의해야 합니다. 코드를 사용할 때는 데이터 보관·갱신·삭제에 관한 YouTube API Services 개발자 정책을 따라야 합니다.

- [YouTube Data API 문서](https://developers.google.com/youtube/v3)
- [YouTube API Services 개발자 정책](https://developers.google.com/youtube/terms/developer-policies)
- [YouTube 서비스 약관](https://www.youtube.com/t/terms)

## 라이선스

추후 결정.
