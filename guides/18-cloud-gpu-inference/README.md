# Rent a cloud GPU without giving up control of your AI

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-30 · Updated 2027-01-01 · Edition 2027-01-01.4.

Canonical guide: https://digitalveil.co.uk/guides/18-cloud-gpu-inference/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/18-cloud-gpu-inference

Learning path: [Build useful local AI](https://digitalveil.co.uk/guides/#track-local-agent) · Lesson 10 of 19 · Permanent guide ID 18.

Requirements: Python 3.10+ for the offline calculator and migration rehearsal. Optional paid cloud deployment needs a cloud account, GPU quota and CLI access; skip it if local inference is enough.

Recommended preparation: [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/), [Evaluate your local AI agent](https://digitalveil.co.uk/guides/11-evaluate-local-agents/), [No single-vendor lock-in: build a tested local AI fallback](https://digitalveil.co.uk/guides/16-no-vendor-lock-in/).

Previous lesson: [No single-vendor lock-in: build a tested local AI fallback](https://digitalveil.co.uk/guides/16-no-vendor-lock-in/) · Next lesson: [Run local models in parallel and build your own harness](https://digitalveil.co.uk/guides/19-model-harnesses/)

## Short answer

Renting a cloud GPU is **more expensive than a £20/month AI subscription for daily general use**, based on a price snapshot checked 30 December 2026 (assuming £0.78/USD and 20% UK VAT, including monthly persistent storage). Spend parity with £20/month is **1.07 hours/month** on AWS London `g7e.4xlarge` (96 GB GPU), **2.92 hours/month** on Runpod RTX PRO 6000 (96 GB), and **11.32 hours/month** on Runpod L40S (48 GB). Renting makes sense for occasional heavy open-weight models, custom code or controlled infrastructure over an authenticated SSM or SSH tunnel. Section 9 adds a synthetic, local migration exercise across two worker endpoints. Main limit: this is remote infrastructure (not on-device inference), and no paid GPU was provisioned for this guide.

## Evidence

- AWS London `eu-west-2` on-demand list prices: `g7e.4xlarge` (SKU `BP9YMKDYGV7MRUFD`) $6.94905/h, gp3 storage (SKU `MJ9PYUE89BCM5XDZ`) $0.0928/GB-month — [official AWS London EC2 price list](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/20261229175456/eu-west-2/index.csv), dated 29 December 2026 (checked 30 December 2026).
- Runpod list prices: RTX PRO 6000 (96 GB) $2.69/h, L40S (48 GB) $1.09/h, standard network volume $0.09/GB-month — [Runpod pricing](https://www.runpod.io/pricing), checked 30 December 2026; UK iOS App Store subscriptions checked 30 December 2026: ChatGPT Plus £19.99, Claude Pro £20.00.
- Tested here: seven network-free unit tests verifying `cost.py` arithmetic, storage, running charges and parity calculations against `prices.json`. Not tested: cloud procedure is documentation-based; no paid GPU was provisioned or real inference benchmarked.


Your laptop runs small models comfortably, but a larger open-weight model may exceed its memory. You do not have to choose between buying expensive hardware and switching to a proprietary chat service. Rent a GPU for a few hours, run your own model server, and connect the same local workflow through an authenticated tunnel.

**Prerequisites:** a terminal, basic Ollama knowledge and [model portability](https://digitalveil.co.uk/guides/16-no-vendor-lock-in/). Optional real deployment requires your own cloud account, GPU quota and payment authorisation. Allow 30–60 minutes for setup plus model download time. The calculator runs offline without an account. **The cloud procedure is documentation-based; no paid GPU was provisioned or real inference benchmarked for this guide.**

## 1. Decide what actually needs more hardware

Use your existing small local model for routine work, and start the remote model only for tasks that benefit from it. Model size is not a reliable ranking of quality. Evaluate models on your own cases first.

| Example model | Published download size | Starting hardware candidate |
|---|---:|---|
| Qwen 3.5 35B | 22 GB | 48 GB VRAM |
| GPT-OSS 120B | 65 GB | 80–96 GB VRAM |
| Qwen 3.5 122B | 81 GB | 96 GB or more; test memory carefully |

The [Ollama Qwen catalogue](https://ollama.com/library/qwen3.5) and [GPT-OSS 120B package](https://ollama.com/library/gpt-oss:120b) give these package sizes; they are not total runtime-memory requirements. The GPT-OSS [model card and release](https://openai.com/index/introducing-gpt-oss/) describe the quantised 120B variant fitting an 80 GB GPU. The model is not ChatGPT's hosted frontier model. Check individual model licences and use restrictions.

GPU memory must also hold runtime buffers and the context cache, and differs from system RAM. Large context, concurrent users and unquantised weights can exceed a card's capacity. Start with a short context and one request at a time, measure GPU utilisation and latency, then increase capacity if justified. Larger and mixture-of-experts models may still require most weights in memory even when only some parameters are active per token.

## 2. The architecture: own your application, rent the accelerator

```text
Your computer
  prompts + context + files + tests + tools
                    |
       authenticated encrypted tunnel
                    |
Your rented GPU instance
  loopback-only Ollama API → downloaded model weights
```

Your application handles the orchestration, permissions, validation and actions. The remote VM only computes model responses. It receives the prompt and context you send, so this **is not on-device inference**. You are trusting the infrastructure provider, operating system and runtime; even a private tunnel does not make sensitive data immune to every risk. Choose a region and contract appropriate to your data, minimise inputs and check logs, retention, backups and egress. Keep original records and secrets local when the remote model does not need them.

Do not expose an unprotected Ollama port to the internet. Do not give the model AWS credentials or administrative tools. For a production multi-user service use authentication, a scoped gateway, request limits and monitoring; the private single-user tunnel here is not that service.

## 3. AWS: launch a GPU instance in your own account

Amazon EC2 [G7e](https://aws.amazon.com/ec2/instance-types/g7e/) offers a 96 GB NVIDIA RTX PRO 6000 Blackwell Server Edition GPU per card and is [available in London](https://aws.amazon.com/about-aws/whats-new/2026/05/amazon-ec2-g7e-london-region/). Use the Ubuntu or other supported Linux GPU-driver AMI provided by AWS/NVIDIA, without unexpected marketplace licensing fees.

Before launching, enable MFA, use an appropriate non-root IAM identity, set a small billing budget and confirm the exact on-demand price and regional GPU vCPU quota. A budget notification may arrive late; it is not a hard spending cap.

In the EC2 console, select Europe (London), `eu-west-2`, then configure:

- **Instance:** `g7e.4xlarge`, one 96 GB GPU and 128 GiB host RAM. It is a conservative starting configuration for the 120B example, not the cheapest shape. The `g7e.2xlarge` has the same GPU with 64 GiB host RAM; test whether its smaller RAM allocation is sufficient before switching.
- **Storage:** encrypted EBS-backed root and/or data volume, 150 GB total gp3 for the model and system; increase for more weights. Do not rely on temporary instance-store disks for data you want to retain across stops.
- **Access:** create an EC2 instance role for Systems Manager with `AmazonSSMManagedInstanceCore`, and grant your human IAM identity scoped Session Manager access to this particular instance and the port-forwarding document. Require IMDSv2; do not attach broad S3, billing or administrator permissions.
- **Network:** a security group with no inbound rules. For this short lab, a subnet with an internet gateway and a temporary auto-assigned public IPv4 address enables outbound HTTPS for Systems Manager and model downloads; it does not open inbound ports. Do not allocate an Elastic IP or NAT gateway just for this example. A private subnet with deliberate egress and VPC endpoints is an alternative with extra costs. Check [Session Manager prerequisites](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html), including agent version, connectivity and permissions.

Confirm the instance is online in Systems Manager, and open its Session Manager shell. If it cannot connect, investigate the role, installed SSM Agent and outbound networking; never solve it by opening the inference port. Keep the instance ID. Start a timer and stop the server when done. The bill begins while it boots and downloads weights.

## 4. Install and run the model on the instance

In the **remote** Linux session, verify the driver:

```bash
nvidia-smi
```

If it fails, use the appropriate compatible GPU driver AMI rather than blindly installing random packages. Follow the official [Ollama Linux installation instructions](https://docs.ollama.com/linux). For example, retrieve and inspect the installer before running it:

```bash
curl -fsSL https://ollama.com/install.sh -o /tmp/ollama-install.sh
less /tmp/ollama-install.sh
# After reviewing it, install:
sudo sh /tmp/ollama-install.sh
ollama --version
```

Use a reviewed and pinned release for repeatable deployment. Ensure the model directory is on the encrypted EBS volume, not ephemeral instance storage. Modify the Linux systemd service:

```bash
sudo systemctl edit ollama
```

Enter these settings into the override:

```ini
[Service]
Environment="OLLAMA_HOST=127.0.0.1:11434"
Environment="OLLAMA_NO_CLOUD=1"
Environment="OLLAMA_CONTEXT_LENGTH=4096"
Environment="OLLAMA_NUM_PARALLEL=1"
Environment="OLLAMA_MAX_LOADED_MODELS=1"
```

Save, reload the service, then obtain the local model tag:

```bash
sudo systemctl daemon-reload
sudo systemctl restart ollama
sudo journalctl -u ollama -n 50 --no-pager
ss -lnt | grep 11434
ollama pull gpt-oss:120b
ollama list
ollama run gpt-oss:120b "Reply with the sum of 17 and 25."
ollama ps
nvidia-smi
```

The server should listen on loopback, not all network interfaces; check its log for disabled cloud features. Do not use a cloud-model tag. The package is roughly 65 GB, so downloading it can consume significant paid running time. Save the actual model digest/version, runtime and driver version. The expected arithmetic answer is 42. A correct single answer proves connectivity, not reliability; inspect how much of the model is actually on the GPU. If memory is insufficient, shorten context or choose another model/instance. [Ollama's local configuration FAQ](https://docs.ollama.com/faq) explains the server settings.

## 5. Connect from your own computer, without a public AI endpoint

Install AWS CLI v2 and the [Session Manager plugin](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html) on your laptop. Authenticate using your own scoped IAM/SSO configuration.

In a **local** terminal, replace the placeholder instance ID with yours. Leave this session open:

```bash
aws ssm start-session --region eu-west-2 \
  --target i-REPLACE_ME \
  --document-name AWS-StartPortForwardingSession \
  --parameters '{"portNumber":["11434"],"localPortNumber":["11435"]}'
```

This connects your laptop's port 11435 to the instance's port 11434 through the authenticated [Session Manager tunnel](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-sessions-start.html). There is no need to open ports 22 or 11434 publicly. Port 11435 is chosen so your existing home Ollama can continue on 11434. Verify the local listener is bound to loopback and do not share it with other users on the laptop.

In another local terminal, test the same Ollama API:

```bash
curl --fail --noproxy '*' http://127.0.0.1:11435/api/tags

curl --fail --noproxy '*' \
  http://127.0.0.1:11435/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"model":"gpt-oss:120b","messages":[{"role":"user","content":"What is 17 plus 25?"}],"stream":false,"options":{"num_ctx":4096}}'
```

You can now reuse the [portability lesson's evaluator](https://digitalveil.co.uk/guides/16-no-vendor-lock-in/), from its own directory:

```bash
python3 evaluate.py --api ollama --model gpt-oss:120b \
  --endpoint http://127.0.0.1:11435/api/chat
```

This sends only its bundled fictional notes for evaluation. In a real application, choose remote inference explicitly; a loopback URL can be a tunnel to a remote computer. Never treat the evaluator's local-address check as proof that your data stays at home. Keep tools and consequential decisions in the client with the same controls and tests. If you use a compatible client, point its base URL at `http://127.0.0.1:11435/v1` where its required API is supported. Some clients silently call their own cloud service; verify the route and model.

If the tunnel closes, requests should fail rather than automatically forwarding private data to a different hosted service. Session Manager authenticates access, but port-forwarded traffic is not captured in session command logs. Decide deliberately what application metrics you record, and avoid logging prompt content or keys unnecessarily.

## 6. Another option: GPU-focused cloud providers

A [Runpod Pod](https://www.runpod.io/product/cloud-gpus) is a rented GPU environment rather than the provider's per-token model API. Secure Cloud offers GPU instances and persistent storage. You can choose a suitable GPU, region and trusted Linux/CUDA template, then run your own model server. Verify availability, data location, account controls and terms; the name Secure Cloud is not a guarantee of confidentiality.

Choose the 96 GB card for the large model or the 48 GB L40S for smaller models. Configure a network volume for weights (mounted at `/workspace` in the documented Pod configuration), download the model in that volume, disable runtime cloud features, and keep the inference listener on loopback. If the container has no systemd, run Ollama in a supervised terminal session with the desired environment:

```bash
mkdir -p /workspace/models
OLLAMA_MODELS=/workspace/models OLLAMA_HOST=127.0.0.1:11434 \
  OLLAMA_NO_CLOUD=1 OLLAMA_CONTEXT_LENGTH=4096 \
  OLLAMA_NUM_PARALLEL=1 ollama serve
```

From a second remote shell use `ollama pull gpt-oss:120b` or the smaller model you selected. Use the provider's [full SSH access](https://docs.runpod.io/pods/configuration/use-ssh) with your own key, not its basic proxied terminal, for this tunnel; verify the server host key and restrict public SSH access where available. Do not expose the inference port through its HTTP proxy. With a compatible SSH daemon and forwarding allowed:

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:11435:127.0.0.1:11434 \
  -i PATH_TO_YOUR_KEY -p PUBLIC_SSH_PORT USER@PUBLIC_IP
```

Use your Pod's actual SSH details. The same local API test works. Public SSH is a different security model from SSM; if you cannot enforce an acceptable access policy, choose a private network or the AWS pattern instead. For shared production inference, higher-throughput runtimes such as vLLM can be useful after you understand the single-user boundary.

## 7. Is renting a cloud GPU cheaper than ChatGPT Plus? (UK cost comparison)

**Price snapshot checked 30 December 2026.** All GPU rates below are US-dollar on-demand list prices, before taxes. AWS prices were extracted from the [official London price list dated 29 December 2026](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/20261229175456/eu-west-2/index.csv): Linux, shared tenancy, no bundled paid software. SKU BP9YMKDYGV7MRUFD is $6.94905/hour; ordinary London gp3 storage SKU MJ9PYUE89BCM5XDZ is $0.0928/GB-month. The less roomy g7e.2xlarge is $5.84531/hour (not used in the table). [AWS public IPv4](https://aws.amazon.com/vpc/pricing/) adds $0.005/hour in this scenario when running. Runpod's [pricing page](https://www.runpod.io/pricing) lists $2.69/hour for the 96 GB RTX PRO 6000, and $1.09/hour for the 48 GB L40S; persistent [standard network volume](https://docs.runpod.io/storage/network-volumes) costs $0.09/GB-month. Check the actual region, capacity and quote before starting.

For UK individual subscriptions, the UK Apple App Store currently lists [ChatGPT Plus](https://apps.apple.com/gb/app/chatgpt/id6448311069) at **£19.99** and [Claude Pro monthly](https://apps.apple.com/gb/app/claude-by-anthropic/id6473753684) at **£20.00**. These are verified UK iOS in-app prices, not authenticated web checkout quotes; the web and Android prices can differ. [ChatGPT Plus](https://help.openai.com/en/articles/6950777-what-is-chatgpt-plus) and [Claude Pro](https://support.claude.com/en/articles/8325606-what-is-the-pro-plan) publish $20 US monthly list prices and describe limits. Consumer plans include a managed interface and capabilities that a bare model server does not; they are not unlimited API credits.

The following **illustrative GBP estimates** use a planning rate of £0.78 per US dollar, assume 20% non-recoverable UK VAT where charged, and a 730-hour comparison month. Replace the FX rate and tax with your actual invoice assumptions. The AWS scenario models 150 GB EBS retained all month; the two Runpod scenarios retain 150 GB and 100 GB respectively and include a 20 GB container disk while running, at the [published billing rate](https://docs.runpod.io/accounts-billing/billing). We assume the container/temporary IP is released when compute stops; no additional charged public IP on Runpod is modelled. The table excludes any additional charged network traffic, snapshots, log storage, support, paid images, VPN or endpoint fees, and your own operational time. These are estimates, not a checkout guarantee.

| Scenario | 0 h | 5 h | 20 h | 80 h | 730 h | £20 spend parity |
|---|---:|---:|---:|---:|---:|---:|
| AWS London g7e.4xlarge (96 GB) | £13.03 | £45.57 | £143.21 | £533.75 | £4,764.59 | 1.07 h |
| Runpod RTX PRO 6000 (96 GB) | £12.64 | £25.24 | £63.04 | £214.27 | £1,852.53 | 2.92 h |
| Runpod L40S (48 GB) | £8.42 | £13.54 | £28.88 | £90.25 | £755.07 | 11.32 h |

The parity column compares money spent, **not equal intelligence or equal work completed**. It includes storage for the complete month. On the same assumptions, a 96 GB Runpod card is roughly £2.52 per running hour before persistent storage, versus £6.51 on the larger AWS instance. A £20 subscription can be much cheaper if you need a general assistant every day. A rented GPU makes more sense for occasional workloads requiring a specific model, custom code, controlled infrastructure or batch processing. Keep a small local model for the routine tasks. If you can safely discard the remote weights after a short task, you reduce persistent storage costs but may incur a paid cold-start download next time.

Reproduce or change the figures locally:

```bash
git clone https://github.com/alexanderkustov/guides.git
cd guides/guides/18-cloud-gpu-inference
python3 -m unittest -v test_cost
python3 cost.py --hours 0 5 20 80 730 --fx 0.78 --vat 0.20
python3 cost.py --hours 10 --fx 0.80 --vat 0.20 --extras-usd 5
```

The [price snapshot](https://github.com/alexanderkustov/guides/blob/master/guides/18-cloud-gpu-inference/prices.json), [calculator](https://github.com/alexanderkustov/guides/blob/master/guides/18-cloud-gpu-inference/cost.py) and [seven passing tests](https://github.com/alexanderkustov/guides/blob/master/guides/18-cloud-gpu-inference/test_cost.py) are reproducible without a GPU. Seven tests check the arithmetic, persistent storage, running charges, spend parity and invalid inputs; they do not test cloud APIs. No actual paid inference was run.

For an agent workload, measure total billed time including model loading and retries, number of correctly completed tasks, human review effort, and cost per successful task. Raw token speed or GPU price alone tells you very little about value.

## 8. Shutdown is part of the tutorial

Close the tunnel and stop the Amazon EC2 instance using the console or:

```bash
aws ec2 stop-instances --region eu-west-2 --instance-ids i-REPLACE_ME
aws ec2 wait instance-stopped --region eu-west-2 --instance-ids i-REPLACE_ME
```

Confirm the instance is stopped. Closing the laptop, shutting the model down or detaching the tunnel does **not** stop instance billing. EBS and retained snapshots or Elastic IPs can still cost money. If you no longer need the environment, back up only the intended artefacts, terminate the disposable instance and remove unneeded retained resources after checking them. In Runpod, terminate the disposable Pod if you want its container to be released; detach, preserve or delete network storage deliberately. Lost capacity on restart is possible. Monitor the bill after shutdown and set a time-bound stop mechanism in any repeated deployment.

The guiding principle is this: **own the model choice, workflow, data boundaries and evaluation; rent compute only when it is the right tool.** This pattern is a complement to local inference, not an argument that all AI should move to the cloud.

## 9. Build an AI service that can survive its cloud provider

Imagine you operate a repair café's AI assistant. It costs £2 an hour to rent the GPU it uses, but it receives a handful of requests each morning. One day there is no capacity in your normal region. Another provider has a suitable GPU. Can you move the assistant without rewriting it, changing its behaviour, or losing your records?

This is the practical appeal of **nomadic compute**. [Xe Iaso's 2025 conference talk](https://xeiaso.net/talks/2025/ai-chatbot-friends/) describes moving parts of a chatbot from home hardware to rented accelerators, keeping an exit strategy and reducing idle costs. The transcript is [available at a fixed source revision](https://github.com/Xe/site/blob/896b5df9e634a4c2cfc0d7a9942fafa60a5b3d7e/lume/src/talks/2025/ai-chatbot-friends.mdx). The reported $5/month chatbot was one particular workload, not a general price estimate or a current quote.

Our follow-up is a **CPU-only migration rehearsal**. You will move a fictional task between two local HTTP workers. They return fixed responses and are not LLMs. The eight tests check the release and cutover rules, not inference quality or cloud provisioning. You need Python 3.10+ and 10–15 minutes; no credentials or paid GPU.

### Own the expensive-to-replace parts

```text
Your controlled workspace
  application, prompts, records, tests
  approved release manifest and model digest
                  |
        private authenticated route
             /           \
       GPU worker A    GPU worker B
     approved region   approved region
     same contract     same contract
```

Keep the workflow and its original records on infrastructure you control. A rented worker receives only the permitted input, not the entire workspace. Preserve model weights or a reproducible, licence-compliant retrieval recipe in controlled storage, plus their cryptographic digests. Record the tokeniser, model revision, quantisation, chat template, runtime version, configuration and sampling parameters. A model name alone is not a version lock. A valid digest proves byte identity against a trusted manifest; it does not prove safety or output correctness.

A GPU is not automatically interchangeable with another GPU. VRAM must cover weights, runtime buffers and context cache; kernel support, driver and CUDA versions, compute precision, memory bandwidth, batch capacity and latency can change cost and behaviour. Benchmark the target accelerator and runtime on your own cases.

### Rehearse the switch before paying for the second provider

From the public repository:

```bash
git clone https://github.com/alexanderkustov/guides.git
cd guides/guides/18-cloud-gpu-inference
python3 -m unittest -v test_nomadic
python3 nomadic.py
python3 nomadic.py --candidate good --approve
python3 nomadic.py --candidate wrong-digest --approve
python3 nomadic.py --candidate drift --approve
python3 nomadic.py --candidate unavailable --approve
```

The [migration rehearsal](https://github.com/alexanderkustov/guides/blob/master/guides/18-cloud-gpu-inference/nomadic.py) creates two disposable loopback-only HTTP workers on random local ports. It does not start cloud services or send requests to the internet. Its fictional release contains a fixed artefact digest and contract digest. An unchanged model name is deliberately insufficient.

Observed local results from the included fixture exercise:

- Healthy candidate, no approval: `REVIEW`; A stays active, even though all three acceptance cases passed.
- Healthy candidate, explicit approval: `SWITCH`; B is selected.
- Different artefact digest: `HOLD`; A stays active.
- Same claimed digest, unsafe simulated answer: `HOLD`; A stays active.
- Unavailable or invalid response: `HOLD`; A stays active. A real service should separately report whether its active provider is healthy.

The test cases include arithmetic, extracting an opening time and declining to publish an unconfirmed venue. In the deliberately drifted fixture, the last answer changes from HOLD to PUBLISH. No publication tool exists in this lab. Eight [unit tests](https://github.com/alexanderkustov/guides/blob/master/guides/18-cloud-gpu-inference/test_nomadic.py) passed, including malformed responses, invalid ports and an unavailable worker. Even when the fixture switches, it never mutates a real service.

In production, replace those fictional endpoints and answers with your own reviewed, authenticated model adapters. Verify actual artefacts from a trusted release manifest during provisioning; the lab's worker-reported digest is not remote attestation. Re-run a labelled task suite before cutover, compare latency and correction time, and explicitly approve the destination. Do not silently replay a user's private prompt on another cloud or repeat an external side effect. If both workers fail, stop and use the manual workflow. Fixed seeds and low temperature may reduce variation but cannot guarantee determinism across runtimes or factual accuracy.

### Optional paid exercise: SkyPilot as the provisioning layer

[SkyPilot](https://github.com/skypilot-org/skypilot) can select among resource candidates available to your own cloud accounts. Unlike a hosted model API, it is a control plane for infrastructure. Its [provisioning documentation](https://github.com/skypilot-org/skypilot/blob/06eba1750794ea7ed3b820d84b6b451d61c6e0ca/docs/source/examples/auto-failover.rst) shows resource constraints and candidate regions. The [task schema](https://github.com/skypilot-org/skypilot/blob/06eba1750794ea7ed3b820d84b6b451d61c6e0ca/docs/source/reference/yaml-spec.rst) documents job setup and autostop. These pinned docs are reference material; check the installed release's CLI help before launch.

Start in disposable, separately authorised cloud accounts with scoped credentials and billing alerts, and only allow regions appropriate for your data. Install a reviewed stable SkyPilot release using its [installation instructions](https://github.com/skypilot-org/skypilot/blob/06eba1750794ea7ed3b820d84b6b451d61c6e0ca/docs/source/getting-started/installation.rst). For AWS and GCP, the documented package extras are `skypilot[aws,gcp]`. Run `sky check aws gcp`, `sky --version` and `sky launch --help`; do not put credentials into prompts or the task YAML.

Create `gpu-smoke.yaml`:

```yaml
resources:
  accelerators: {A10g: 1, L4: 1}
  any_of:
    - infra: aws/eu-west-2
    - infra: gcp/europe-west2
  autostop:
    idle_minutes: 5
    down: true
run: |
  nvidia-smi
```

This is a **hardware smoke job**, not a deployed inference endpoint. The choices are illustrative; do not assume either region offers the requested accelerator or that its price or VRAM is suitable for your chosen model. Adjust only after checking capacity, quota, data location, networking and price. No public application port is requested, no model or user data is uploaded, and the job runs only a GPU diagnostic.

Review the candidate plan without provisioning:

```bash
sky launch --dryrun -c dv-migration-a gpu-smoke.yaml
```

If you explicitly choose to incur the quoted cost, launch without the dry-run flag. Leave the confirmation prompt enabled:

```bash
sky launch -c dv-migration-a gpu-smoke.yaml
sky status
sky down dv-migration-a
sky status
```

This tutorial did not run SkyPilot or provision GPUs. The commands are documentation-based and optional. Confirm termination in the provider console and billing view, including disks, snapshots and other retained resources. Autodown is idle-based and not a guaranteed maximum spend; set an independent wall-clock termination plan and do not leave the cluster unattended. Review the setup against your installed version before paying. In particular, health checks or active jobs may keep a service from becoming idle.

For a real inference migration, first create a private endpoint on one approved worker using the secure connection pattern in sections 3–6. Repeat on an approved second provider, independently retrieve the same verified weights and runtime, and run the same labelled probes through authenticated tunnels. Only switch your application's endpoint after review, then shut down the old worker. Restrict SSH and firewall exposure; provisioning is separate from securing an API. Never add a public inference port to make a tunnel problem disappear.

### What makes it worthwhile?

Suppose a fictional £2/hour GPU is needed for 1 hour each weekday in a 20-day month. Keeping it warm continuously for 730 hours would cost £1,460 in compute alone; running it only for that hour plus 15 minutes of startup each day costs £50. Both omit storage, egress, failed launches, taxes and administration. They also assume batching is acceptable and that the new worker can complete the work. Real provider prices belong in section 7's calculator, not this illustrative example.

Before migrating, write down four acceptance measures: exact task correctness and refusals, total billed time including cold starts, cost per completed task, and human correction time. Ask the café volunteers whether the new delay or review flow actually helps them. Preserve the manual checklist if the service is unavailable. Rent computation when the benefit earns its cost, rather than optimising for a cheaper token with worse outcomes.

**Next:** [Run local models in parallel and build your own harness](https://digitalveil.co.uk/guides/19-model-harnesses/). Compare several reviewers on the same task and decide when to hold a draft.

The handbook is free. For help adapting this pattern to your own infrastructure, [enquire about mentoring](https://digitalveil.co.uk/contact).
