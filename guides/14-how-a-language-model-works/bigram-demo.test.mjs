import test from "node:test";
import assert from "node:assert/strict";
import {vocab,counts,tokenize,probabilities,evaluation,sample,UNK} from "./bigram-demo.mjs";
const close=(a,b)=>assert.ok(Math.abs(a-b)<1e-12,`${a} != ${b}`);
test("training counts and unknown tokens",()=>{
 assert.deepEqual(vocab,["a","b","n",UNK]);
 assert.deepEqual(tokenize("bank"),["b","a","n",UNK]);
 assert.equal(counts.b.a,1);assert.equal(counts.a.n,2);assert.equal(counts.n.a,2);
 assert.equal(Object.values(counts).flatMap(Object.values).reduce((a,b)=>a+b,0),5);
});
test("normalized positive probabilities at each supported alpha",()=>{
 for(const alpha of [0.1,1,5]) for(const token of vocab) {
 const p=probabilities(token,alpha);close(p.reduce((a,b)=>a+b,0),1);
 assert.ok(p.every(x=>x>0));}
});
test("example and unseen row",()=>{
 const p=probabilities("a");close(p[2],0.5);close(p[3],1/6);
 for(const x of probabilities(UNK))close(x,0.25);
 assert.throws(()=>probabilities("a",0));
});
test("evaluation matches hand calculation",()=>{
 const e=evaluation(1);close(e.steps[0].p,0.4);close(e.steps[1].p,0.5);close(e.steps[2].p,1/6);
 close(e.loss,-(Math.log(0.4)+Math.log(0.5)+Math.log(1/6))/3);close(e.perplexity,Math.exp(e.loss));
});
test("sampling follows distribution; unknown stays a token",()=>{
 assert.equal(sample("b",1,()=>0).token,"a");assert.equal(sample("b",1,()=>0.99).token,UNK);
 assert.equal(sample(UNK,1,()=>0.3).token,"b");assert.throws(()=>sample("a",1,()=>1));
});