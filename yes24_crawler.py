#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Yes24 도서 목차 크롤러
Yes24 홈페이지에서 도서명으로 검색하여 목차 정보를 크롤링합니다.
"""

import requests
from bs4 import BeautifulSoup
import time
import json
import sys
from urllib.parse import quote


class Yes24Crawler:
    """Yes24 도서 목차 크롤러 클래스"""

    def __init__(self):
        self.base_url = "http://www.yes24.com"
        self.search_url = "http://www.yes24.com/Product/Search"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.session = requests.Session()

    def search_books(self, keyword, max_results=10):
        """
        도서명으로 검색

        Args:
            keyword (str): 검색할 도서명
            max_results (int): 최대 검색 결과 수

        Returns:
            list: 검색된 도서 정보 리스트
        """
        print(f"'{keyword}' 검색 중...")

        params = {
            'domain': 'ALL',
            'query': keyword
        }

        try:
            response = self.session.get(
                self.search_url,
                params=params,
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            response.encoding = 'utf-8'

            soup = BeautifulSoup(response.text, 'lxml')

            # 검색 결과에서 도서 정보 추출
            books = []

            # Yes24의 상품 리스트는 일반적으로 특정 클래스나 ID를 가진 요소에 위치
            # 상품 항목들을 찾기
            book_items = soup.select('.goods_info, .item_info, .goodsList td.goods_info')

            if not book_items:
                # 대체 셀렉터 시도
                book_items = soup.find_all('div', class_='goods_info')

            if not book_items:
                # 더 일반적인 패턴으로 시도
                book_items = soup.find_all('td', class_='goods_info')

            for idx, item in enumerate(book_items[:max_results]):
                try:
                    # 도서 제목과 링크 추출
                    title_elem = item.select_one('.gd_name a, a.gd_name')
                    if not title_elem:
                        title_elem = item.find('a', class_='gd_name')

                    if not title_elem:
                        # 제목 링크를 다른 방법으로 찾기
                        title_elem = item.find('a')

                    if title_elem:
                        title = title_elem.get_text(strip=True)
                        link = title_elem.get('href', '')

                        if link and not link.startswith('http'):
                            link = self.base_url + link

                        # 저자 정보 추출
                        author_elem = item.select_one('.info_auth a, span.info_auth a')
                        author = author_elem.get_text(strip=True) if author_elem else "저자 정보 없음"

                        # 출판사 정보 추출
                        publisher_elem = item.select_one('.info_pub a, span.info_pub a')
                        publisher = publisher_elem.get_text(strip=True) if publisher_elem else "출판사 정보 없음"

                        books.append({
                            'title': title,
                            'author': author,
                            'publisher': publisher,
                            'link': link,
                            'index': idx + 1
                        })
                except Exception as e:
                    print(f"도서 정보 추출 중 오류: {e}")
                    continue

            print(f"{len(books)}권의 도서를 찾았습니다.")
            return books

        except requests.RequestException as e:
            print(f"검색 중 오류 발생: {e}")
            return []

    def get_table_of_contents(self, book_url):
        """
        도서 상세 페이지에서 목차 정보 추출

        Args:
            book_url (str): 도서 상세 페이지 URL

        Returns:
            dict: 목차 정보를 포함한 딕셔너리
        """
        print(f"목차 정보 크롤링 중...")

        try:
            response = self.session.get(
                book_url,
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            response.encoding = 'utf-8'

            soup = BeautifulSoup(response.text, 'lxml')

            # 목차 정보는 일반적으로 특정 영역에 위치
            toc_data = {
                'url': book_url,
                'table_of_contents': None
            }

            # Yes24의 목차 영역 찾기 (여러 가지 셀렉터 시도)
            toc_section = soup.find('div', {'id': 'infoset_toc'})

            if not toc_section:
                toc_section = soup.find('div', class_='infoWrap_txt')

            if not toc_section:
                # 탭 영역에서 목차 찾기
                toc_section = soup.select_one('.infoWrap_txtInner')

            if toc_section:
                # 목차 텍스트 추출
                toc_text = toc_section.get_text(separator='\n', strip=True)
                toc_data['table_of_contents'] = toc_text
            else:
                toc_data['table_of_contents'] = "목차 정보를 찾을 수 없습니다."

            # 도서 상세 정보도 함께 추출
            title_elem = soup.select_one('.gd_name, h2.gd_name')
            if title_elem:
                toc_data['title'] = title_elem.get_text(strip=True)

            author_elem = soup.select_one('.gd_auth a, span.gd_auth a')
            if author_elem:
                toc_data['author'] = author_elem.get_text(strip=True)

            publisher_elem = soup.select_one('.gd_pub a, span.gd_pub a')
            if publisher_elem:
                toc_data['publisher'] = publisher_elem.get_text(strip=True)

            return toc_data

        except requests.RequestException as e:
            print(f"목차 크롤링 중 오류 발생: {e}")
            return None

    def crawl(self, keyword, book_index=1, save_to_file=True):
        """
        도서 검색부터 목차 크롤링까지 전체 프로세스 실행

        Args:
            keyword (str): 검색할 도서명
            book_index (int): 검색 결과 중 선택할 도서 인덱스 (1부터 시작)
            save_to_file (bool): 결과를 파일로 저장할지 여부

        Returns:
            dict: 크롤링된 목차 정보
        """
        # 1. 도서 검색
        books = self.search_books(keyword)

        if not books:
            print("검색 결과가 없습니다.")
            return None

        # 검색 결과 출력
        print("\n=== 검색 결과 ===")
        for book in books:
            print(f"{book['index']}. {book['title']}")
            print(f"   저자: {book['author']}")
            print(f"   출판사: {book['publisher']}")
            print()

        # 2. 선택한 도서의 목차 가져오기
        if book_index < 1 or book_index > len(books):
            print(f"잘못된 인덱스입니다. 1부터 {len(books)} 사이의 숫자를 입력하세요.")
            return None

        selected_book = books[book_index - 1]
        print(f"\n선택한 도서: {selected_book['title']}")

        time.sleep(1)  # 서버 부하 방지를 위한 대기

        toc_data = self.get_table_of_contents(selected_book['link'])

        if toc_data:
            print("\n=== 목차 정보 ===")
            if toc_data.get('table_of_contents'):
                print(toc_data['table_of_contents'])

            # 파일로 저장
            if save_to_file:
                filename = f"{selected_book['title'].replace('/', '_')}_목차.txt"
                # 파일명에서 사용할 수 없는 문자 제거
                filename = "".join(c for c in filename if c.isalnum() or c in (' ', '_', '-', '.', '목', '차'))

                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"도서명: {toc_data.get('title', selected_book['title'])}\n")
                    f.write(f"저자: {toc_data.get('author', selected_book['author'])}\n")
                    f.write(f"출판사: {toc_data.get('publisher', selected_book['publisher'])}\n")
                    f.write(f"URL: {toc_data['url']}\n")
                    f.write("\n=== 목차 ===\n\n")
                    f.write(toc_data.get('table_of_contents', '목차 정보 없음'))

                print(f"\n목차 정보가 '{filename}' 파일로 저장되었습니다.")

            return toc_data
        else:
            print("목차 정보를 가져올 수 없습니다.")
            return None


def main():
    """메인 함수"""
    crawler = Yes24Crawler()

    if len(sys.argv) > 1:
        # 커맨드라인 인자로 검색어 받기
        keyword = ' '.join(sys.argv[1:])
        book_index = 1  # 기본값: 첫 번째 검색 결과

        # 인터랙티브 모드
        crawler.crawl(keyword, book_index)
    else:
        # 인터랙티브 모드
        print("=== Yes24 도서 목차 크롤러 ===\n")
        keyword = input("검색할 도서명을 입력하세요: ")

        if not keyword:
            print("검색어를 입력해주세요.")
            return

        books = crawler.search_books(keyword)

        if not books:
            print("검색 결과가 없습니다.")
            return

        print("\n=== 검색 결과 ===")
        for book in books:
            print(f"{book['index']}. {book['title']}")
            print(f"   저자: {book['author']}")
            print(f"   출판사: {book['publisher']}")
            print()

        try:
            choice = int(input(f"목차를 가져올 도서 번호를 입력하세요 (1-{len(books)}): "))

            if choice < 1 or choice > len(books):
                print(f"1부터 {len(books)} 사이의 숫자를 입력해주세요.")
                return

            selected_book = books[choice - 1]
            print(f"\n선택한 도서: {selected_book['title']}")

            time.sleep(1)

            toc_data = crawler.get_table_of_contents(selected_book['link'])

            if toc_data:
                print("\n=== 목차 정보 ===")
                if toc_data.get('table_of_contents'):
                    print(toc_data['table_of_contents'])

                # 파일로 저장
                filename = f"{selected_book['title'].replace('/', '_')}_목차.txt"
                filename = "".join(c for c in filename if c.isalnum() or c in (' ', '_', '-', '.', '목', '차'))

                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(f"도서명: {toc_data.get('title', selected_book['title'])}\n")
                    f.write(f"저자: {toc_data.get('author', selected_book['author'])}\n")
                    f.write(f"출판사: {toc_data.get('publisher', selected_book['publisher'])}\n")
                    f.write(f"URL: {toc_data['url']}\n")
                    f.write("\n=== 목차 ===\n\n")
                    f.write(toc_data.get('table_of_contents', '목차 정보 없음'))

                print(f"\n목차 정보가 '{filename}' 파일로 저장되었습니다.")

        except ValueError:
            print("올바른 숫자를 입력해주세요.")
        except Exception as e:
            print(f"오류 발생: {e}")


if __name__ == "__main__":
    main()
