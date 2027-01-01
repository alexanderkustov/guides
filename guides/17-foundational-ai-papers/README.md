# Five foundational AI research papers: a guided reading path from Turing to Transformers

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-30 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/17-foundational-ai-papers/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/17-foundational-ai-papers

Learning path: [Build an LLM from scratch](https://digitalveil.co.uk/guides/#track-under-the-hood) · Lesson 1 of 5 · Permanent guide ID 17.

Requirements: No code. Optional guided reading, not a prerequisite for the practical language-model lab. Suggested reading time 150–190 minutes, plus the Chinchilla follow-up.

Next lesson: [Train your first language model from scratch](https://digitalveil.co.uk/guides/03-train-first-language-model/)

## Short answer

This guided reading path covers **five foundational AI papers** in learning order — **Turing (1950)**, **AlexNet (2012)**, **Scaling Laws (2020)**, **Attention Is All You Need (2017)** and **Back-propagating Errors (1986)** — plus the essential **Chinchilla (2022)** follow-up. Total suggested first-pass reading time is **150–190 minutes** for the five core papers plus **10–15 minutes** for Chinchilla, with no coding, GPU or subscription required (£0). Main limit: reading times are suggested first-pass budgets rather than measured completion times, and these notes complement rather than replace the original papers.

## Evidence

- Primary peer-reviewed and archival sources linked in full: [Turing (1950)](https://doi.org/10.1093/mind/LIX.236.433), [Krizhevsky et al. (2012)](https://papers.nips.cc/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf) (15.3% vs 26.2% top-5 ImageNet error), [Vaswani et al. (2017)](https://arxiv.org/abs/1706.03762), [Kaplan et al. (2020)](https://arxiv.org/abs/2001.08361) and [Hoffmann et al. (2022)](https://arxiv.org/abs/2203.15556) (70B Chinchilla vs 280B Gopher).
- Total suggested first-pass budget: 30–40 min (Turing) + 20 min (AlexNet) + 25 min (Scaling Laws) + 45–60 min (Transformers) + 30–45 min (Backprop) = 150–190 min, plus 10–15 min (Chinchilla).
- Tested here: primary-paper reading guide and self-check exercises. Not tested: no original training environments were reproduced and no benchmark is claimed.


You do not need to read every equation in a research paper on the first pass. You need to understand which problem the authors addressed, how they tested their answer, and what their evidence does **not** establish.

This is an optional academic companion to the **Build an LLM from scratch** path. It is organised by learning value rather than publication date. Start with machine intelligence as an observable problem, see what made neural networks practical, learn how scale changes performance, then work through architecture and the mechanics of learning.

**Budget:** 150–190 minutes across the five core papers, plus approximately 10–15 minutes for the Chinchilla follow-up. These are suggested first-pass reading times, not measured completion times. No coding or AI subscription is required. If you prefer to learn by doing, jump straight to [Train your first language model from scratch](https://digitalveil.co.uk/guides/03-train-first-language-model/) and return to the papers as questions arise.

## Which AI research papers should you read first? (Reading order)

| Order | Paper | First-pass time | What you should understand |
|---|---|---:|---|
| 1 | Turing (1950) | 30–40 min | What can be tested about machine intelligence? |
| 2 | AlexNet (2012) | 20 min | How do architecture, data and hardware work together? |
| 3 | Scaling Laws (2020) | 25 min | How should we allocate training resources? |
| 4 | Attention Is All You Need (2017) | 45–60 min | How does a sequence model use information from other tokens? |
| 5 | Back-propagating Errors (1986) | 30–45 min | How do internal weights learn from errors? |

Do not start by trying to reproduce the original training environments. Each paper has a close-read, skim and defer route. Open the original figures in their linked papers; the descriptions below are original explanatory notes, not replacements for the papers.

## 1. Computing Machinery and Intelligence — Alan Turing, 1950

*Mind*, 59(236), 433–460. [Publisher's original article](https://doi.org/10.1093/mind/LIX.236.433) · [Computer History Museum scan](https://s3data.computerhistory.org/chess/computing-machinery-and-intelligence.turing-alan.mind-59.1950.062303001.pdf).

**30–40 minutes.** Start here because deciding what counts as evidence of intelligence is more useful than arguing about its definition.

- **Read closely:** Sections 1 and 2. Turing replaces a difficult philosophical question with an experiment: a text-based interrogation in which a machine takes a participant's role. Notice the distinction between the original imitation-game setup and the commonly simplified human-versus-computer test.
- **Read closely:** Section 6, the nine objections. Pay particular attention to the mathematical limits, consciousness, what machines allegedly cannot do, and Lovelace's objection about originality. These anticipate questions that are still debated. Turing discusses and responds to objections; he does not prove that every objection has been settled.
- **Read closely:** Section 7. Rather than manually programming everything an adult knows, he considers starting with a simpler system that can learn through experience and education. It is a historical conceptual precursor, not a specification of modern neural-network training.
- **Skim:** Sections 3–5 for the idea of programmable, universal digital computers.
- **Defer:** The final objection concerning extra-sensory perception if your goal is engineering. Treat it as historical context, not established evidence of paranormal abilities.

**Takeaway:** judge a system using a clearly defined observation, without confusing successful imitation with evidence of consciousness, reliable reasoning or truth.

**Think about it:** A chatbot gives a very convincing explanation of a receipt. What separate experiment would establish that it extracted the correct total? Write a checkable answer before you evaluate its language.

## 2. ImageNet Classification with Deep Convolutional Neural Networks — Alex Krizhevsky, Ilya Sutskever and Geoffrey Hinton, 2012

NIPS 25 (2012), commonly called AlexNet. [Original conference paper (PDF)](https://papers.nips.cc/paper/2012/file/c399862d3b9d6b76c8436e924a68c45b-Paper.pdf) · [Proceedings entry](https://papers.nips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html).

**20 minutes.** This is a practical breakthrough for learning representations from images, not a language-model paper or the invention of deep learning. It shows why hardware, an appropriate design, enough labelled data and regularisation all matter.

- **Read closely:** Section 1, then Section 3.1 and Figure 1. Compare the ReLU activation, `max(0, x)`, with the saturating tanh activation. In the authors' CIFAR-10 experiment, the four-layer ReLU network reached **25% training error six times sooner** than its tanh counterpart. That is a specific benchmark, not a guarantee of a sixfold improvement for every model.
- **Read closely:** Section 3.5 and Figure 2. Follow the five convolutional layers and three fully connected layers (eight learned layers). Convolutions use shared weights so features can respond to patterns in different locations. Section 4 explains augmentation and dropout as ways to help control overfitting.
- **Skim:** Section 6. Table 1 compares 2010 test results; Table 2 reports the 2012 competition. In 2012 the winning ensemble's top-five error was 15.3%, versus 26.2% for the runner-up, a difference of 10.9 percentage points. This is not the performance of a single AlexNet model. Figure 3, discussed in Section 6.1, shows learned first-layer filters such as edge- and colour-sensitive patterns.
- **Defer:** Sections 3.2 (the two-GPU implementation), 3.3 (local response normalisation), 3.4 and the training hyperparameters in Section 5. Their exact engineering choices are historical; the model was trained using two 3 GB GTX 580 GPUs. Do not conclude that multi-device training has become obsolete, or that later normalisation methods are mathematically identical replacements for local response normalisation.

**Takeaway:** an improvement is credible when it beats a clearly defined baseline. A system may learn useful features instead of requiring every feature to be specified by a person.

**Think about it:** Explain why a top-five error result cannot be compared directly with top-one accuracy, even if both are reported as percentages.

## 3. Scaling Laws for Neural Language Models — Jared Kaplan and colleagues, 2020

arXiv:2001.08361 (2020). [Original paper](https://arxiv.org/abs/2001.08361) · [PDF](https://arxiv.org/pdf/2001.08361).

**25 minutes.** Read the evidence before the optimisation derivations.

- **Read closely:** Section 1.1 and Figure 1. Training resources are separated into model parameters (N, excluding embeddings in this paper), dataset size (D, measured in tokens) and computation (C). The three plots describe empirical relationships with test cross-entropy loss, in regimes where the other resources do not bottleneck the one being varied.
- **Read closely:** Section 2 to understand what the authors counted, the models they tested and the evaluation setup. Lower loss means better average next-token predictions on the evaluated data, not a direct measure of reasoning, truthfulness or general utility.
- **Skim:** Sections 3 and 4. Within the tested ranges of conventional Transformer designs, size was a stronger predictor of loss than the specific width/depth choice. That is a bounded empirical finding, not a claim that architecture never matters.
- **Defer:** Sections 5 and 6, the detailed allocation calculations and appendices until you want to plan training runs. Do not skip the qualification that a fit measured in one training regime may not extrapolate indefinitely.

### Essential follow-up: Chinchilla (Hoffmann and colleagues, 2022)

[Training Compute-Optimal Large Language Models](https://arxiv.org/abs/2203.15556) · [PDF](https://arxiv.org/pdf/2203.15556). Spend another 10–15 minutes on the abstract, introduction and early comparison plots.

The 2020 work favoured a parameter-heavy allocation of added compute. The 2022 experiments estimated a different allocation: increasing parameters and training tokens by similar factors when aiming for compute-optimal pretraining in the tested setting. Their 70B-parameter Chinchilla model used about four times as much training data as the 280B-parameter Gopher model, under a comparable training-compute budget, and performed better on the authors' reported evaluations.

This revises the allocation estimate, not the entire idea of scaling laws. It also does not give a universal optimum for every architecture, data mix, hardware budget or lifetime inference workload. A model that will serve billions of requests may justify a different training/inference trade-off from a model trained for a research benchmark.

**Think about it:** Under a simplified fixed-compute assumption where C is proportional to N × D, what happens to the token budget if the parameter count is doubled? What changes if you can spend four times as much compute?

## 4. Attention Is All You Need — Ashish Vaswani and colleagues, 2017

NIPS 30 (2017). [Original conference paper (PDF)](https://papers.neurips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf) · [arXiv](https://arxiv.org/abs/1706.03762).

**45–60 minutes.** The original Transformer is an encoder-decoder model for translation. GPT-style models use a related decoder-only, causal architecture. You should learn the mechanism, not assume that all modern LLMs reproduce Figure 1 exactly.

- **Read closely:** Section 1. Recurrent layers pass information through successive positions, limiting parallelism within a training sequence. The architecture places attention at the centre of sequence modelling.
- **Read closely:** Section 3 and Figure 1. Find attention, feed-forward networks, residual connections, normalisation, the encoder and the masked decoder. Section 3.2.1 and Figure 2 explain scaled dot-product attention; Section 3.2.2 explains multiple heads. Section 3.2.3 explains which positions can communicate.
- **Read closely:** Section 4, Table 1. Distinguish total arithmetic from sequential operations and path length between positions. For length n and representation width d, the paper lists full self-attention as O(n² × d) and recurrence as O(n × d²) per layer. These are the paper's comparison terms, not a complete accounting of a modern Transformer block, which also includes projections and feed-forward work.
- **Skim:** Section 3.5 for positional encodings and Section 6 for translation results. Later designs include [rotary positional embeddings (RoPE)](https://arxiv.org/abs/2104.09864); learn the original method before the alternatives.
- **Defer:** Section 5's translation training details and the appendix visualisations. They become useful if reproducing experiments or studying interpretability: do not infer that beam search, label smoothing or training design are universally irrelevant.

Here is the essential operation, expressed in plain notation:

```text
attention(Q, K, V) = softmax((Q × transpose(K)) / sqrt(d_k)) × V
```

Think of Q as queries, K as keys to compare against, and V as the information to combine. The dot products compute scores; scaling helps prevent large key/query dimensions from pushing softmax into saturation under the authors' illustrative assumptions. Softmax produces relative weights, and multiplying by V blends the associated values. Multiple heads learn distinct projections, not necessarily distinct human-interpretable concepts. Causal masking stops a next-token model from reading the future tokens that it must predict.

**Think about it:** Doubling sequence length doubles each matrix dimension of dense attention's token-pair scores. A 1,000-token sequence has 1,000,000 possible pairs, whereas 2,000 tokens has 4,000,000. Why can a model process training tokens in parallel but still generate an autoregressive answer one token at a time? Modern optimised attention may avoid materialising the full score matrix; the dense pair count is not a literal measure of all inference memory or latency.

## 5. Learning representations by back-propagating errors — David Rumelhart, Geoffrey Hinton and Ronald Williams, 1986

*Nature* 323, 533–536 (1986). [Publisher DOI](https://doi.org/10.1038/323533a0) · [Author-hosted PDF](https://www.cs.toronto.edu/~hinton/absps/naturebp.pdf).

**30–45 minutes.** Four pages of dense notation. The influence of this paper is its explanation and demonstrations of backpropagation in multilayer networks, not a claim that all of the underlying mathematics originated in 1986.

- **Read closely:** The first two printed pages (533–534), including Equations 1–9. Follow the forward computation, output error, and how the chain rule gives gradients for earlier weights. The gradient tells you how the loss changes when a weight changes; an optimiser uses this information to update the weights. Backpropagation computes gradients, it is not itself the optimiser.
- **Read closely:** The family-tree example and Figures 2–4 on the later pages. The two families have similar structures. The network learns useful internal representations that correlate with structure such as generation. Its hidden units were not explicitly labelled with those concepts while learning. This is evidence about a specific constructed task, not proof of conscious understanding.
- **Skim:** Figure 1's symmetry-detection task, then come back once the equations are familiar.
- **Defer:** Nothing essential. Read the short letter a second time during the future neural next-token lab, when you can trace the notation alongside code.

### A one-minute chain-rule bridge

Here is an original illustrative calculation, **not** an experiment from the paper. Imagine one scalar input x = 2, one hidden ReLU unit with weight w = 0.5, and one output weight v = 1. The target is 3. There are no biases.

```text
h = ReLU(w × x) = 1
prediction = v × h = 1
loss = 0.5 × (prediction - 3)² = 2

d(loss)/dv = (prediction - 3) × h = -2
d(loss)/dw = (prediction - 3) × v × x = -4
```

The ReLU input is positive, so its derivative is 1 in this example. With simultaneous gradient-descent updates using learning rate 0.1, v becomes 1.2 and w becomes 0.9. The new prediction is 2.16 and the new loss is 0.3528. This small step illustrates the kind of backward credit assignment needed to train a neural network. It does not mean that every step of a real training run lowers loss.

**Think about it:** If the prediction is too low and increasing a weight increases the prediction, why does the loss gradient point in the negative direction here?

## How to study these papers without getting lost

After each reading, write a short note in your own words:

1. What problem did the authors have?
2. What is the central idea?
3. What did they actually measure, and against what baseline?
4. What assumption or limitation might matter for your own hardware or task?

If you can answer those questions, you have gained more than from copying ten equations without understanding them.

**Self-check:** a receipt extraction test compares extracted fields with the actual receipt; top-five and top-one are different metrics; doubling parameters at fixed simplified compute halves the token budget, while four times compute allows both factors to double; full dense attention has four times as many pairs when length doubles, but autoregressive generation depends on prior emitted tokens; a negative gradient means increasing the weight locally reduces the loss, hence gradient descent subtracts a negative quantity.

## Where to go next

The handbook's [tiny language-model lab](https://digitalveil.co.uk/guides/03-train-first-language-model/) gives you a concrete baseline: learn probabilities from counts, measure held-out loss and generate text. The [interactive explanation](https://digitalveil.co.uk/guides/14-how-a-language-model-works/) connects those calculations to sampling and perplexity. The subsequent model-engineering roadmap moves into tokenisers, neural next-token prediction, attention, Transformers and training. The reading list is optional; return to the relevant paper as you build each component.

For application engineers, [Evaluate your local AI agent](https://digitalveil.co.uk/guides/11-evaluate-local-agents/) makes the same evidence-first discipline practical: evaluate specific task outcomes rather than how persuasive a model sounds.

These are links to the original papers and author/publisher-hosted copies; this guide does not redistribute the papers or their figures. This is a curated learning route, not a complete history of machine learning or a claim that these five papers invented every underlying technique.

The handbook is free. For help taking a paper from mathematics to a working local implementation, [enquire about mentoring](https://digitalveil.co.uk/contact).
