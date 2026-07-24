import os
import re
import requests

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, parse_qs


# --------------------------------------------------
# 1. 기본 설정
# --------------------------------------------------

page_url = "https://www.moviechart.co.kr/rank/realtime/index/image"
img_folder = "./img"

# 폴더가 없으면 생성
os.makedirs(img_folder, exist_ok=True)


# --------------------------------------------------
# 2. HTTP 요청 설정
# --------------------------------------------------

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/140.0.0.0 Safari/537.36"
    ),
    "Referer": page_url
}

# 같은 세션을 사용하면 쿠키와 연결 정보가 유지됨
session = requests.Session()
session.headers.update(headers)


# --------------------------------------------------
# 3. 영화 목록 페이지 가져오기
# --------------------------------------------------

try:
    response = session.get(page_url, timeout=15)
    response.raise_for_status()

except requests.RequestException as e:
    print("영화 목록 페이지 요청 실패")
    print(e)
    raise SystemExit


# --------------------------------------------------
# 4. HTML 분석
# --------------------------------------------------

soup = BeautifulSoup(response.content, "html.parser")

# src가 /thumb?로 시작하는 영화 포스터만 선택
poster_tags = soup.select('img[src^="/thumb?"]')

print(f"발견한 영화 포스터 수: {len(poster_tags)}")
print("=" * 60)


# --------------------------------------------------
# 5. 이미지 저장
# --------------------------------------------------

success_count = 0
fail_count = 0

for poster in poster_tags:
    title = poster.get("alt", "movie").strip()
    thumb_src = poster.get("src")

    if not thumb_src:
        continue

    # /thumb?... 주소의 쿼리스트링 분석
    parsed_url = urlparse(thumb_src)
    query_values = parse_qs(parsed_url.query)

    # source 파라미터에서 원본 이미지 주소 가져오기
    source_values = query_values.get("source")

    if source_values:
        image_url = source_values[0]
    else:
        # source가 없을 경우 thumb 주소 사용
        image_url = urljoin(page_url, thumb_src)

    # Windows 파일명에 사용할 수 없는 문자 교체
    safe_title = re.sub(r'[\\/:*?"<>|]', "_", title)

    if not safe_title:
        safe_title = "movie"

    try:
        image_response = session.get(
            image_url,
            headers={
                "User-Agent": headers["User-Agent"],
                "Referer": page_url
            },
            timeout=20
        )

        image_response.raise_for_status()

        # 실제 이미지인지 확인
        content_type = image_response.headers.get("Content-Type", "")

        if not content_type.startswith("image/"):
            raise ValueError(
                f"이미지 응답이 아닙니다: {content_type}"
            )

        # 저장 성공 번호는 성공했을 때만 증가
        success_count += 1

        # 이미지 확장자 결정
        extension = ".jpg"

        if "png" in content_type:
            extension = ".png"
        elif "webp" in content_type:
            extension = ".webp"
        elif "gif" in content_type:
            extension = ".gif"

        file_name = f"{success_count:02d}_{safe_title}{extension}"
        file_path = os.path.join(img_folder, file_name)

        # 바이너리 모드로 저장
        with open(file_path, "wb") as file:
            file.write(image_response.content)

        print(f"[성공] {file_name}")
        print(f"       {image_url}")

    except (requests.RequestException, ValueError) as e:
        fail_count += 1

        print(f"[실패] {title}")
        print(f"       {image_url}")
        print(f"       오류: {e}")


# --------------------------------------------------
# 6. 최종 결과 출력
# --------------------------------------------------

print("=" * 60)
print(f"발견한 포스터: {len(poster_tags)}개")
print(f"저장 성공: {success_count}개")
print(f"저장 실패: {fail_count}개")
print(f"저장 폴더: {os.path.abspath(img_folder)}")