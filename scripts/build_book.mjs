import { readFileSync, writeFileSync, mkdirSync, mkdtempSync, rmSync, cpSync, existsSync, readdirSync } from 'node:fs';
import { resolve, join } from 'node:path';
import { tmpdir } from 'node:os';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { pathToFileURL } from 'node:url';

const VERSION = '0.5.4';
const RELEASES = {
  'linux-x64': ['x86_64-unknown-linux-gnu','3f28de05dafca9d0f2eab99c662116b0e37b89b1d96a08f8f430b9eeae958cd7'],
  'linux-arm64': ['aarch64-unknown-linux-musl','753e5c5c363ee8a56972344dcf91466f005a51db84a7aeffe427ae3ef83d6d44'],
  'darwin-x64': ['x86_64-apple-darwin','a47d7bf0d5d670cff9ee6cce95537cbeb62dc10704d9e7131ffbd13e2b59a5de'],
  'darwin-arm64': ['aarch64-apple-darwin','03e8a6d8b13a2971e0b3280affd03b388373c1485e26f73407c3a76b0b1838df'],
};
const ORIGIN = 'https://digitalveil.co.uk';
const read = p => readFileSync(p,'utf8');
const write = (p,s) => writeFileSync(p,s,'utf8');
const safeSlug = x => typeof x === 'string' && /^[a-z0-9-]+$/.test(x);
function sourceFile(source, slug) {
  if (!safeSlug(slug)) throw new Error('Invalid chapter slug: '+slug);
  const flat = join(source,slug+'.md');
  const nested = join(source,slug,'README.md');
  if (existsSync(flat)) return flat;
  if (existsSync(nested)) return nested;
  throw new Error('Missing canonical chapter '+slug);
}

// Rewire exact chapter links to keep book readers in the book. Avoid fenced
// examples, inline code, URLs with fragments, and external download links.
export function rewriteChapterLinks(markdown, slugs) {
  let fence = null;
  return markdown.split('\n').map(line => {
    const marker = line.match(/^\s*(`{3,}|~{3,})/);
    if (marker) {
      if (!fence) fence = marker[1][0];
      else if (fence === marker[1][0]) fence = null;
      return line;
    }
    if (fence || line.startsWith('Canonical guide:') || line.startsWith('Canonical:')) return line;
    return line.split(/(`[^`]*`)/g).map((part,i) => i%2 ? part : part.replace(
      /\]\(https:\/\/digitalveil\.co\.uk\/guides\/([a-z0-9-]+)\/\)/g,
      (all, slug) => slugs.has(slug) ? ']('+slug+'.md)' : all
    )).join('');
  }).join('\n');
}

