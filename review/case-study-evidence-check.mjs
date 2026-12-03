// Guard visible research figures against accidental divergence from frozen study-two data.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const root = new URL('../marketing/evidence/study-two/', import.meta.url);
const trace = JSON.parse(readFileSync(new URL('landing-trace-v1.json', root), 'utf8'));
const timing = JSON.parse(readFileSync(new URL('trace-timing-v1.json', root), 'utf8'));
const page = readFileSync(new URL('../case-study.html', import.meta.url), 'utf8');
const matches = pattern => [...page.matchAll(pattern)];
const readCounts = pattern => Object.fromEntries(matches(pattern).map(m => [m[1], Number(m[2])]));

assert.deepEqual(readCounts(/<li class="study-trace-step" data-trace="([^"]+)" data-count="(\d+)">/g), {
  landings: trace.counts.landings,
  promotions: trace.counts.unique_promotion_in_first_containing_release,
  paths: trace.counts.unique_promotion_with_all_landing_after_images_at_both,
  'check-paths': trace.counts.exact_prior_passed_check_and_unique_link_and_all_after_images_at_both
});

const ci = timing.first_containing_tag_tip_ci;
const outcomes = readCounts(/<li data-ci-status="([^"]+)" data-count="(\d+)">/g);
assert.deepEqual(outcomes, {
  success: ci.as_of_publication_success,
  failure: ci.as_of_publication_failure,
  unfinished: ci.as_of_publication_unfinished,
  cancelled: ci.as_of_publication_cancelled
});
assert.equal(Object.values(outcomes).reduce((a, b) => a + b, 0), ci.exact_tip_runs);

const toMinutes = s => Number((s / 60).toFixed(1));
assert.deepEqual(readCounts(/<li class="study-time-item" data-timing="([^"]+)" data-minutes="([^"]+)">/g), {
  check: toMinutes(timing.timing_seconds.passed_check_duration_per_exact_landing.median_s),
  'land-to-promotion': toMinutes(timing.timing_seconds.land_record_to_promotion_merge_per_linked_landing.median_s),
  'land-to-tag': toMinutes(timing.timing_seconds.land_record_to_publication_per_linked_landing.median_s)
});

for (const name of ['trace-evidence', 'delivery-signals']) {
  assert.equal(matches(new RegExp('id="' + name + '"', 'g')).length, 1, name + ' must have one unique ID');
}
assert.match(page, /Evidence coverage, not delivery yield/);
assert.match(page, /separate samples and overlapping windows/);
assert.match(page, /not independent observations or evidence of a LangSpan speedup/);
console.log('PASS study-two case-study visuals reconcile with the frozen evidence');
