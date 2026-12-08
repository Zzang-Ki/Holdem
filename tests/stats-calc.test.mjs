// 개인 통계 계산 검증 (specs/ledger-personal-stats.md 완료 조건)
// 실행: node tests/stats-calc.test.mjs  — 설치할 것 없음, Firestore에 붙지 않음
// index.html에서 계산 코드(uid ~ computeStats)를 그대로 꺼내 실행한다 → 화면과 같은 함수를 검증
import { readFileSync } from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';

const html = readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const start = html.indexOf('function uid()');
const end = html.indexOf('// ===== 토스트 =====');
assert.ok(start > 0 && end > start, 'index.html에서 계산 코드 구간을 찾지 못함');
const ctx = {};
vm.createContext(ctx);
vm.runInContext(html.slice(start, end) + '\nthis.api = { computeStats, normalizeState, sessionCheck, fmtSignedMan };', ctx);
const { computeStats, normalizeState, fmtSignedMan } = ctx.api;

const M = 10000; // 만
const HANDI = { 짱기: 'h-jk', 민수: 'h-ms', 지훈: 'h-jh', 현우: 'h-hw', 태영: 'h-ty' };
// rows: { 이름: [바인(만), 남은 칩(만) | null] }
function room(date, sessions, opts = {}) {
  const names = [...new Set(sessions.flatMap(s => Object.keys(s.rows)))];
  const participants = names.map((n, i) => ({ id: 'p' + i, name: n, handiId: (opts.unlinked || []).includes(n) ? null : HANDI[n] }));
  const pid = n => participants.find(p => p.name === n).id;
  const st = normalizeState({
    date, participants, expenses: [{ id: 'e1', name: '대관료', amount: 8 * M, payerId: pid(names[0]) }],
    sessions: sessions.map((s, i) => ({
      id: 's' + i, name: s.name || '세션 ' + (i + 1),
      players: Object.keys(s.rows).map(pid),
      dealer: s.dealer ? pid(s.dealer) : null,
      entries: Object.fromEntries(Object.entries(s.rows).map(([n, [b, r]]) => [pid(n), { buyin: b * M, remain: r === null ? null : r * M }]))
    }))
  });
  return { id: date, state: st };
}
// ledger-meeting-session.md 검증 케이스
const S1 = { dealer: '태영', rows: { 짱기: [30, 45], 민수: [100, 210], 지훈: [120, 45], 현우: [70, 15], 태영: [0, 5] } };
const S2 = { dealer: '현우', rows: { 짱기: [20, 40], 민수: [20, 10], 태영: [40, 25], 현우: [0, 5] } };

const byName = (res, n) => res.rows.find(r => r.name === n);
const man = v => fmtSignedMan(v);
let passed = 0;
function test(name, fn) {
  try { fn(); passed++; console.log('✓', name); }
  catch (e) { console.error('✗', name, '\n ', e.message); process.exitCode = 1; }
}

