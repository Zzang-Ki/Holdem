# 웹앱 마스터 로그인 (앱용 비번)
상태: 완료

## 목적 (한 줄)
홈 화면에 설치한 웹앱에서도 마스터가 로그인할 수 있게, 구글 로그인 대신 쓰는 "앱용 비번"을 추가한다.

## 배경
지금은 웹앱(standalone)에서 구글 로그인을 redirect로 시도하고, 실패하면 "사파리에서 로그인해 주세요"라고 안내한다. iOS 웹앱은 구글 로그인 창·redirect 결과를 잃어버려 사실상 로그인이 안 된다.

## 사용자 시나리오
1. 마스터가 사파리에서 지금처럼 구글로 로그인 → 홈 [핸디 관리] → 맨 위 "앱 로그인 비번" 칸에서 [설정] → 비번·비번 확인 입력 → "설정했어요" 토스트
2. 마스터가 웹앱을 열고 홈 오른쪽 위 [마스터 로그인]을 누르면 → 구글 창 대신 비번 입력 창이 뜬다 → 비번 입력 → 마스터로 로그인되고, 핸디 관리 카드가 보인다
3. 비번을 아직 설정 안 했거나 틀리면 → "비번이 맞지 않아요. 앱 비번은 사파리에서 구글 로그인 후 핸디 관리에서 설정해요" 안내
4. 마스터가 사파리 핸디 관리에서 [비번 변경]을 누르면 → 새 비번으로 바꿀 수 있다
5. 사파리(브라우저)에서 [마스터 로그인]을 누르면 → 지금처럼 구글 팝업 로그인

## 요구사항
- R1 앱용 비번 = 마스터 구글 계정(`HOST_EMAIL`)에 이메일/비밀번호 로그인 수단을 연결한 것. 같은 Firebase 사용자(uid)다
  - 처음 설정: `currentUser.linkWithCredential(EmailAuthProvider.credential(HOST_EMAIL, 비번))`
  - 이미 연결돼 있으면 [비번 변경] = `currentUser.updatePassword(새 비번)`. "최근 로그인 필요" 오류가 나면 구글 재인증(팝업) 후 다시 시도
  - 연결 여부는 `currentUser.providerData`에 `password`가 있는지로 판단해 [설정]/[비번 변경] 문구를 바꾼다
- R2 비번 규칙: 8자 이상, 비번 확인과 일치. 화면·콘솔·저장소 어디에도 비번을 남기지 않는다
- R3 핸디 관리 화면 맨 위에 "앱 로그인 비번" 섹션: 설명 한 줄("홈 화면에 설치한 앱에서 마스터 로그인할 때 써요") + [설정] 또는 [비번 변경] 버튼. 마스터만 보이는 화면이므로 별도 권한 처리 없음
- R4 웹앱(standalone, 기존 `isStandalone()`)에서 [마스터 로그인] → 비번 입력 모달(비번 칸 1개 + [로그인] + [취소]). `signInWithEmailAndPassword(HOST_EMAIL, 비번)`. 아이디(이메일)는 화면에 보이지 않고 입력받지도 않는다
- R5 로그인 후 판정은 기존 그대로: `isHost = email == HOST_EMAIL && emailVerified`. 보안 규칙 변경 없음
- R6 기존 standalone redirect 로그인 코드(`signInWithRedirect`, `REDIRECT_FLAG`, `checkRedirectResult`, `SAFARI_LOGIN_MSG`)는 삭제한다. 브라우저에서는 `signInWithPopup` 유지
- R7 모달 디자인은 기존 회원 로그인 화면(gate)의 입력칸·버튼 스타일을 재사용한다. 입력칸 16px(iOS 자동 확대 방지)

## 결정 사항 (채팅에서 정한 것 — 근거 포함)
- 구글 로그인 자체를 고치는 방식(인증 도메인을 holdemmates.com으로 옮기기)은 안 한다 — 구글 클라우드·파이어베이스 콘솔 수동 작업이 필요하고 GitHub Pages에선 성공이 보장되지 않음. 앱용 비번은 콘솔 작업 없이 확실히 동작 (2026-12-04 사용자 선택)
- 마스터 판정·보안 규칙(`email_verified`)을 바꾸지 않는다. 구글로 먼저 인증된 계정에 비번을 연결하므로 `emailVerified`는 true로 유지된다
- 이메일/비밀번호 로그인 수단은 회원제(auth-member-login)로 이미 켜져 있어 콘솔 작업이 없다
- 비번 분실 시: 사파리에서 구글 로그인 → [비번 변경]으로 새로 정한다 (별도 찾기 기능 없음)