export function prepareBook(source, work) {
  const cat = JSON.parse(read(join(source,'catalogue.json')));
  if (!/^\d{4}-\d{2}-\d{2}\.\d+$/.test(cat.version)) throw new Error('Invalid catalogue version');
  const guides = cat.guides;
  const paths = cat.learning_paths;
  const byId = new Map(guides.map(g=>[g.id,g]));
  const ids = paths.flatMap(p=>p.guide_ids);
  if (ids.length!==guides.length || byId.size!==guides.length ||
      new Set(ids).size!==ids.length || ids.some(id=>!byId.has(id))) throw new Error('Catalogue chapter order invalid');
  const slugs = new Set(guides.map(g=>g.slug));
  if(slugs.size!==guides.length||[...slugs].some(s=>!safeSlug(s)))throw new Error('Invalid chapter slugs');
  slugs.add('ai-for-human-flourishing');
  const src = join(work,'src');
  mkdirSync(src,{recursive:true});
  write(join(work,'book.toml'), `[book]\ntitle = "Digital Veil · The AI Engineering Handbook"\nauthors = ["Digital Veil"]\nlanguage = "en"\nsrc = "src"\n\n[output.html]\ndefault-theme = "light"\npreferred-dark-theme = "navy"\nsite-url = "/book/"\ngit-repository-url = "https://github.com/alexanderkustov/guides"\nadditional-css = ["book.css"]\n`);
  write(join(work,'book.css'),`.light { --bg: #fffcf5; --fg: #262320; --sidebar-bg: #f5efe4; --sidebar-fg: #262320; --links: #715020; }\n:root { --content-max-width: 760px; --sidebar-width: 320px; }\n .content main { font-size: 1.9rem; line-height: 1.7; overflow-wrap: anywhere; }\n.content main pre { font-size: 1.6rem; line-height: 1.6; overflow-x: auto; }\n.content main img { max-width: 100%; height: auto; }\n.content main :focus-visible { outline: 3px solid currentColor; outline-offset: 3px; }\n.book-accessibility-link { margin-top: 3rem; border-top: 1px solid var(--sidebar-fg); padding-top: 1rem; }\n`);
  const intro = '# The AI Engineering Handbook\n\n'+
    'Learn AI without subscription dependency or vendor lock-in. A practical, searchable book of '+guides.length+' free lessons, generated from the same Markdown as the original tutorials.\n\n'+
    '**Edition '+cat.version+'** · [Original tutorials]('+ORIGIN+'/guides/) · [Open source repository](https://github.com/alexanderkustov/guides)\n\n'+
    '## Choose a learning path\n\n'+paths.map(p=>' - **'+p.title+'** — '+p.summary+' [Start reading]('+byId.get(p.guide_ids[0]).slug+'.md)').join('\n')+
    '\n\nRead the [statement of principles](ai-for-human-flourishing.md). The book follows the maintained lesson order. The original tutorial links preserve downloadable examples and interactive demonstrations.\n\n'+
    '## How to use this edition\n\nUse the sidebar or search, navigate with the arrow keys, and choose a light or dark theme. Code examples remain linked to the original source and tests. This edition is built with [mdBook](https://rust-lang.github.io/mdBook/), a free open-source documentation book builder. No GitBook account or subscription is required.\n';
  write(join(src,'intro.md'),intro);
  const summary=['# Summary','','[Introduction](intro.md)','[AI for human flourishing](ai-for-human-flourishing.md)',''];
  for(const p of paths) {
    summary.push('# '+p.title,'');
    for(const id of p.guide_ids) {
      const g=byId.get(id);
      if (!safeSlug(g.slug) || /[\r\n\[\]]/.test(g.title)) throw new Error('Invalid chapter metadata');
      summary.push('- ['+g.title+']('+g.slug+'.md)');
      const original=read(sourceFile(source,g.slug));
      const expected=ORIGIN+'/guides/'+g.slug+'/';
      if(g.url!==expected || !original.includes('Canonical guide: '+expected))throw new Error('Chapter canonical mismatch '+g.slug);
      const book= rewriteChapterLinks(original,slugs);
      write(join(src,g.slug+'.md'),book.replace(/^(# .+)$/m,'$1\n\n[Original interactive tutorial]('+g.url+')'));
    }
    summary.push('');
  }
  const statement=read(sourceFile(source,'ai-for-human-flourishing'));
  write(join(src,'ai-for-human-flourishing.md'),rewriteChapterLinks(statement,slugs));
  write(join(src,'SUMMARY.md'),summary.join('\n'));
  return {version:cat.version,guide_ids:ids,chapters:ids.map(id=>byId.get(id).slug)};
}

function installMdBook(work) {
  if(process.env.MDBOOK_BIN) {
    const local = resolve(process.env.MDBOOK_BIN);
    if (execFileSync(local,['--version'],{encoding:'utf8'}).trim()!=='mdbook v'+VERSION) throw new Error('MDBOOK_BIN must match pinned '+VERSION);
    return local;
  }
  const spec = RELEASES[process.platform+'-'+process.arch];
  if(!spec)throw new Error('Install mdBook '+VERSION+' and set MDBOOK_BIN on this platform.');
  const [target,digest]=spec;
  const archive=join(work,'mdbook.tar.gz');
  const tools=join(work,'tools');
  mkdirSync(tools);
  const url='https://github.com/rust-lang/mdBook/releases/download/v'+VERSION+'/mdbook-v'+VERSION+'-'+target+'.tar.gz';
  execFileSync('curl',['-fsSL','--retry','2','--max-time','90',url,'-o',archive],{stdio:'inherit'});
  if(createHash('sha256').update(readFileSync(archive)).digest('hex')!==digest)throw new Error('mdBook archive checksum mismatch');
  execFileSync('tar',['-xzf',archive,'-C',tools,'mdbook']);
  const binary=join(tools,'mdbook');
  if(execFileSync(binary,['--version'],{encoding:'utf8'}).trim()!=='mdbook v'+VERSION)throw new Error('Unexpected mdBook version');
  return binary;
}

export function annotateBook(output, meta) {
  const canonicals = new Map(meta.chapters.map(slug=>[slug+'.html',ORIGIN+'/guides/'+slug+'/']));
  canonicals.set('ai-for-human-flourishing.html',ORIGIN+'/guides/ai-for-human-flourishing/');
  for(const name of readdirSync(output).filter(p=>p.endsWith('.html'))) {
    const p=join(output,name);
    const html=read(p);
    const canonical=canonicals.get(name)||ORIGIN+'/book/';
    const noindex=canonicals.has(name)||name==='print.html'||name==='404.html';
    if(!html.includes('</head>'))throw new Error('Book HTML missing head '+name);
    write(p,html.replace('</main>','<p class="book-accessibility-link"><a href="https://digitalveil.co.uk/accessibility/">Accessibility and feedback</a></p></main>').replace('</head>',`<link rel="canonical" href="${canonical}">\n${noindex?'<meta name="robots" content="noindex,follow">\n':''}</head>`));
  }
  write(join(output,'book-version.json'),JSON.stringify({...meta,builder:'mdBook '+VERSION},null,2)+'\n');
}

export function buildBook(source, destination){
  const work=mkdtempSync(join(tmpdir(),'digitalveil-book-'));
  try {
    const meta=prepareBook(source,work);
    const exe=installMdBook(work);
    const output=join(work,'finished');
    execFileSync(exe,['build',work,'--dest-dir',output],{stdio:'inherit'});
    annotateBook(output,meta);
    if(!existsSync(join(output,'index.html'))||meta.chapters.some(slug=>!existsSync(join(output,slug+'.html'))))throw new Error('Incomplete book output');
    if(existsSync(destination)){
      if(!existsSync(join(destination,'book-version.json')))throw new Error('Refusing to replace a non-generated book directory');
      rmSync(destination,{recursive:true});
    }
    mkdirSync(destination,{recursive:true});
    cpSync(output,destination,{recursive:true});
    console.log('Built book edition '+meta.version+' with '+meta.chapters.length+' lessons at '+destination);
  } finally {rmSync(work,{recursive:true,force:true});}
}

if(process.argv[1] && import.meta.url===pathToFileURL(resolve(process.argv[1])).href){
  const source=resolve(process.argv.includes('--public-source')?'guides':'public/guides');
  const dest=resolve(process.argv.includes('--public-source')?'book-dist':'dist/book');
  buildBook(source,dest);
}
