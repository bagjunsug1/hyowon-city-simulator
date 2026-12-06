# 효원시 운영 시뮬레이터 (DEMO 3.4)

Streamlit Community Cloud 배포용 파일입니다. 앱의 기능 코드는 업로드된 DEMO 3.4의 `app.py`를 그대로 사용했습니다.

## GitHub에 올리기
1. GitHub에서 새 저장소를 만듭니다. 예: `hyowon-city-simulator`
2. 이 폴더 안의 파일과 `.streamlit` 폴더를 저장소 최상위에 업로드합니다.
3. Streamlit Community Cloud(https://share.streamlit.io/)에 접속해 GitHub 계정으로 로그인합니다.
4. **Create app**을 선택하고 저장소, 브랜치(`main`), 메인 파일 경로(`app.py`)를 지정합니다.
5. **Deploy**를 누르면 공개 접속 URL이 생성됩니다.

## 접속
배포가 완료되면 생성된 `https://....streamlit.app` 주소만으로 접속할 수 있습니다. 사용자 PC에 Python이나 Streamlit을 설치할 필요가 없습니다.

## 참고
- 이 패키지는 기존 DEMO 3.4 기능을 유지한 클라우드 배포용 구성입니다.
- 현재 앱의 게임 상태는 Streamlit 세션 메모리에 저장됩니다. 서버 재시작 또는 세션 종료 시 진행 상태가 초기화될 수 있습니다. 게임 저장 기능은 앱 내 JSON 다운로드/업로드를 이용하세요.
- GitHub 저장소는 Public으로 만들거나 Streamlit Cloud에서 접근 권한을 승인해야 합니다.