## 완료 조건 (Claude Code가 스스로 검증할 기준)
- [x] standalone 흉내(`isStandalone` 강제 true)에서 [마스터 로그인] → 구글 창이 아니라 비번 모달이 뜬다 (375px 스크린샷)
- [x] 브라우저 모드에서 [마스터 로그인] → `signInWithPopup` 경로 유지 (코드 확인)
- [x] 잘못된 비번 → 시나리오 3 안내 문구, 콘솔 에러 외 다른 동작 없음
- [x] redirect 관련 코드(R6) 삭제 확인 (`grep signInWithRedirect` 결과 없음)
- [x] 핸디 관리 "앱 로그인 비번" 섹션: 비번 연결 전/후 버튼 문구가 [설정]/[비번 변경]으로 바뀜 (providerData 분기 코드 확인 + 마스터 상태 흉내 스크린샷)
- [x] 비번 8자 미만·확인 불일치 시 저장 안 하고 안내
- [x] `firestore.rules` 변경 없음
- [~] 사파리 구글 로그인 → 앱 비번 설정 → 웹앱에서 비번 로그인 → 새 모임 만들기·핸디 관리가 된다 (사용자 실기기 확인 — 작업자는 마스터 계정으로 실제 로그인하지 않는다)

### 검증 메모 (2026-12-04, feature/master-app-login)
- 375px 헤드리스 Chrome. 마스터는 브라우저 안의 가짜 사용자로 흉내, `signInWithEmailAndPassword`·`signInWithPopup`·`linkWithCredential`·`updatePassword`·`reauthenticateWithPopup`은 가짜 함수로 바꿔 실제 인증 요청 없음, Firestore 쓰기 차단
- 웹앱 흉내(`isStandalone` → true): [마스터 로그인] → 비번 모달 표시, 구글 호출 0회. 입력칸 16px·type=password. 이메일 입력칸 없음
- 틀린 비번(가짜 `auth/invalid-credential`) → 시나리오 3 문구, 입력칸 비움, 마스터 전환 없음, 콘솔 경고 1줄 외 동작 없음. [취소] → 모달 닫힘
- 브라우저 모드: [마스터 로그인] → `signInWithPopup` 1회, 모달 안 뜸
- `grep signInWithRedirect index.html` → 0건 (`REDIRECT_FLAG`·`checkRedirectResult`·`SAFARI_LOGIN_MSG`도 0건)
- 핸디 관리 맨 위 "앱 로그인 비번": providerData에 password 없음 → [설정], 있음 → [비번 변경]. [설정] 저장 후 버튼이 [비번 변경]으로 바뀜, 토스트 "설정했어요"
- 7자 → "비번은 8자 이상이에요", 확인 불일치 → "비번 확인이 달라요", 두 경우 인증 함수 호출 0회
- 변경 시 `auth/requires-recent-login` → 구글 재인증 팝업 후 다시 `updatePassword` 확인. 재인증도 실패하면 안내 후 모달 유지
- 모달을 닫으면 입력칸 비움, localStorage·sessionStorage에 비번 없음
- `firestore.rules` 변경 없음, `python3 brand/check-colors.py` 통과

## 제외 범위 (이번에 안 하는 것)
- 구글 로그인 redirect 고치기 / 인증 도메인 변경
- 마스터 계정을 여러 개로 늘리기
- 회원 로그인 흐름 변경

## 참고
- `index.html` 마스터 로그인(약 1745~1790행: `isStandalone`, `startMasterLogin`, `hostLogin`, `checkRedirectResult`), 핸디 관리 `renderHandis()`(약 2620행)
- 관련 스펙: auth-member-login.md(R6 마스터 로그인·D2), common-topbar-tidy.md(유저영역 배치)
- ⚠️ 앱 비번은 마스터 쓰기 권한 전체를 여는 열쇠다. 다른 곳에서 쓰지 않는 비번을 권장 (안내 문구에 넣지 않아도 됨)
