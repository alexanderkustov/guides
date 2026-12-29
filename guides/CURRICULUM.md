# Digital Veil AI Engineering Handbook: curriculum

Learn AI without subscription dependency or vendor lock-in.

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Updated 2026-12-29 · Edition 2026-12-29.3.

Published guides link to working examples. Planned topics below are an undated, exploratory roadmap, not a confirmed teaching schedule or enrolment promise. Local Build has no published guides yet. The live handbook highlights only the near-term topics.

## AI Fluency

Use AI thoughtfully before you automate anything.

### Available now

- [The Prompting Playbook](04-prompting-playbook/README.md)
- [Why LLMs changed the product, not just the model](13-ai-as-a-product/README.md)

### Planned lessons

- A practical productivity stack
- AI adoption maturity self-assessment

## Local Agent

Build assistants that run on your hardware, with rules you own.

### Available now

- [Turn messy notes into to-do lists with local AI](01-model-routing/README.md)
- [Build your own personal admin agent](02-personal-admin-agent/README.md)
- [Your First Local Model](05-first-local-model/README.md)
- [What an agent actually is](06-what-an-agent-is/README.md)
- [Set up a local agent workspace](07-local-agent-workspace/README.md)
- [Build your first MCP connector](09-first-mcp-connector/README.md)
- [Context engineering and memory](10-context-engineering-memory/README.md)
- [Evaluate your local AI agent](11-evaluate-local-agents/README.md)
- [Capstone: build a local personal admin assistant](12-local-personal-admin-capstone/README.md)

### Planned lessons

- Local agents 101
- Routines and scheduling
- Reusable skills
- Agent teams and when to use them
- Working with agents day to day
- Least privilege and safe tool use

## Local Build

Use local models to plan, implement, test and review software.

### Planned lessons

- Local coding 101
- How coding agents work
- Your first coding session
- Planning before editing
- Subagents, reusable skills and hooks
- Testing, context and escalation
- Local AI engineering for teams

## Under the Hood

Train your own language model, then build toward the full LLM stack.

### Available now

- [Train your first language model from scratch](03-train-first-language-model/README.md)
- [Build an AI that reasons](08-build-ai-that-reasons/README.md)
- [Inside your first language model: from counts to text](14-how-a-language-model-works/README.md)

### Planned lessons

- Build a subword tokenizer
- Train a neural next-token predictor
- Implement attention from scratch
- Build a miniature GPT-style Transformer
- Pretraining, evaluation and checkpoints
- Instruction tuning and fine-tuning
- Quantisation, inference and serving
- Scaling to distributed training
- Train a reasoning model with a verifier and rewards

## Suggested learning path

### Start here

Understand AI's product shift, learn prompting, run a local model and route simple tasks.

- [Why LLMs changed the product, not just the model](13-ai-as-a-product/README.md)
- [The Prompting Playbook](04-prompting-playbook/README.md)
- [Your First Local Model](05-first-local-model/README.md)
- [Turn messy notes into to-do lists with local AI](01-model-routing/README.md)

### Build a local assistant

Understand the agent loop, then add a workspace, MCP and scoped memory.

- [What an agent actually is](06-what-an-agent-is/README.md)
- [Set up a local agent workspace](07-local-agent-workspace/README.md)
- [Build your first MCP connector](09-first-mcp-connector/README.md)
- [Context engineering and memory](10-context-engineering-memory/README.md)
- [Build your own personal admin agent](02-personal-admin-agent/README.md)

### Make it reliable

Verify reasoning and measure the model's actual behaviour.

- [Build an AI that reasons](08-build-ai-that-reasons/README.md)
- [Evaluate your local AI agent](11-evaluate-local-agents/README.md)

### Bring it together

Run a complete review-first assistant with real local tools.

- [Capstone: build a local personal admin assistant](12-local-personal-admin-capstone/README.md)

### Build the model itself

Train a tiny language model, explore its predictions and evaluation, then follow the Under the Hood roadmap.

- [Train your first language model from scratch](03-train-first-language-model/README.md)
- [Inside your first language model: from counts to text](14-how-a-language-model-works/README.md)

## Model choices

Start with small local models appropriate to the task and device. Compare by measured quality, latency and memory, not hype. Candidates include [Qwen 3.5](https://ollama.com/library/qwen3.5), [Ministral 3](https://ollama.com/library/ministral-3), [Gemma 4](https://ollama.com/library/gemma4), [GPT-OSS](https://ollama.com/library/gpt-oss), and [Inkling 2 Mini](https://ollama.com/library/inkling-2-mini). These are not measured rankings. Individual model licences and actual runtime memory requirements vary.

The Under the Hood track starts without any pretrained model.
