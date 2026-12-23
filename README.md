# YouTube Video and Comment Scraper

These are the notebooks I used to collect video information and comments from Korean news channels for research on moralized content and moralization.

The channel settings include KBS, MBC, SBS, YTN, JTBC, KNN, Channel A, MBN, and TV Chosun. The video notebook also contains an OBS collection example. The settings come from the working notebooks and do not imply that every channel has the same amount of collected data.

## Files

- [Youtube_video_info_scraper.ipynb](Youtube_video_info_scraper.ipynb) finds each channel's uploads playlist, collects video information, and saves page tokens for continuing the collection.
- [Youtube_comment_scraper.ipynb](Youtube_comment_scraper.ipynb) reads a channel's prepared video list, selects a range of videos, and saves their comments to CSV.
- [news_channels.json](news_channels.json) contains the public channel names, handles where available, and channel IDs used by the notebooks.
- `youtube_collector.py` and `test_collector.py` are a separate, later implementation added when preparing this repository. They use SQLite checkpoints and retrieve additional reply pages. The two notebooks above retain the original research workflow.

## How Collection Works

YouTube automatically creates an **uploads playlist** for each channel. The video notebook gets its ID through `channels.list`, then reads the playlist through `playlistItems.list`, 50 entries at a time. Each entry includes a video ID, publication timestamp, title, description, and thumbnail URL.

The collection call uses `num_pages=400`, allowing up to **20,000 playlist entries per channel in one batch**, starting with the most recent uploads. The actual number depends on what YouTube returns. This is the uploads-playlist method used in the research. The current API documentation does not guarantee a fixed 20,000-video limit.

Video information and page tokens are saved as separate CSV files. To continue an earlier batch, load its last page token and pass it as `page_token` in the collection call.

The comment notebook reads a prepared video list for one news channel, sorts it by comment count, and collects comments for the selected `start:end` range. It follows the comment-thread pages and includes replies returned with those threads. This original version does not request extra reply pages, so some replies may be missing.

## Running the Notebooks

```bash
pip install -r requirements.txt
jupyter notebook
```

1. Enable YouTube Data API v3 in Google Cloud and create a restricted API key. Set `YOUTUBE_API_KEY` or enter the key in the hidden prompt.
2. In the video notebook, choose `MEDIA_NAME` from `news_channels.json`. Run the cells in order, skipping the optional resume cell for a new collection. Results go to `data/video_info/<MEDIA_NAME>/`.
3. Prepare a combined video CSV at `data/video_info/complete/<media_name>_video_info.csv`. The comment notebook expects `video_id` and `comment_count` columns. The original video notebook does not fetch comment counts or merge batches, so those steps must be completed separately before running the comment notebook.
4. In the comment notebook, set `media_name`, `start`, and `end`. Results go to `data/comment/<media_name>/`. Review `error_video_list` for videos that could not be collected.

The notebooks are working research code with channel-specific collection steps. Their current behavior against the live API has not been tested.

## Preparing the Code for Sharing

The original collection functions and notebook structure have been retained. API keys are read from an environment variable or hidden prompt, paths use a local `data/` folder, and saved outputs and execution counts have been cleared. Commenter names are omitted from the collected records. Small edits fix incomplete range settings, file naming, and missing-thumbnail handling.

This repository contains no collected video tables or comment datasets. Follow the YouTube API rules for storing, refreshing, and deleting data.

