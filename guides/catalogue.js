(() => {
  const controls=document.querySelector('.catalogue-controls');
  const search=document.querySelector('#guide-search');
  const track=document.querySelector('#guide-track');
  const format=document.querySelector('#guide-format');
  const cards=[...document.querySelectorAll('#guide-results .guide-card')];
  const groups=[...document.querySelectorAll('[data-path-group]')];
  const count=document.querySelector('#guide-count');
  const empty=document.querySelector('#guide-empty');
  function filter(){
    const terms=search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let visible=0;
    for(const card of cards){
      const haystack=card.textContent.toLowerCase();
      const match=terms.every(term=>haystack.includes(term)) &&
        (track.value==='all'||track.value===card.dataset.track) &&
        (format.value==='all'||format.value===card.dataset.format);
      card.hidden=!match;
      visible+=Number(match);
    }
    for(const group of groups) group.hidden=!group.querySelector('.guide-card:not([hidden])');
    count.textContent=visible+' of '+cards.length+' published lessons';
    empty.hidden=visible!==0;
  }
  for(const link of document.querySelectorAll('[data-path-jump]')){
    link.addEventListener('click',()=>{
      search.value='';track.value='all';format.value='all';filter();
    });
  }
  controls.hidden=false;
  search.addEventListener('input',filter);
  track.addEventListener('change',filter);
  format.addEventListener('change',filter);
  filter();
})();

(() => {
  const header = document.querySelector('.site-header');
  const menu = header.querySelector('.menu-toggle');
  const nav = header.querySelector('nav');

  function setOpen(open) {
    nav.classList.toggle('is-open', open);
    menu.setAttribute('aria-expanded', String(open));
    menu.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    menu.textContent = open ? 'close' : 'menu';
  }

  menu.addEventListener('click', () => setOpen(!nav.classList.contains('is-open')));
  function dismissOutside(event) {
    if (nav.classList.contains('is-open') && !header.contains(event.target)) setOpen(false);
  }
  document.addEventListener('pointerdown', dismissOutside);
  document.addEventListener('focusin', dismissOutside);
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && nav.classList.contains('is-open')) {
      setOpen(false);
      menu.focus();
    }
  });
})();
