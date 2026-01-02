import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

def scrape_news(keyword, max_pages=10):
    """
    키워드로 네이버 뉴스를 검색하고 결과를 리스트로 반환하는 함수
    :param keyword: 검색할 키워드
    :param max_pages: 스크랩할 최대 페이지 수 (기본 3페이지)
    """

    print(f"'{keyword}' 키워드로 뉴스 검색을 시작합니다...")
    
    news_data = []
    
    # 봇으로 오해받지 않기 위해 브라우저 정보를 헤더에 넣습니다.
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    for page in range(1, max_pages + 1):
        # 네이버 뉴스 검색 URL 구조 (start 파라미터로 페이지 조절)
        start_index = (page - 1) * 10 + 1
        url = f"https://search.naver.com/search.naver?where=news&sm=tab_jum&query={keyword}&start={start_index}"
        
        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status() # 접속 오류 체크
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 뉴스 기사 리스트 가져오기 (HTML 클래스명은 네이버 업데이트에 따라 변동 가능)
            articles = soup.select("div.news_wrap.api_ani_send")
            
            if not articles:
                print(f"{page}페이지에서 기사를 찾을 수 없습니다.")
                break

            for article in articles:
                # 제목 추출
                title_tag = article.select_one("a.news_tit")
                if title_tag:
                    title = title_tag.get_text()
                    link = title_tag['href']
                else:
                    continue
                
                # 언론사 추출
                press_tag = article.select_one("a.info.press")
                press = press_tag.get_text().replace("언론사 선정", "") if press_tag else "알수없음"

                # 요약 내용 추출
                summary_tag = article.select_one("div.news_dsc")
                summary = summary_tag.get_text() if summary_tag else ""

                # 데이터 저장
                news_data.append({
                    "언론사": press,
                    "제목": title,
                    "링크": link,
                    "요약": summary
                })
            
            print(f"{page}페이지 스크랩 완료")
            time.sleep(1) # 서버 과부하 방지를 위해 1초 대기
            
        except Exception as e:
            print(f"에러 발생: {e}")
            break
            
    return news_data

def save_to_excel(data, filename):
    """
    데이터 리스트를 엑셀 파일로 저장하는 함수
    """
    if not data:
        print("저장할 데이터가 없습니다.")
        return

    # 판다스 DataFrame 생성
    df = pd.DataFrame(data)
    
    # 엑셀로 저장 (index=False는 순번 제외)
    df.to_excel(filename, index=False)
    print(f"\n성공! 총 {len(data)}개의 뉴스가 '{filename}' 파일로 저장되었습니다.")

# --- 메인 실행 부분 ---
if __name__ == "__main__":
    search_keyword = input("검색할 뉴스 키워드를 입력하세요: ")
    
    # 1. 뉴스 스크랩 실행
    results = scrape_news(search_keyword, max_pages=2) # 테스트를 위해 2페이지만 검색
    
    # 2. 엑셀 저장 실행
    if results:
        file_name = f"{search_keyword}_뉴스결과.xlsx"
        save_to_excel(results, file_name)