- [YouTube Data API documentation](https://developers.google.com/youtube/v3)
- [Uploads playlists](https://developers.google.com/youtube/v3/docs/playlistItems)
- [YouTube API Services Developer Policies](https://developers.google.com/youtube/terms/developer-policies)

## License

To be determined.

---

# 유튜브 영상·댓글 수집기

도덕화된 콘텐츠와 도덕화에 관한 연구를 하면서 국내 언론사의 영상 정보와 댓글을 모으는 데 사용한 노트북입니다.

채널 설정에는 KBS, MBC, SBS, YTN, JTBC, KNN, 채널 A, MBN, TV조선이 들어 있습니다. 영상 수집 노트북에는 OBS 수집 예시도 남아 있습니다. 원래 작업에서 사용한 설정을 옮긴 것으로, 모든 채널에서 같은 양의 자료를 수집했다는 의미는 아닙니다.

## 파일 구성

- [Youtube_video_info_scraper.ipynb](Youtube_video_info_scraper.ipynb)에서 채널별 업로드 재생목록을 찾고 영상 정보를 수집합니다. 이어서 수집할 때 사용할 페이지 토큰도 저장합니다.
- [Youtube_comment_scraper.ipynb](Youtube_comment_scraper.ipynb)에서 언론사별로 준비한 영상 목록을 읽고, 지정한 범위의 영상에서 댓글을 수집해 CSV로 저장합니다.
- [news_channels.json](news_channels.json)에는 노트북에서 사용한 언론사 이름과 공개 채널 ID, 확인된 핸들이 들어 있습니다.
- `youtube_collector.py`와 `test_collector.py`는 저장소를 정리하면서 나중에 추가한 별도의 구현입니다. SQLite에 진행 상황을 저장하고 대댓글의 추가 페이지도 조회합니다. 위 두 노트북은 실제 연구에서 쓰던 작업 흐름을 유지했습니다.

## 수집 원리

YouTube는 채널마다 **업로드 재생목록(uploads playlist)**을 자동으로 만듭니다. 영상 수집 노트북은 `channels.list`로 이 목록의 ID를 찾고, `playlistItems.list`로 영상 정보를 50개씩 가져옵니다. 영상 ID, 게시 시각, 제목, 설명, 썸네일 URL을 모읍니다.

수집 호출은 `num_pages=400`으로 설정되어 있어, 최신 업로드부터 **채널별 최대 20,000개 항목을 한 묶음으로 조회**합니다. 연구 당시 사용한 방식이며, 실제 조회 수는 YouTube가 반환하는 목록에 따라 달라집니다. 현재 API 문서에는 20,000개가 고정된 제한으로 명시되어 있지 않습니다.

영상 정보와 페이지 토큰은 각각 CSV로 저장합니다. 이전 작업을 이어가려면 저장한 마지막 페이지 토큰을 읽어 수집 함수의 `page_token`에 넣으면 됩니다.

댓글 노트북에서는 언론사별로 준비한 영상 목록을 댓글 수 순으로 정렬하고, `start:end`로 지정한 영상의 댓글을 모읍니다. 댓글 목록의 다음 페이지를 따라가며 응답에 포함된 대댓글도 저장합니다. 이 원본 버전은 대댓글의 추가 페이지를 따로 조회하지 않아 일부 대댓글이 빠질 수 있습니다.

## 실행 방법

```bash
pip install -r requirements.txt
jupyter notebook
```

1. Google Cloud에서 YouTube Data API v3를 활성화하고 사용 제한을 설정한 API 키를 발급받습니다. `YOUTUBE_API_KEY` 환경 변수나 화면에 표시되지 않는 입력 창으로 키를 입력합니다.
2. 영상 노트북의 `MEDIA_NAME`을 `news_channels.json`에 있는 언론사로 설정하고 셀을 순서대로 실행합니다. 새로 수집할 때는 이어받기용 셀을 건너뜁니다. 결과는 `data/video_info/<MEDIA_NAME>/`에 저장됩니다.
3. `data/video_info/complete/<media_name>_video_info.csv`에 언론사별로 합친 영상 목록을 준비합니다. 댓글 노트북에는 `video_id`, `comment_count` 열이 필요합니다. 원본 영상 노트북에는 댓글 수 조회와 수집 묶음 통합 단계가 없으므로, 댓글 수집 전에 따로 준비해야 합니다.
4. 댓글 노트북의 `media_name`, `start`, `end`를 설정합니다. 결과는 `data/comment/<media_name>/`에 저장됩니다. 수집하지 못한 영상은 `error_video_list`에서 확인할 수 있습니다.

언론사별로 설정을 바꿔 가며 쓰던 연구용 코드입니다. 현재 API 환경에서의 실제 수집 동작은 확인하지 않았습니다.

## 공개를 위해 정리한 부분

원래 수집 함수와 노트북 구조를 유지했습니다. API 키는 환경 변수나 비공개 입력으로 받도록 바꾸고, 경로는 로컬 `data/` 폴더로 통일했습니다. 저장된 출력과 실행 번호를 지웠으며, 댓글 작성자 이름은 수집 결과에서 제외했습니다. 비어 있던 수집 범위 설정, 파일 이름, 썸네일이 없는 영상 처리도 조금 수정했습니다.

수집한 영상 데이터 테이블과 댓글 데이터는 포함하지 않았습니다. 데이터를 보관하거나 갱신·삭제할 때는 YouTube API 정책을 따라야 합니다.

- [YouTube Data API 문서](https://developers.google.com/youtube/v3)
- [업로드 재생목록](https://developers.google.com/youtube/v3/docs/playlistItems)
- [YouTube API Services 개발자 정책](https://developers.google.com/youtube/terms/developer-policies)

## 라이선스

추후 결정.