test('검증 케이스 — 민수', () => {
  const x = byName(computeStats([room('2026-11-28', [S1, S2])], null), '민수');
  assert.equal(x.rooms, 1); assert.equal(x.sessions, 2);
  assert.equal(x.plusSessionRate, 50); assert.equal(x.plusSessions, 1);
  assert.equal(x.plusRoomRate, 100); assert.equal(x.plusRooms, 1); assert.equal(x.playRooms, 1);
  assert.equal(man(x.bestSession.value), '+55만'); assert.equal(x.bestSession.name, '세션 1');
  assert.equal(man(x.bestRoom.value), '+50만'); assert.equal(man(x.pnl), '+50만');
  assert.equal(x.dealerCount, 0); // 딜러 타일 없음
});
test('검증 케이스 — 짱기', () => {
  const x = byName(computeStats([room('2026-11-28', [S1, S2])], null), '짱기');
  assert.equal(x.sessions, 2); assert.equal(x.plusSessionRate, 100);
  assert.equal(man(x.bestSession.value), '+10만'); assert.equal(man(x.bestRoom.value), '+17.5만');
  assert.equal(man(x.pnl), '+17.5만');
});
test('검증 케이스 — 태영', () => {
  const x = byName(computeStats([room('2026-11-28', [S1, S2])], null), '태영');
  assert.equal(x.sessions, 1); assert.equal(x.plusSessionRate, 0); assert.equal(x.plusRoomRate, 0);
  assert.equal(x.bestSession, null); assert.equal(x.bestRoom, null); // "—"
  assert.equal(man(x.pnl), '−7.5만'); assert.equal(x.dealerCount, 1); assert.equal(man(x.dealerFee), '+2.5만');
});
test('검증 케이스 — 현우·지훈', () => {
  const res = computeStats([room('2026-11-28', [S1, S2])], null);
  const h = byName(res, '현우'), j = byName(res, '지훈');
  assert.equal(h.sessions, 1); assert.equal(man(h.pnl), '−27.5만');
  assert.equal(h.dealerCount, 1); assert.equal(man(h.dealerFee), '+2.5만');
  assert.equal(man(j.pnl), '−37.5만');
});
test('마스터 검증 줄 — 합계 0원', () => {
  const res = computeStats([room('2026-11-28', [S1, S2])], null);
  assert.equal(Math.round(res.total), 0); assert.equal(res.diffSessions, 0);
});
test('세션 1의 지훈을 40으로 → ⚠ 합계 −2.5만, 불일치 1개', () => {
  const s1 = { dealer: '태영', rows: { ...S1.rows, 지훈: [120, 40] } };
  const res = computeStats([room('2026-11-28', [s1, S2])], null);
  assert.equal(man(Math.round(res.total)), '−2.5만'); assert.equal(res.diffSessions, 1);
  assert.equal(man(byName(res, '지훈').pnl), '−40만'); // 불일치 세션도 통계에 들어간다
});
test('미입력 세션은 통계에 안 들어간다', () => {
  const s1 = { dealer: '태영', rows: { ...S1.rows, 지훈: [120, null] } };
  const res = computeStats([room('2026-11-28', [s1, S2])], null);
  const m = byName(res, '민수');
  assert.equal(m.sessions, 1); assert.equal(man(m.pnl), '−5만'); assert.equal(m.bestSession, null);
  assert.equal(byName(res, '지훈'), undefined); // 세션 1에만 있던 지훈은 참가 모임 0
  assert.equal(byName(res, '태영').dealerCount, 0);
  assert.equal(Math.round(res.total), 0);
});
test('연도 필터 — 그 해 모임만 계산', () => {
  const rooms = [room('2026-11-28', [S1, S2]), room('2025-12-20', [{ rows: { 민수: [50, 20], 짱기: [50, 80] } }])];
  const all = computeStats(rooms, null), y25 = computeStats(rooms, 2025), y26 = computeStats(rooms, 2026);
  assert.deepEqual([...all.years], [2026, 2025]);
  assert.equal(byName(all, '민수').rooms, 2); assert.equal(man(byName(all, '민수').pnl), '+35만');
  assert.equal(byName(y25, '민수').rooms, 1); assert.equal(man(byName(y25, '민수').pnl), '−15만');
  assert.equal(byName(y25, '태영'), undefined);
  assert.equal(man(byName(y26, '민수').pnl), '+50만');
  assert.equal(byName(all, '짱기').bestRoom.date, '2026-11-28'); // +17.5만 > +15만
});
test('최고 값 동점이면 이른 날짜', () => {
  const rooms = [room('2026-03-01', [{ rows: { 민수: [10, 30], 짱기: [30, 10] } }]), room('2026-01-10', [{ rows: { 민수: [10, 30], 짱기: [30, 10] } }])];
  const x = byName(computeStats(rooms, null), '민수');
  assert.equal(x.bestSession.date, '2026-01-10'); assert.equal(x.bestRoom.date, '2026-01-10');
});
test('연결 안 된 옛 참가자는 이름별로 묶인다 (handiId 없음)', () => {
  const rooms = [room('2026-11-28', [S1, S2], { unlinked: ['지훈'] }), room('2026-10-01', [{ rows: { 지훈: [10, 20], 민수: [20, 10] } }], { unlinked: ['지훈'] })];
  const res = computeStats(rooms, null);
  const j = res.rows.filter(r => r.name === '지훈');
  assert.equal(j.length, 1); assert.equal(j[0].handiId, null); assert.equal(j[0].rooms, 2);
  assert.equal(man(j[0].pnl), '−32.5만'); assert.equal(Math.round(res.total), 0);
});
test('비율 분모 0이면 null("—"), 딜러만 본 모임도 참가 모임으로 센다', () => {
  const res = computeStats([room('2026-11-28', [{ dealer: '태영', rows: { 민수: [10, 5], 태영: [0, 5] } }])], null);
  const t = byName(res, '태영');
  assert.equal(t.rooms, 1); assert.equal(t.sessions, 0); assert.equal(t.plusSessionRate, null); assert.equal(t.plusRoomRate, null);
  assert.equal(t.pnl, 0); assert.equal(t.dealerCount, 1);
});

console.log(`\n${passed}개 통과` + (process.exitCode ? ' — 실패 있음' : ''));
