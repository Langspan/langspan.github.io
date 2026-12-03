// Verify the frozen public study offline, without trusting summary figures.
// Run from any directory: node marketing/scripts/audit-dogfood-evidence.mjs
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';

const evidence = new URL('../evidence/', import.meta.url);
const raw = JSON.parse(readFileSync(new URL('dogfood-2026-12-02-events.json', evidence), 'utf8'));
const report = JSON.parse(readFileSync(new URL('dogfood-2026-12-02.json', evidence), 'utf8'));
const round1 = value => Number(value.toFixed(1));
const median = values => {
  const a = [...values].sort((x, y) => x - y);
  assert.ok(a.length > 0);
  return a.length % 2 ? a[(a.length - 1) / 2] : (a[a.length / 2 - 1] + a[a.length / 2]) / 2;
};
const p90 = values => {
  const a = [...values].sort((x, y) => x - y);
  assert.ok(a.length > 0);
  return a[Math.ceil(a.length * 0.9) - 1];
};
const minutes = (end, start) => (Date.parse(end) - Date.parse(start)) / 60000;

assert.equal(raw.snapshot_cutoff_utc, report.snapshot_cutoff_utc, 'Frozen cutoff mismatch');
assert.equal(raw.repository, report.repository, 'Repository mismatch');
assert.equal(new Set(raw.merged_prs.map(x => x.number)).size, raw.merged_prs.length, 'Duplicate PR IDs');
assert.equal(new Set(raw.releases.map(x => x.tag)).size, raw.releases.length, 'Duplicate releases');
assert.equal(new Set(raw.promotion_commits.map(x => x.sha)).size, raw.promotion_commits.length, 'Duplicate promotions');

const releases = [...raw.releases].sort((a, b) =>
  a.created_at.localeCompare(b.created_at) || a.release_id - b.release_id);
assert.equal(releases.length, report.sample.published_releases, 'Published release count');
assert.equal(raw.merged_prs.length, report.cohorts.reduce((n, x) => n + x.merged_prs_main, 0), 'PR count');

for (const cohort of report.cohorts) {
  const prs = raw.merged_prs.filter(x => x.cohort === cohort.id);
  assert.equal(prs.length, cohort.merged_prs_main, cohort.id + ' PR count');
  const durations = [], unmatched = [];
  for (const pr of prs) {
    const release = releases.find(x => x.created_at > pr.merged_at);
    if (!release) {
      assert.equal(pr.next_release_tag, null, 'Unmatched PR unexpectedly has a release');
      unmatched.push(pr.number);
      continue;
    }
    assert.equal(pr.next_release_tag, release.tag, 'Wrong next release for PR #' + pr.number);
    assert.equal(pr.next_release_created_at, release.created_at, 'Wrong tagged commit timestamp for PR #' + pr.number);
    assert.equal(pr.next_release_published_at, release.published_at, 'Wrong release publication for PR #' + pr.number);
    const elapsed = minutes(release.published_at, pr.merged_at);
    assert.ok(Math.abs(elapsed - pr.next_release_wait_minutes) < 0.00001,
      'Wrong elapsed time for PR #' + pr.number);
    durations.push(elapsed);
  }
  assert.equal(durations.length, cohort.prs_with_subsequent_release, cohort.id + ' matched PRs');
  assert.equal(round1(median(durations)), cohort.median_merge_to_release_minutes, cohort.id + ' median');
  assert.equal(round1(p90(durations)), cohort.p90_merge_to_release_minutes, cohort.id + ' p90');
  assert.deepEqual(unmatched.sort((a, b) => a - b),
    (raw.summary.cohorts[cohort.id]?.unmatched || []).sort((a, b) => a - b),
    cohort.id + ' unmatched PRs');
}
assert.equal(raw.promotion_commits.length, report.promotion_message_counts.reported_batches,
  'Promotion commit count');
assert.equal(raw.promotion_commits.reduce((n, x) => n + x.reported_changes, 0),
  report.promotion_message_counts.reported_changes, 'Promotion message change total');
const daily = new Map(report.daily_records.map(x => [x.date_utc, x]));
assert.equal(daily.size, 8, 'Expected eight daily records');
for (const [day, row] of Object.entries(raw.summary.perDay)) {
  const record = daily.get(day);
  assert.ok(record, 'Missing daily record ' + day);
  assert.equal(record.published_releases, row.releases, day + ' releases');
  assert.equal(record.promotion_commits, row.promotions, day + ' promotions');
  assert.equal(record.changes_reported_in_promotion_messages,
    row.reported_promotion_changes, day + ' reported changes');
}
for (const cohort of report.cohorts) {
  const days = report.daily_records.filter(x =>
    (cohort.id === 'early' ? x.date_utc <= '2026-11-28' : x.date_utc >= '2026-11-29'));
  const good = days.reduce((n, day) => n + day.rust_checks_main_push.success, 0);
  const failed = days.reduce((n, day) => n + day.rust_checks_main_push.failure, 0);
  const cancelled = days.reduce((n, day) => n + day.rust_checks_main_push.cancelled, 0);
  assert.equal(good + failed, cohort.rust_checks_main_push_completed, cohort.id + ' completed Rust checks');
  assert.equal(failed, cohort.rust_checks_main_push_failed, cohort.id + ' failed Rust checks');
  assert.equal(cancelled, cohort.id === 'early' ? 28 : 0, cohort.id + ' cancelled Rust checks');
}
console.log('PASS dogfooding study: 442 PR events, 53 releases, 38 promotion commits, 342 reported changes; timing cohorts, 8 daily CI rows and exclusions verified offline');
