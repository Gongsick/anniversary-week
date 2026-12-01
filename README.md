# 2026 기념일 위크 — 손편지 · 영상편지 타임캡슐

준영 님 가족의 12월 기념일 위크(12/8 ~ 12/15) 웹앱 시안입니다.

## 파일

| 파일 | 설명 |
|---|---|
| `index.html` | 본 페이지. `./ticket.png`와 `./bgm.mp3`를 상대 경로로 불러옵니다 (같은 폴더에 있어야 함) |
| `index-single.html` | 티켓과 배경음악까지 파일 안에 넣은 단일 파일(약 4MB). 카톡으로 파일만 보낼 때 사용 |
| `ticket.png` | 상단 보딩패스 티켓 (1080×720, 640KB) |
| `bgm.mp3` | 배경음악 (176.8초 루프, 128kbps 스테레오, 2.8MB) — 아래 `배경음악` 참고 |

## 보는 방법

- 그대로: `index.html`과 `ticket.png`를 같은 폴더에 두고 브라우저로 엽니다.
- 입장 비밀번호: 두 사람이 처음 연애를 시작한 연도 **네 자리**. 입력하면 본문이 열리고,
  같은 탭에서는 새로고침해도 유지됩니다(sessionStorage `faw.gate.v1`).
- 미리보기: 주소 끝에 `?preview=1`을 붙이면 세 봉투가 모두 열린 상태로 보입니다.
  예) `index.html?preview=1` — 잠금 화면은 그대로 뜨고, 하단에 작은 미리보기 안내만 붙습니다.
- 잠금 상태 확인: 2026-12-08 이전에는 세 봉투가 모두 잠겨 있고 카운트다운이 돌아갑니다.

## 편지 넣기 (사진 · 영상)

`index.html` 안의 `DAYS` 설정에서 날짜별로 경로만 넣으면 됩니다.

```js
'1208': {
  ...
  image: 'photos/1208.jpg',   // 손편지 사진
  video: 'videos/1208.mp4',   // 영상편지
  poster: '',                 // (선택) 영상 첫 화면 이미지
  videoCaption: '영상편지 · 12.08'
}
```

- 사진만, 영상만, 둘 다 — 모두 됩니다. 둘 다 넣으면 **사진 → 영상** 순서로 함께 표시됩니다.
- 영상은 `controls` · `playsinline` · `preload="metadata"`가 붙어 있어 카톡 인앱 브라우저에서도 그 자리에서 재생됩니다.
- 영상은 **H.264 / AAC MP4**가 아이폰·안드로이드 모두에서 가장 안전합니다. 10~30초, 20MB 이하를 권장합니다.
- 사진은 세로/가로 모두 가능하며, 탭하면 확대(핀치·두 번 탭) 보기가 열립니다.
- `photos/`, `videos/` 폴더를 이 폴더 안에 만들어 넣으면 됩니다.

## 배경음악

- 파일: `bgm.mp3` — **It Came Upon the Midnight Clear** (jazz piano, 미국 공군밴드 *Diplomats*,
  「Do You Hear What I Hear?」 2002, 트랙 6). 작곡 Richard S. Willis(1850년 캐롤), 편곡 Frank Pappajohn.
  · 연주: United States Air Force Band, Diplomats · 녹음: United States Air Force
  · 라이선스: **퍼블릭 도메인(Public domain)** — 미국 정부 공무원의 직무 저작물이라 저작권이 없습니다.
  · 원본: https://commons.wikimedia.org/wiki/File:It_Came_Upon_the_Midnight_Clear_-_Diplomats_-_United_States_Air_Force_Band.mp3
  · 출처: https://www.music.af.mil/Multimedia/Music/Public-Domain-Music/
- 편집: 원반 6분 중 90초~266.75초 구간을 잘라 2분 57초 루프로 만들었습니다(같은 대목이 반복되는 지점).
  이어지는 부분끼리 1.2초 크로스페이드, 끝단 15ms 페이드, 피크 −1.5dBFS 정규화, MP3 128kbps 44.1kHz 스테레오.
- 재생: 잠금 해제(네 자리 연도 입력) 터치 안에서 0→0.35 볼륨으로 페이드인합니다(모바일 자동재생 정책 대응).
  우상단 🎵 버튼으로 언제든 켜고 끌 수 있고, 영상편지가 재생되면 자동으로 멈췄다가 끝나면 다시 켜집니다.
- 음원을 바꾸려면 `bgm.mp3`만 갈아끼우면 됩니다(파일명 유지). 볼륨은 `index.html`의 `var VOL = 0.35`.

## 잠금(access gate) 구조

- 본문(`main.page`)·티켓·편지 시트는 `<html data-gate="open">`이 되기 전까지 `display:none`입니다.
- 비밀번호는 소스에 평문으로 두지 않고 **SHA-256(고정 salt + 입력값)** 해시 비교만 합니다.
  `<script>` 안 `SALT`와 `TARGET` 상수가 그 값이고, 해시 함수는 순수 JS 동기 구현이라
  `crypto.subtle`이 없는 `file://`·비보안 컨텍스트에서도 동일하게 동작합니다.
- 비밀번호를 바꾸려면: `TARGET`을 `sha256(SALT + 새 비밀번호)` 16진수로 교체하면 됩니다.
  (예: `node -e "require('crypto').createHash('sha256').update('faw.gate.2026|' + '새번호').digest('hex')"`)
- `index-single.html`과 배포 폴더 사본도 같은 잠금 코드를 갖고 있어야 합니다.
- 오답 안내: 입력창이 흔들리며 틀린 횟수에 따라 문구가 바뀝니다.
  1회 🥺 → 2회 "202X년…" 힌트 ✨ → 3회 이상 👀. 정답 숫자는 힌트에 쓰지 않았습니다.
- 잠금 해제 연출: 정답을 넣으면 봉인이 번지고, 골드·크림 스파클과 작은 하트가 피어오르는 동안
  "Welcome, 우리 가족 기념일 위크 💌" 카드가 잠깐 떠요. 잠금 오버레이가 걷히고 본문이 약 1초에 걸쳐 올라옵니다.
  효과는 미리 그려 둔 스프라이트 46개를 Canvas에 그리는 방식이라 모바일에서도 가볍습니다.
- `prefers-reduced-motion: reduce` 설정이면 파티클·상승 연출 없이 바로 본문을 보여줍니다.

## 동작 메모

- 봉인 해제 시각은 기기 시간대와 무관하게 **한국 시간(KST, UTC+9) 자정** 기준으로 계산합니다.
  - 12/8 · 12/11 · 12/15 모두 해당 날짜 00:00 KST
- 잠긴 봉투를 누르면 흔들리며 "12월 X일 자정(00:00)에 열립니다 💌" 안내가 뜹니다.
- 12/12 윤서 돌잔치는 편지 봉투 대신 상단 타임라인의 `1ST PARTY` 티켓 배지로 표시됩니다.
- `index-single.html`은 `index.html`에서 티켓과 배경음악만 내장해 만든 사본입니다. 본문을 고치면 다시 만들어야 합니다.
