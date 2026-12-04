# 마스터 로그인 비번 전용 + uid 판정
상태: 완료

## 목적 (한 줄)
마스터 로그인을 구글 없이 비번 입력 하나로 통일하고, 마스터 판정을 이메일 인증 여부가 아니라 마스터 계정 uid로 바꿔 "로그인됐는데 마스터 아님" 문제를 없앤다.

## 배경
- auth-master-app-login(작업 큐 12번, PR #18) 배포 후 사용자 보고: 사파리·웹앱 둘 다 "로그인은 되는데 마스터가 아님", 앱 비번은 설정하다 막힘
- 지금 마스터 판정은 클라이언트(`isHost`)·보안 규칙(`isMaster()`) 모두 `email == iamrlgns@gmail.com && email_verified == true`
- 추정 원인: 구글 계정에 비번 로그인 수단을 연결하는 과정에서 계정의 `emailVerified`가 false가 됨 → 클라이언트도 규칙도 마스터로 보지 않고, 구글로 다시 로그인해도 돌아오지 않음
  - 작업자는 마스터 계정으로 실제 로그인할 수 없어(CLAUDE.md 규칙 11) 직접 확인하지 못했다. 원인이 무엇이든 판정을 uid로 바꾸면 `emailVerified` 값과 상관없이 동작한다
- 이 스펙은 auth-master-app-login의 결정 사항 "구글 로그인 유지", "마스터 판정·보안 규칙 변경 없음"을 **대체**한다

## 사용자 시나리오
1. 마스터가 사파리 또는 웹앱에서 [마스터 로그인]을 누르면 → 비번 입력 창이 뜬다(구글 창 없음) → 비번 입력 → 마스터로 로그인되고 홈에 [핸디 관리] 카드가 보인다
2. 비번이 틀리면 → "비번이 맞지 않아요" 안내, 다른 동작 없음
3. 비번을 아직 안 정했거나 잊었으면 → 같은 창의 [비번 재설정 메일]을 누른다 → 마스터 메일함(iamrlgns@gmail.com)으로 Firebase 비번 재설정 메일이 간다 → 메일 링크에서 새 비번을 정한다 → 1번처럼 로그인
4. 마스터가 핸디 관리 맨 위 "마스터 비번" 칸에서 [비번 변경] → 현재 비번·새 비번·새 비번 확인 입력 → "바꿨어요" 토스트
5. 회원(닉네임 로그인)·비로그인 사용자는 지금과 똑같다

## 요구사항
- R1 마스터 로그인은 사파리·웹앱 구분 없이 비번 모달 하나. `signInWithEmailAndPassword(HOST_EMAIL, 비번)`. 아이디(이메일)는 화면에 보이지 않고 입력받지 않는다 (기존 모달 재사용)
- R2 마스터 판정 = 로그인한 사용자의 uid가 마스터 uid와 같음
  - 클라이언트: `MASTER_UID` 상수 추가. `recomputeRole()`의 `isHost`, `createGame()`의 마스터 확인, 비번 저장의 마스터 확인을 모두 uid 비교로 바꾼다. `emailVerified`는 보지 않는다
  - 보안 규칙: `isMaster()` = `signedIn() && request.auth.uid == '<마스터 uid>'`. `isMaster()`를 쓰는 다른 규칙은 그대로
  - `HOST_EMAIL`은 로그인 아이디·재설정 메일 주소로만 남긴다
- R3 비번 모달에 [비번 재설정 메일] 버튼: `auth.sendPasswordResetEmail(HOST_EMAIL)` → 성공 시 "마스터 메일함으로 재설정 메일을 보냈어요" 안내. 너무 자주 누르면 Firebase가 막으므로 오류 시 "잠시 후 다시 해 주세요"
- R4 핸디 관리 "앱 로그인 비번" 섹션 → "마스터 비번" 섹션으로 바꾸고 [비번 변경]만 둔다
  - 현재 비번으로 재인증(`reauthenticateWithCredential(EmailAuthProvider.credential(HOST_EMAIL, 현재 비번))`) 후 `updatePassword(새 비번)`
  - 새 비번 규칙: 8자 이상, 확인과 일치. 비번은 화면·콘솔·저장소 어디에도 남기지 않는다
- R5 구글 로그인 코드 삭제: `signInWithPopup`, `GoogleAuthProvider`, `reauthenticateWithPopup`, `linkWithCredential`, `isStandalone()` 분기, `hasAppPassword()`
  - 계정에 이미 연결된 구글 로그인 수단은 건드리지 않는다(연결 해제 안 함)
- R6 `firestore.rules`의 `isMaster()`를 R2대로 바꿔 같은 PR에 포함한다. 콘솔 게시는 사용자가 한다(아래 수동 작업)
- R7 안내 문구 변경: 기존 `APP_PW_WRONG_MSG`("…사파리에서 구글 로그인 후 핸디 관리에서 설정해요")는 시나리오 2 문구로 바꾼다

## 결정 사항 (채팅에서 정한 것)
- 마스터 로그인은 구글 연동 없이 비번 입력으로만 한다 (2026-12-04 사용자 제안·선택)
- 스펙 초안을 먼저 올리고, 사용자가 확정하면 구현한다 (2026-12-04 사용자 선택)
- 새 비번 최소 길이는 8자 (기존 앱 비번과 같음, 2026-12-04 사용자 결정. 작업자 제안 12자는 채택 안 함)
- [비번 재설정 메일] 버튼은 로그인 창에 둔다. 누가 눌러도 메일은 마스터 메일함으로만 간다 (2026-12-04 사용자 확정)
- 핸디 관리에 "마스터 비번" [비번 변경] 칸을 둔다 (R4, 2026-12-04 사용자 확정)

## 사용자 수동 작업 (작업자는 못 함)
1. **마스터 uid 확인**: Firebase 콘솔 → Authentication → 사용자 → iamrlgns@gmail.com 줄의 "사용자 UID" 값. 작업자는 기존 모임 문서의 `hostUid`(마스터가 만들 때 저장된 uid)에서 같은 값을 찾아 PR에 적고, 사용자는 두 값이 같은지 확인한다
2. **보안 규칙 게시**: Firebase 콘솔 → Firestore Database → 규칙 → PR의 `firestore.rules` 내용으로 바꾸고 [게시]. 규칙을 먼저 게시해도 지금 화면은 깨지지 않으므로 **게시 → 머지** 순서를 권장
3. **처음 비번 정하기**: 머지 후 [마스터 로그인] → [비번 재설정 메일] → 메일 링크에서 비번 설정 → 로그인. 메일이 안 오면 콘솔 → Authentication → 사용자 → 해당 줄 ⋮ → "비밀번호 재설정"으로도 같은 메일을 보낼 수 있다

## 완료 조건 (Claude Code가 스스로 검증할 기준)
- [x] 브라우저 모드·웹앱 흉내 모두 [마스터 로그인] → 비번 모달, 구글 호출 0회 (375px 스크린샷)
- [x] `grep -E "signInWithPopup|GoogleAuthProvider|reauthenticateWithPopup|linkWithCredential|isStandalone" index.html` 결과 없음
- [x] uid가 `MASTER_UID`인 가짜 사용자(`emailVerified: false`)로 흉내 → 마스터 화면([핸디 관리]·[+ 새 모임])이 보인다
- [x] 이메일은 `HOST_EMAIL`이지만 uid가 다른 가짜 사용자 → 마스터 아님
- [x] 틀린 비번(가짜 오류) → 시나리오 2 문구, 마스터 전환 없음
- [x] [비번 재설정 메일] → `sendPasswordResetEmail(HOST_EMAIL)` 1회 호출(가짜 함수로 확인), 안내 문구 표시
- [x] [비번 변경]: 길이 미달·확인 불일치 → 저장 안 함, 인증 함수 호출 0회 / 정상 → 재인증 후 `updatePassword` 순서로 호출
- [x] `firestore.rules`의 `isMaster()`가 uid 비교이고 `email_verified`를 보지 않음
- [x] `python3 brand/check-colors.py` 통과
- [~] 실기기: 규칙 게시 → 재설정 메일로 비번 설정 → 사파리·웹앱에서 비번 로그인 → 새 모임·핸디 관리가 된다 (사용자 확인 — 작업자는 마스터 계정으로 실제 로그인하지 않는다)

### 검증 메모 (2026-12-04, feature/master-password-only)
- 375px 헤드리스 Chrome. 인증 함수(`signInWithEmailAndPassword`·`sendPasswordResetEmail`·`reauthenticateWithCredential`·`updatePassword`)는 가짜로 바꿔 실제 요청 없음, 마스터는 브라우저 안의 가짜 사용자로 흉내, Firestore 쓰기 차단
- 브라우저 모드·웹앱 흉내(`navigator.standalone` true) 모두 [마스터 로그인] → 비번 창, 구글 호출 0회. 입력칸 16px·type=password
- `grep -E "signInWithPopup|GoogleAuthProvider|reauthenticateWithPopup|linkWithCredential|isStandalone" index.html` → 0건
- uid = `MASTER_UID`, `emailVerified: false` → `isHost` true, 홈에 [핸디 관리] 카드·마스터 라벨, 모임 기록에 [+ 새 모임]
- 이메일 = `HOST_EMAIL`, `emailVerified: true`, uid 다름 → 마스터 아님, [+ 새 모임] 숨김, `createGame()` → "마스터만 새 모임을 만들 수 있어요."
- 틀린 비번(가짜 `auth/invalid-credential`) → "비번이 맞지 않아요", 마스터 전환 없음
- [비번 재설정 메일] → `sendPasswordResetEmail(HOST_EMAIL)` 1회, "마스터 메일함으로 재설정 메일을 보냈어요"
- [비번 변경]: 현재 비번 비움 / 7자 / 확인 불일치 → 각각 안내, 인증 함수 0회. 정상 → `reauthenticateWithCredential` → `updatePassword` 순서, "바꿨어요" 토스트, 입력칸 비움. 현재 비번 틀림 → "현재 비번이 맞지 않아요", 창 유지
- localStorage·sessionStorage에 비번 없음, `python3 brand/check-colors.py` 통과
- 마스터 uid는 작업자가 확인하지 못했다(모임 문서는 마스터·승인 회원만 읽을 수 있음) → 사용자가 콘솔(Authentication → 사용자)에서 확인한 값을 `MASTER_UID`·`isMaster()`에 넣음

## 제외 범위 (이번에 안 하는 것)
- 마스터 계정에서 구글 로그인 수단 연결 해제
- 마스터를 여러 명으로 늘리기
- 회원 로그인 흐름 변경
- 재설정 메일 문구·디자인 변경(Firebase 기본 메일 사용)

## 참고
- `index.html`: `HOST_EMAIL`(약 1784행), 마스터 로그인·비번 모달(약 1795~1860행), `recomputeRole()`(약 1867행), `createGame()`(약 2323행), 앱 로그인 비번(약 2643~2695행)
- `firestore.rules`: `isMaster()`(21~26행)
- 관련 스펙: auth-master-app-login.md(이 스펙이 결정 일부 대체), auth-member-login.md
- ⚠️ 보안은 이 비번 하나에 달려 있다. 다른 곳에서 쓰지 않는 긴 비번을 권장. 틀린 비번 연속 입력은 Firebase가 잠시 막는다(`auth/too-many-requests`)
