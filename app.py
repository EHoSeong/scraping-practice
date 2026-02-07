import asyncio
from flask import Flask, render_template, request
from playwright.async_api import async_playwright

app = Flask(__name__)

async def run_hira_login_async(user_info):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, channel="chrome")
        
        # 2. 새 탭 열기
        context = await browser.new_context(
            viewport={'width': 1280, 'height': 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        page = await context.new_page()

        try:
            await page.goto("https://www.hira.or.kr/main.do")

            await page.click(".btn-navi.navi-row.login")
            
            async with page.expect_popup() as popup_info:
                await page.click("text=간편인증")
            
            
            # 카카오 인증창 선택
            popup = await popup_info.value
            await popup.wait_for_load_state()

            await asyncio.sleep(2)
            await popup.wait_for_selector('[alt="KAKAO(카카오)"]', state="visible")
            await popup.click('[alt="KAKAO(카카오)"]')
            
            # 인증 정보 입력
            await popup.fill("#oacx_name", user_info['userName'])
            await popup.fill("#oacx_birth", user_info['userBirth'])
            await popup.fill("#oacx_phone2", user_info['userPhone'][3:])
            
            await popup.click('.smBtn')
            await popup.click('.basic.sky.w70')
            await popup.wait_for_event("close", timeout=0)
            
            await page.wait_for_load_state("networkidle")
            await asyncio.sleep(2)
            
            # 로그인 후 다음 로직
            await page.click('#조회·신청')
            
            await asyncio.sleep(10)
            
            await asyncio.sleep(100000)

        except Exception as e:
            print(f"에러: {e}")
            
        # finally:
        #     await browser.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['POST'])
def login():
    user_data = {
        'userName': request.form.get('userName'),
        'userBirth': request.form.get('userBirth'),
        'userPhone': request.form.get('userPhone')
    }
    
    try:
        result = asyncio.run(run_hira_login_async(user_data))
    except Exception as e:
        result = f"서버 내부 오류: {e}"

    return f"<h3>결과: {result}</h3><br><a href='/'>다시 하기</a>"

if __name__ == '__main__':
    # 디버그 모드로 실행 (코드 수정 시 자동 재시작)
    app.run(debug=True)