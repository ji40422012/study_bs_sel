#영화차트 사이트에서 영화 포스터 이미지 태그를 찾아 출력하는 크롤링 코드

# 라이브러리 불러오기
# requests : 웹페이지의 HTML을 가져옵니다.
# BeautifulSoup : HTML을 분석합니다.
# os : 폴더 생성, 파일 존재 여부 등을 확인합니다.
# urllib.request : 인터넷에서 파일(이미지 등)을 다운로드할 때 사용합니다. (req라는 별칭으로 사용)
import os
import re
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

#크롤링할 주소 저장
url= "https://www.moviechart.co.kr/rank/realtime/index/image"

#이미지를 저장할 폴더 이름: 현재 작업 폴더 아래에 img 폴더를 사용하겠다
img_path = "./img"
#폴더가 없으면 생성
if not os.path.exists(img_path):
    os.mkdir(img_path) #이걸 실행해서 img/폴더를 생성

# # img 폴더가 없으면 생성
# os.makedirs(img_path, exist_ok=True)


res =requests.get(url)
#사이트에 접속하여 HTML을 가져옵니다: res에는 응답(Response)이 저장됩니다.

soup = BeautifulSoup(res.content, 'html.parser')
#HTML 분석: 가져온 HTML을 BeautifulSoup가 분석하여 원하는 태그를 쉽게 찾을 수 있도록 합니다.


imgs = soup.find_all("img")

# print("이미지 개수:", len(imgs))
# for img in imgs:
#     print(img)
# imgs = soup.select('.movieBox-list .movieBox-img')
# #이미지 태그 찾기: select()는 CSS 선택자를 사용하는 함수입니다.
# ##실행 결과 img 폴더 비어 있음
# ##선택자가 현재 사이트 구조와 맞지 않거나,
# # #해당 사이트가 JavaScript로 이미지를 불러오는 방식일 가능성이 있습니다.
#확인 결과, 현재 HTML에는 그 클래스 구조가 없어서 0이 나온 것입니다.
for i, img in enumerate(imgs, 1):
    src = img.get("src")
    title = img.get("alt", f"movie_{i}")
# 따라서 모든 <img>를 가져온 뒤, src가 /thumb?로 시작하는 이미지만 골라 저장
    if src and src.startswith("/thumb?"):
        img_url = urljoin(url, src)

        safe_title = title.replace("/", "_").replace("\\", "_")
        file_path = os.path.join(img_path, f"{i}_{safe_title}.jpg")

        img_res = requests.get(img_url)
        img_res.raise_for_status()

        with open(file_path, "wb") as f:
            f.write(img_res.content)

        print("저장 완료:", file_path)


#로고나 검색 아이콘은 제외하고, 영화 포스터 주소만 선택
##그리고 현재 src는 다음처럼 /로 시작하는 상대 주소



#
#
#
# # for img in imgs:
# # #imgs에 저장된 태그를 하나씩 꺼내 출력합니다.
# #     print(img)
# #각 영화의 이미지 영역이 출력-이 안됨. 그래서 오류 찾는 중
## print(len(imgs))
# #0
# ##다음 선택자로 찾은 태그가 하나도 없다는 뜻입니다.
#그래서 확인해보니
#imgs = soup.select(".movieBox-list .movieBox-img") 이 구조가 없음
##확인해서 if src and src.startswith("/thumb?"): 이걸로 고침


