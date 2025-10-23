# Yes24 도서 목차 크롤러 (TocCrawler)

Yes24 온라인 서점에서 도서명으로 검색하고 목차 정보를 크롤링하는 파이썬 프로그램입니다.

## 주요 기능

- Yes24에서 도서명으로 검색
- 검색 결과 목록 표시
- 선택한 도서의 목차 정보 추출
- 목차 정보를 텍스트 파일로 저장
- 커맨드라인 및 인터랙티브 모드 지원

## 설치 방법

### 1. 저장소 클론

```bash
git clone <repository-url>
cd TocCrawler
```

### 2. 필요한 라이브러리 설치

```bash
pip install -r requirements.txt
```

또는 개별 설치:

```bash
pip install requests beautifulsoup4 selenium lxml
```

## 사용 방법

### 인터랙티브 모드

```bash
python yes24_crawler.py
```

프로그램이 실행되면 다음 순서로 진행됩니다:
1. 검색할 도서명 입력
2. 검색 결과 목록 확인
3. 목차를 가져올 도서 번호 선택
4. 목차 정보가 화면에 출력되고 파일로 저장됨

### 커맨드라인 모드

```bash
python yes24_crawler.py 파이썬
```

검색어를 커맨드라인 인자로 전달하면 첫 번째 검색 결과의 목차를 자동으로 가져옵니다.

### Python 모듈로 사용

```python
from yes24_crawler import Yes24Crawler

# 크롤러 인스턴스 생성
crawler = Yes24Crawler()

# 도서 검색
books = crawler.search_books("파이썬", max_results=10)

# 첫 번째 도서의 목차 가져오기
if books:
    toc_data = crawler.get_table_of_contents(books[0]['link'])
    print(toc_data['table_of_contents'])

# 또는 전체 프로세스를 한 번에
result = crawler.crawl("파이썬", book_index=1, save_to_file=True)
```

## 출력 파일

목차 정보는 다음 형식의 텍스트 파일로 저장됩니다:

```
도서명: [도서 제목]
저자: [저자명]
출판사: [출판사명]
URL: [도서 상세 페이지 URL]

=== 목차 ===

[목차 내용]
```

파일명: `[도서명]_목차.txt`

## 클래스 및 메서드

### Yes24Crawler 클래스

#### `__init__()`
크롤러 인스턴스를 초기화합니다.

#### `search_books(keyword, max_results=10)`
도서명으로 검색합니다.

**매개변수:**
- `keyword` (str): 검색할 도서명
- `max_results` (int): 최대 검색 결과 수 (기본값: 10)

**반환값:**
- `list`: 검색된 도서 정보 리스트

#### `get_table_of_contents(book_url)`
도서 상세 페이지에서 목차 정보를 추출합니다.

**매개변수:**
- `book_url` (str): 도서 상세 페이지 URL

**반환값:**
- `dict`: 목차 정보를 포함한 딕셔너리

#### `crawl(keyword, book_index=1, save_to_file=True)`
도서 검색부터 목차 크롤링까지 전체 프로세스를 실행합니다.

**매개변수:**
- `keyword` (str): 검색할 도서명
- `book_index` (int): 검색 결과 중 선택할 도서 인덱스 (1부터 시작, 기본값: 1)
- `save_to_file` (bool): 결과를 파일로 저장할지 여부 (기본값: True)

**반환값:**
- `dict`: 크롤링된 목차 정보

## 주의사항

- 이 프로그램은 교육 및 개인 사용 목적으로 제작되었습니다.
- 과도한 요청은 서버에 부담을 줄 수 있으므로 적절한 간격을 두고 사용해주세요.
- Yes24 웹사이트의 구조 변경으로 인해 크롤링이 작동하지 않을 수 있습니다.
- 웹 크롤링 시 해당 사이트의 robots.txt 및 이용 약관을 확인하고 준수해주세요.

## 문제 해결

### "검색 결과가 없습니다"

- 검색어를 다시 확인해주세요.
- Yes24 웹사이트가 정상적으로 접근 가능한지 확인해주세요.
- 네트워크 연결을 확인해주세요.

### "목차 정보를 찾을 수 없습니다"

- 해당 도서에 목차 정보가 없을 수 있습니다.
- Yes24 웹사이트의 HTML 구조가 변경되었을 수 있습니다.

## 라이선스

이 프로젝트는 교육 목적으로 제작되었습니다.

## 기여

버그 리포트 및 개선 사항은 이슈로 등록해주세요.
