// These static results come from the four offline runs of harness.py.
const demo = document.querySelector('.harness-demo');
const scenarios = JSON.parse(demo.querySelector('script').textContent);
const buttons = demo.querySelectorAll('button');
const outcome = demo.querySelector('.demo-verdict');
const reasons = {
  split: 'One reviewer used the old invitation. Check the update before drafting.',
  agree: 'All three match the checked answer. A person still has to approve the reminder.',
  wrong: 'All three quoted a real time from an obsolete invitation. Agreement alone would have missed this.',
  timeout: 'Only two replies arrived. The missing review stays visible.',
};

function show(name) {
  const scenario = scenarios[name];
  buttons.forEach(button => button.setAttribute('aria-pressed', String(button.value === name)));
  demo.querySelectorAll('.demo-checks strong').forEach((label, index) => {
    const {choice, status} = scenario.results[index];
    label.textContent = choice ? choice.join(' · ') : status;
  });
  outcome.dataset.draft = String(scenario.decision.startsWith('DRAFT'));
  outcome.querySelector('strong').textContent = scenario.decision + ' · ' + scenario.correct + '/3 correct';
  outcome.querySelector('span').textContent = reasons[name];
}
buttons.forEach(button => button.addEventListener('click', () => show(button.value)));
show('split');
demo.hidden = false;
