import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { prepareBook, rewriteChapterLinks, annotateBook } from '../scripts/build_book.mjs';

test('chapter links stay in book, code and external links remain unchanged', () => {
  const src = [
    'Canonical guide: https://digitalveil.co.uk/guides/01-start/',
    '[Start](https://digitalveil.co.uk/guides/01-start/)',
    '`[literal](https://digitalveil.co.uk/guides/01-start/)`',
    '```md','[example](https://digitalveil.co.uk/guides/01-start/)','```',
    '[Source](https://github.com/example/guide)',
    '[Anchor](https://digitalveil.co.uk/guides/01-start/#details)'
  ].join('\n');
  const out = rewriteChapterLinks(src,new Set(['01-start']));
  assert.match(out,/\[Start\]\(01-start\.md\)/);
  for(const line of src.split('\n').filter(s=>!s.startsWith('[Start]')))assert.ok(out.includes(line));
});
function example(){
  const root=mkdtempSync(join(tmpdir(),'book-test-')),source=join(root,'guides'),work=join(root,'work');
  mkdirSync(source);mkdirSync(work);
  const a={id:'01',slug:'01-start',title:'Start',url:'https://digitalveil.co.uk/guides/01-start/'};
  const b={id:'02',slug:'02-next',title:'Next',url:'https://digitalveil.co.uk/guides/02-next/'};
  const catalogue={version:'2026-12-31.1',guides:[a,b],learning_paths:[{title:'Foundations',summary:'Example',guide_ids:['02','01']}]};
  writeFileSync(join(source,'catalogue.json'),JSON.stringify(catalogue));
  for(const g of [a,b])writeFileSync(join(source,g.slug+'.md'), '# '+g.title+'\n\nCanonical guide: '+g.url+' · Public source: example\n\nText.');
  writeFileSync(join(source,'ai-for-human-flourishing.md'),'# Our principles\n\nTest.');
  return {root,source,work,catalogue};
}
test('book order follows learning paths and includes manifesto',()=>{
  const {root,source,work}=example();
  try {
    const meta=prepareBook(source,work);
    assert.deepEqual(meta.guide_ids,['02','01']);
    const summary=readFileSync(join(work,'src/SUMMARY.md'),'utf8');
    assert.ok(summary.indexOf('02-next.md')<summary.indexOf('01-start.md'));
    assert.ok(summary.includes('ai-for-human-flourishing.md'));
    assert.ok(readFileSync(join(work,'src/01-start.md'),'utf8').includes('Original interactive tutorial'));
  }finally{rmSync(root,{recursive:true,force:true});}
});
test('missing or duplicate learning path chapters fail closed',()=>{
  const {root,source,work,catalogue}=example();
  try {
    catalogue.learning_paths[0].guide_ids=['01','01'];
    writeFileSync(join(source,'catalogue.json'),JSON.stringify(catalogue));
    assert.throws(()=>prepareBook(source,work),/order invalid/);
  }finally{rmSync(root,{recursive:true,force:true});}
});
test('book chapter canonical points to original and metadata stamps version',()=>{
  const root=mkdtempSync(join(tmpdir(),'book-annotation-'));
  try {
    for(const p of ['index.html','01-start.html','print.html'])writeFileSync(join(root,p),'<html><head></head><body></body></html>');
    annotateBook(root,{version:'2026-12-31.1',guide_ids:['01'],chapters:['01-start']});
    assert.match(readFileSync(join(root,'01-start.html'),'utf8'),/href="https:\/\/digitalveil.co.uk\/guides\/01-start\/"/);
    assert.match(readFileSync(join(root,'01-start.html'),'utf8'),/noindex,follow/);
    assert.match(readFileSync(join(root,'index.html'),'utf8'),/href="https:\/\/digitalveil.co.uk\/book\/"/);
    assert.equal(JSON.parse(readFileSync(join(root,'book-version.json'),'utf8')).version,'2026-12-31.1');
  }finally{rmSync(root,{recursive:true,force:true});}
});
