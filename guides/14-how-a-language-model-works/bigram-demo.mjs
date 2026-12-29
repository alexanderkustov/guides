// Digital Veil — small, local-only teaching model. No external dependencies.
const training = "banana";
const validation = "band";
export const UNK = "<UNK>";
export const vocab = [...new Set(training)].sort().concat(UNK);
export const tokenize = (text) => Array.from(text, char => vocab.includes(char) ? char : UNK);
export const counts = Object.fromEntries(vocab.map(x => [x, Object.fromEntries(vocab.map(y => [y, 0]))]));
for (let i=1; i<training.length; i++) counts[training[i-1]][training[i]]++;

export function probabilities(previous, alpha=1) {
  if (!Number.isFinite(alpha) || alpha <= 0) throw new Error("Positive alpha required");
  const row=counts[previous] || counts[UNK];
  const denominator=Object.values(row).reduce((a,b)=>a+b,0) + alpha*vocab.length;
  return vocab.map(y => (row[y]+alpha)/denominator);
}
export function evaluation(alpha=1) {
  const sequence=tokenize(validation);
  const steps=sequence.slice(1).map((y,i)=>({x:sequence[i],y,p:probabilities(sequence[i],alpha)[vocab.indexOf(y)]}));
  const loss=-steps.reduce((total,step)=>total+Math.log(step.p),0)/steps.length;
  return {steps,loss,perplexity:Math.exp(loss)};
}
export function sample(previous,alpha,random=Math.random) {
  const weights=probabilities(previous,alpha);
  let r=random();
  if (!(r>=0 && r<1)) throw Error("Random draw must be in [0,1)");
  for(let i=0;i<weights.length;i++) {
    if(r<weights[i] || i===weights.length-1) return {token:vocab[i],p:weights[i]};
    r-=weights[i];
  }
}

export function mount(doc=document) {
  const byId=id=>doc.getElementById(id);
  const panel=byId("bigram-interactive");
  if (!panel) return;
  const previous=byId("previous-token"), target=byId("target-token"), alphaInput=byId("alpha-slider");
  const generated=byId("generated-text"), next=byId("generate-token"), reset=byId("reset-generation");
  let current="b", output="b", draws=0;
  const alpha=()=>Number(alphaInput.value);
  const percent=p=>(100*p).toFixed(1)+"%";
  const show=(prefix,weights)=>weights.forEach((weight,i)=>{
    byId(prefix+"-bar-"+i).value=weight;
    byId(prefix+"-pct-"+i).textContent=percent(weight);
  });
  function update() {
    const a=alpha(),x=previous.value,y=target.value;
    const row=counts[x], total=Object.values(row).reduce((acc,c)=>acc+c,0);
    byId("alpha-value").textContent=a.toFixed(1);
    show("pred",probabilities(x,a));
    byId("probability-formula").textContent=
      "P("+y+" | "+x+") = ("+row[y]+" + "+a.toFixed(1)+") / ("+total+" + "+a.toFixed(1)+" × "+vocab.length+") = "+probabilities(x,a)[vocab.indexOf(y)].toFixed(3);
    const e=evaluation(a);
    e.steps.forEach((step,i)=>byId("eval-pct-"+i).textContent=percent(step.p));
    byId("eval-loss").textContent=e.loss.toFixed(3);
    byId("eval-perplexity").textContent=e.perplexity.toFixed(3);
    byId("generation-context").textContent=current;
    show("gen",probabilities(current,a));
  }
  previous.addEventListener("change",update);
  target.addEventListener("change",update);
  alphaInput.addEventListener("input",update);
  byId("reset-probability").addEventListener("click",()=>{
    previous.value="a";target.value="n";alphaInput.value="1";update();
  });
  next.addEventListener("click",()=>{
    const last=current,result=sample(current,alpha());
    current=result.token;
    output+=current===UNK?"?":current;
    draws++;
    generated.textContent=output;
    byId("sample-status").textContent=last+" → "+current+" ("+percent(result.p)+")"+(draws===60?". Reset to continue.":"");
    next.disabled=draws>=60;
    update();
  });
  reset.addEventListener("click",()=>{
    current="b";output="b";draws=0;generated.textContent=output;
    byId("sample-status").textContent="Start from b. Sample one token at a time.";
    next.disabled=false;update();
  });
  update();
  panel.hidden=false;
  byId("evaluation-live").hidden=false;
  byId("generation-interactive").hidden=false;
}
if (typeof document !== "undefined") mount();
