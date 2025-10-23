#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Yes24 크롤러 사용 예제
"""

from yes24_crawler import Yes24Crawler


def example_basic_usage():
    """기본 사용 예제"""
    print("=== 기본 사용 예제 ===\n")

    # 크롤러 인스턴스 생성
    crawler = Yes24Crawler()

    # 도서 검색
    keyword = "파이썬"
    print(f"'{keyword}' 검색...\n")

    books = crawler.search_books(keyword, max_results=5)

    if books:
        print(f"{len(books)}권의 도서를 찾았습니다.\n")

        # 첫 번째 도서의 목차 가져오기
        print(f"첫 번째 도서의 목차를 가져옵니다: {books[0]['title']}\n")

        toc_data = crawler.get_table_of_contents(books[0]['link'])

        if toc_data and toc_data.get('table_of_contents'):
            print("목차:")
            print(toc_data['table_of_contents'][:500])  # 처음 500자만 출력
            print("...\n")
    else:
        print("검색 결과가 없습니다.\n")


def example_crawl_method():
    """crawl 메서드 사용 예제"""
    print("=== crawl 메서드 사용 예제 ===\n")

    crawler = Yes24Crawler()

    # 검색부터 목차 추출까지 한 번에
    result = crawler.crawl("데이터 분석", book_index=1, save_to_file=False)

    if result:
        print("\n크롤링 완료!")
        print(f"도서명: {result.get('title', 'N/A')}")
        print(f"저자: {result.get('author', 'N/A')}")
        print(f"출판사: {result.get('publisher', 'N/A')}")
    else:
        print("크롤링 실패")


def example_multiple_books():
    """여러 도서의 목차 가져오기 예제"""
    print("=== 여러 도서 목차 가져오기 예제 ===\n")

    crawler = Yes24Crawler()

    keyword = "머신러닝"
    books = crawler.search_books(keyword, max_results=3)

    if books:
        for i, book in enumerate(books[:3], 1):
            print(f"\n[{i}] {book['title']}")
            print(f"저자: {book['author']}")
            print(f"출판사: {book['publisher']}")
            print("-" * 50)


if __name__ == "__main__":
    # 원하는 예제를 실행하세요
    example_basic_usage()
    print("\n" + "=" * 70 + "\n")

    # 다른 예제도 실행하려면 주석을 해제하세요
    # example_crawl_method()
    # example_multiple_books()
