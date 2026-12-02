import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {statSync} from 'node:fs';
import {fileURLToPath} from 'node:url';

// Check the committed deliverables, not just the source renderer.
function mediaPath(name) {
 return fileURLToPath(new URL('../assets/product/'+name,import.meta.url));
}
function probe(path) {
 return JSON.parse(execFileSync('ffprobe',[
  '-v','error','-show_entries','format=duration:stream=codec_type,width,height,r_frame_rate',
  '-of','json',path
 ],{encoding:'utf8'}));
}
function frameHash(path,seconds) {
 return execFileSync('ffmpeg',[
  '-hide_banner','-v','error','-ss',String(seconds),'-i',path,
  '-frames:v','1','-f','md5','-'
 ],{encoding:'utf8'}).trim();
}
for (const [cut,width,height] of [['desktop',1280,720],['mobile',720,900]]) {
 const prefix='dashboard-story-'+cut;
 const poster=mediaPath(prefix+'.webp');
 assert.ok(statSync(poster).size>1000,'missing '+cut+' poster');
 const still=probe(poster).streams.find(s=>s.codec_type==='video');
 assert.deepEqual([still.width,still.height],[width,height],cut+' poster size');
 for (const ext of ['webm','mp4']) {
  const path=mediaPath(prefix+'.'+ext);
  const size=statSync(path).size;
  assert.ok(size>1000 && size<2_000_000,cut+' '+ext+' is missing or oversized');
  const info=probe(path);
  assert.equal(info.streams.length,1,cut+' '+ext+' is silent and has one video stream');
  const video=info.streams[0];
  assert.deepEqual([video.codec_type,video.width,video.height,video.r_frame_rate],
   ['video',width,height,'24/1'],cut+' '+ext+' stream properties');
  assert.ok(Math.abs(Number(info.format.duration)-21)<0.08,cut+' '+ext+' duration');
  const hashes=[2,7,13,19].map(t=>frameHash(path,t));
  assert.equal(new Set(hashes).size,4,cut+' '+ext+' has four distinct story scenes');
 }
}
console.log('PASS: desktop and mobile WebM, MP4, and posters; 21 s; 24 fps; silent; four decoded story scenes per video');
