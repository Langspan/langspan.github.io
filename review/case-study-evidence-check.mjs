// Every visible study-two claim should reconcile against a retained source.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const root = new URL('../', import.meta.url);
const read = p => readFileSync(new URL(p, root),'utf8');
const json = p => JSON.parse(read(p));
const html = read('case-study.html');
const matches = re => [...html.matchAll(re)];
const records = json('marketing/evidence/study-two/landing-trace-v1.json');
const timing = json('marketing/evidence/study-two/trace-timing-v1.json');
const turns = json('marketing/evidence/study-two/landing-turns-v1.json');
const local = json('marketing/evidence/dogfood-2026-12-02-local-v1.json');
const delivery = json('marketing/evidence/dogfood-2026-12-02.json');
const clock = json('marketing/motion/case-study/receipt-clock.json');
const js = read('assets/study-receipt.js');
const counts = pattern => Object.fromEntries(matches(pattern).map(m=>[m[1], Number(m[2])]));
assert.deepEqual(counts(/<li class="study-trace-step" data-trace="([^"]+)" data-count="(\d+)">/g),{
  landings: records.counts.landings,
  promotions: records.counts.unique_promotion_in_first_containing_release,
  paths: records.counts.unique_promotion_with_all_landing_after_images_at_both,
  'check-paths': records.counts.exact_prior_passed_check_and_unique_link_and_all_after_images_at_both
});
const ci = timing.first_containing_tag_tip_ci;
const statuses = counts(/<li data-ci-status="([^"]+)" data-count="(\d+)">/g);
assert.deepEqual(statuses, {
  success:ci.as_of_publication_success,
  failure:ci.as_of_publication_failure,
  unfinished:ci.as_of_publication_unfinished,
  cancelled:ci.as_of_publication_cancelled
});
assert.equal(Object.values(statuses).reduce((a,b)=>a+b,0),ci.exact_tip_runs);
const oneDecimal = n => Number((n/60).toFixed(1));
assert.deepEqual(counts(/class="study-time-item[^"]*" data-timing="([^"]+)" data-minutes="([^"]+)"/g),{
  check: oneDecimal(timing.timing_seconds.passed_check_duration_per_exact_landing.median_s),
  'land-to-promotion': oneDecimal(timing.timing_seconds.land_record_to_promotion_merge_per_linked_landing.median_s),
  'land-to-tag': oneDecimal(timing.timing_seconds.land_record_to_publication_per_linked_landing.median_s)
});
assert.deepEqual(counts(/data-timing="([^"]+)" data-minutes="[^"]+" data-p90="([^"]+)"/g),{
  'land-to-promotion': oneDecimal(timing.timing_seconds.land_record_to_promotion_merge_per_linked_landing.p90_s),
  'land-to-tag': oneDecimal(timing.timing_seconds.land_record_to_publication_per_linked_landing.p90_s)
});
assert.ok(html.includes('p90 '+oneDecimal(timing.timing_seconds.passed_check_duration_per_exact_landing.p90_s)+','),'check p90');
assert.match(html,new RegExp(records.counts.landings+' agent changes'));
assert.match(html,new RegExp(delivery.sample.published_releases+' GitHub releases'));
assert.match(html,new RegExp(''+delivery.example.reported_batched_changes+' reported changes'));
const example = delivery.example;
for(const date of [example.promotion_opened_utc,example.promotion_merged_utc,example.release_pr_merged_utc,example.published_utc])
  assert.ok(html.includes('datetime="'+date+'"'),date+' absent from release receipt');
const outcomes = local.repository_after_migration_timestamp.refusal_settlement.outcomes;
for(const n of [outcomes.retried_admitted,outcomes.moved_on,outcomes.stopped])
  assert.match(html,new RegExp('\\b'+n+'\\b'),'refusal count '+n+' absent');
assert.equal(oneDecimal(timing.timing_seconds.refusal_record_to_retried_admitted_settlement_record.median_s * 60),6.5);
assert.ok(html.includes('6.5 seconds'));
assert.ok(html.includes('13.7 minutes'));
assert.ok(html.includes('<strong>'+(turns.linked_landings_with_explicit_queue_join_to_take.median_ms/60000).toFixed(1)+' minutes</strong>'),'linked queue wait');
assert.ok(html.includes(turns.linked_landings_with_explicit_queue_join_to_take.n+' linked landings that queued'));
assert.ok(html.includes(timing.timing_seconds.refusal_record_to_retried_admitted_settlement_record.n+' admitted retries'));
assert.ok(!/blob\/research\//.test(html),'evidence links must not pin a research branch');
assert.equal((turns.all_explicit_queue_join_to_take.median_ms/60000).toFixed(1),'13.7');
assert.ok(html.includes('54% shorter'));
assert.equal(Math.round(delivery.calculated.observed_median_interval_reduction_pct),54);
assert.ok(html.includes('1.79 times'));
assert.equal(delivery.benchmark_counterexample.langspan_tokens_per_accepted_task_multiplier,1.79);
const source = js.match(/const CLOCK = Object\.freeze\((\{[^\n]+\})\);/);
assert.ok(source,'receipt script must retain its visible clock');
const codeClock = JSON.parse(source[1]);
assert.equal(codeClock.durationMs,clock.duration_ms);
assert.deepEqual(codeClock.beatsMs,clock.beats_ms);
assert.equal(matches(/data-receipt-event="\d+"/g).length,clock.events.length);
for(const id of ['case-receipt','trace-evidence','delivery-signals'])
  assert.equal(matches(new RegExp('id="'+id+'"','g')).length,1,id+' duplicated');
for(const phrase of ['Evidence coverage, not delivery yield','not that the work failed','We don\'t know yet',
  'overlap and can\'t be added','not evidence of a LangSpan speedup',
  'different answers','not a customer benchmark'])
  assert.ok(html.toLowerCase().includes(phrase.toLowerCase()),'missing claim boundary: '+phrase);
console.log('PASS case-study story: public receipt, local refusals, source trace, CI at publication, elapsed time, counterevidence and motion clock');
