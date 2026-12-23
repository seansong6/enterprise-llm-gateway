# Enterprise LLM Gateway — engineering design
**Version:** 0.3 | **Date:** 2026-12-20 | **Status:** proposed + offline routing prototype

## 1. Problem and product hypothesis

Employees with different jobs face a confusing model selection problem. The same person may need inexpensive extraction in one session and difficult reasoning in the next. Meanwhile, an organization must restrict data exposure and spend, and operate within model availability and performance limits. A UX practitioner known to the project author has reported difficulty selecting models; this is one motivating observation, not validated enterprise demand.

**Research question:** Can explicit organizational policy and task-aware performance estimates route heterogeneous enterprise requests at lower cost than a strongest-eligible-model baseline, while preserving task success and respecting governance?

**Hypotheses to test, not results:** (H1) task-conditioned profiles improve cost/quality tradeoffs over one global model ranking; (H2) deterministic policy compilation prevents cross-project policy bypass in the modeled decision core; (H3) simple routing may suffice relative to learned routing; (H4) transparent model selection reduces employee confusion. H4 requires user testing, separate from model benchmarks.

**Product:** one unified model interface, model selection reasons, policy-managed projects, request traces, and a report of cost/quality/latency. GibbsFree Studio is a later real client, not the definition of the generic gateway. No reproduction of IBM's interface or proprietary implementation.

## 2. Research and implementation precedents

| Evidence | Implication for this project |
|---|---|
| RouteLLM (ICLR 2025) uses preference data for selecting between stronger and weaker models; reports more than 2x cost reduction in some evaluations while preserving quality [1]. | Compare strong vs weak choices, learn only after collecting labeled data, and report held-out cost-quality curves. Results do not transfer automatically. |
| FrugalGPT (2023) explores model cascades and reports large cost improvements on its tested tasks [2]. | Compare pre-inference selection to escalation after validation. Include the cost/latency of failed attempts. |
| LLMRouterBench (Findings ACL 2026) covers 400K+ instances, 21 datasets, and 33 models; its analysis identifies simple baselines as competitive with several advanced routers [3]. | Do not assume complexity is valuable. Start with deterministic model profiles and compare against simple alternatives and an offline oracle. Check data/model versions and license before reusing data. |
| LiteLLM documents model groups, latency/usage-based deployment selection, retries and fallback [4]. | Separate semantic model selection from deployment/load balancing. Do not reinvent a production gateway; implement routing policy in a pure module and later use provider adapters or LiteLLM for transport. |
| IBM Bob's April 2026 announcement describes multi-model orchestration and enterprise controls in software development [5]. | Real industry precedent, not a specification. Broaden workload types and make policy compilation inspectable. Vendor-reported product claims are not independent validation. |
| BFCL (ICML 2025) evaluates function calls including their structure [6]. | Treat tool-call ability as a capability requirement plus separately measured correctness, not a binary marker of intelligence. |
| PagedAttention (SOSP 2023) addresses KV-cache fragmentation and sharing [7]; Transformers explains per-layer K/V reuse [8]. | Local inference experimentation is distinct from hosted model routing. Measure prefill, decode, memory and concurrency; do not claim remote KV eviction control. |

## 3. Users and boundaries

| Persona | Example workload | Desired outcome | Candidate metrics |
|---|---|---|---|
| UX designer/researcher | Synthesize usability notes, critique flow | Traceable claims, no fabricated quotes | Supported claims, theme recall, rubric |
| Visual/product designer | Image critique, design alternatives | Relevant visual observations | Human blind rubric, image-grounded accuracy |
| Software engineer | Debug, generate function, explain architecture | Correct executable output | Test pass fraction, review rubric |
| Product manager | Extract requirements, synthesize PRDs | Complete, faithful structured output | Schema and field accuracy, blind rubric |
| Platform administrator | Set policy, monitor usage | Predictable limits and auditable decisions | Policy violation count, coverage |
| GibbsFree client (later) | Prompt to structured relaxation plan | Schema-valid plan respecting input | Tool argument validity, execution success |

Personas guide discovery and defaults; task and constraints determine routing. Ask four users for recent concrete examples, attempts, failures, current model selection, success criteria, privacy rules, and willingness to accept auto-routing. Use consented, sanitized examples only. Ask an IT/platform practitioner which policy inputs actually exist. Keep findings separate from hypotheses.

### Non-goals
No enterprise SSO, billing enforcement, real DLP, production multi-tenancy, distributed serving, arbitrary tool execution, full chat UI or model training in v0.1. Do not infer enterprise security from offline tests. Do not collect confidential employee prompts or documents.

## 4. External parameters: source of truth and trust

| Input | Authority | Update cadence / action |
|---|---|---|
| Organization model allowlist, data classes, deployment constraints, ceilings | Trusted administrator config | Versioned; intersect with project allowlist; deny unknown |
| Project resource and quality preferences | Authorized owner | Versioned; may tighten org limits, not loosen them |
| Job role, team membership | Trusted identity context (future) | Authenticated on each request; don't trust body values |
| Prompt, input modality, requested output size | User / client | Infer task using local approved classifier or explicit label; validate |
| Data classification | Trusted upstream label + project floor | Never downgrade based on untrusted input; unknown must block or request classification |
| Context/output limits, modalities, tool support, price | Provider specs/manual registry | Record model version, URL, effective date; revalidate periodically |
| Task quality, latency distribution, failures | Offline benchmark and live telemetry | Model/task/version/input-length cohort; sample count and timestamp; expire stale entries |
| Queue/availability/rate limits | Deployment telemetry | Snapshot before ranking; reject unavailable |
| User feedback | Explicit consent | Optional; biased/noisy signal; not ground truth or access-control input |

The prototype reads static JSON. Names and values are synthetic. In production model IDs also identify provider/deployment and policy approval (including retention, region and tenancy), not merely model weights. A local deployment label does not guarantee confidentiality.

## 5. Architecture and data flow

```text
Trusted org/project configuration   Versioned model registry
              |                             |
Authenticated client -> validated request metadata
              |                             |
              v                             v
       Policy compiler ----------> Effective settings
                                            |
                               Policy/capability filter
                                            |
                              Estimate cost/latency/quality
                                            |
                                Deterministic ranker
                                            |
                         decision + rejected model reasons
                                            |
                        [future] provider adapter + validator
                                            |
                        [future] usage/quality observations
```

- **Request**: project determined from authenticated context; task, sensitivity, required capabilities, input token count, maximum output count, optional tighter limits.
- **ModelProfile**: model/deployment ID, context/output limits, supported modalities and features, freshness/version, effective prices, availability, measured task quality and latency.
- **EffectiveSettings**: intersected model IDs, effective classification, mandatory capabilities, budgets and weights.
- **Decision**: model or explicit no-eligible status, estimate and reason for every candidate, settings, strategy and (future) policy/registry/profile versions.
- **ExecutionResult (future)**: provider request ID, actual token usage, status, validation result, TTFT and wall time, cost, attempts.

Keep pure selection independent of the LLM client. Recheck constraints when dispatching/falling back. Avoid logging prompt or attachment content by default.

## 6. Algorithms: compile external inputs into actionable settings

### 6.1 Policy compilation (hard restrictions)
Allowed model IDs = organization allowlist ∩ project allowlist ∩ classification-approved IDs.
Effective sensitivity = maximum of trusted project/request classes under defined ordering.
Cost ceiling = minimum of applicable ceilings; latency target = minimum of limits; quality floor = maximum of applicable floors. Required capabilities are the union of task, project and explicitly requested requirements. Normalize nonnegative project weights to sum to 1. The employee cannot change policy via an instruction in a prompt. If constraints conflict, return an explicit denial rather than silently relaxing them.

### 6.2 Candidate filtering
For every model, reject if not allowed, unavailable, required capability absent, estimated prompt tokens + reserved completion tokens exceed context, completion exceeds model limit, profile missing, quality estimate below floor, cost estimated above ceiling, or latency estimate above target. These last three are estimated feasibility filters rather than guarantees. A strict real-world spend limit requires atomic budget reservation and accounting; latency needs an end-to-end deadline. v0.1 neither executes nor bills.

### 6.3 Estimates and objective
For quoted per-million-token prices and reserved output:
C_hat = (input_tokens * input_price + reserved_output_tokens * output_price) / 1e6.
Real usage may include hidden reasoning, cached inputs, tool calls, retries, or non-token charges. Use provider-reported billing and a conservative accounting envelope later. Local inference cost needs utilization and hardware amortization, not a made-up API tariff.

Q_hat = measured task success/rubric mean (0–1) in a versioned validation cohort.
L_hat = measured duration statistic for task and token band (choose p95 for a latency target, report p50/p95). The current fixture has only one illustrative latency per task.
Rank eligible models by:
    S = wq Q_hat - wc C_hat/C_limit - wl L_hat/L_limit
with weights summing to one. Zero limits are special-cased after filtering. Ties use model ID for repeatability. Sensitivity analysis varies weights and limits; alternative simpler policy is minimize estimated cost subject to a quality floor and latency target. Do not present scores as confidence probabilities.

### 6.4 Beyond fixed rules
Offline task profiles first; then use an approved local classifier (keyword rules baseline, embedding classifier or logistic regression, with uncertain/unknown abstention). Estimate classifier overhead and error impact. Compare routing and cascade against each other. In a cascade, validate the first response and only escalate if policy, remaining deadline and budget allow. Count cumulative attempts. No retry on definitive invalid credentials or unsupported capability.
For adaptation: update p50/p95 from rolling windows or EWMA mean for latency; maintain failure counts; never update quality based solely on a successful HTTP status. Consider uncertainty intervals/smoothing with sparse samples. Later contextual bandits may explore only within approved candidates, with explicit evaluation and guardrails. No adaptive algorithm ships in v0.1.

## 7. Evidence and evaluation plan

1. **Discovery**: 4 interviews, 3–5 sanitized representative prompts each. Record actual observed workflow and success criteria. Add synthetic/public prompts for coverage, label source. Do not equate role with task.
2. **Pilot**: 40 prompts (10 per persona), around three candidate models; run each model on each prompt with fixed model ID, settings and prompt template, repeat where stochastic; capture token usage, p50/p95, failures. Then target 100–200 prompts if feasible.
3. **Task metrics**: extraction exact field/schema accuracy; code deterministic test pass in a safe isolated harness; task/tool planning argument and execution validity; UX synthesis supported claims, omissions and blinded human rubric; design critique blind grounded rubric; PM requirements field accuracy. Don't use model self-evaluation as truth. Record disagreements and rubric definitions.
4. **Splits**: group paraphrases and documents/workflows into the same split (e.g. train 60%, calibration 20%, held-out 20%). Never fit performance profiles or weights on test results. Use public datasets such as LLMRouterBench/BFCL selectively, respect license and avoid overlap.
5. **Compare** on held-out requests: strongest eligible, cheapest eligible, random eligible (seeded), static task lookup, weighted policy ranker, offline best-possible eligible oracle (uses result labels only after the fact). Add cascade when execution and validation exist.
6. **Report** task success, mean and p95 end-to-end cost/latency (including classifier, failures, retries), eligible coverage, refusal rate, policy violations, actual budget overrun count, and cost per successful request. Report quality conditional on coverage AND on all requests (failed/denied requests count as unsuccessful; report policy-denied separately). Compare matched coverage and quality. Bootstrap paired confidence intervals by prompt group; report subgroup sample sizes.
7. **Hypothetical acceptance targets** (refine after pilot): zero observed policy breaches in test suite, at least 20% lower aggregate cost vs strongest eligible at no more than 3 percentage-point quality loss on a matched test set, report confidence intervals and failures. No guarantee this is achievable. User study compare manual selection vs auto on model decision time, satisfaction and successful task completion; no claim of causal improvement from a small convenience sample.

Suggested JSONL observation fields: prompt_id, group_id, persona, task, sensitivity, model_version, deployment_id, profile_date, repetition, configuration_hash, input_tokens, output_tokens, billed_cost_usd, ttft_ms, elapsed_ms, success, rubric_scores, error_kind. Keep raw confidential data out.

### 7.1 Benchmark strategy: public replay first, enterprise pilot second

Separate three questions: (1) how well an individual model performs a task, (2) whether the router selects an appropriate model under the applicable policy, and (3) whether the application completes a real workflow. The gateway owns (1) and (2); GibbsFree provides an application-level test of (3).

**Research precedent.** RouteLLM trained model-selection policies from preference data and evaluated routing between GPT-4 and Mixtral 8x7B on MMLU (multiple-choice accuracy), GSM8K (math answer accuracy) and MT-Bench (judge-based open-ended scoring). It varied the fraction of stronger-model calls and measured the cost/performance trade-off, rather than evaluating the router as a question-answering model [1]. LLMRouterBench offers standardized model outcomes across 33 models and 21 datasets, making offline routing replay a useful first experiment [3]. Benchmark results are specific to model versions, evaluation protocols and task distributions; they are not universal capability ratings.

**Stage A — public offline replay (highest priority for the two-day sprint).**
- Inspect the LLMRouterBench repository and data files before choosing a subset. Confirm license, model versions, actual schema, response scores, token usage, pricing assumptions and available latency measurements. Do not assume every requested field is present.
- Select a small common model pool (ideally 2–3 models) and an overlapping set of questions from contrasting task categories, such as code, math/reasoning and knowledge. Start with ~100–300 cases with complete outcomes for every compared model; expand only if needed. BFCL is a separate tool-use benchmark; Spider 2.0 is a separate text-to-SQL/workflow benchmark [6, 9]. Neither is required for the first replay.
- Import the outcomes into a neutral long-format table indexed by benchmark, question/group ID and exact model version: task, model, observed score, score definition, measured/estimated cost, observed latency if supplied, and provenance. Store missing data as unknown, never invent values or zero-fill them. If prices must be estimated from tokens, snapshot and document the price sources.
- Split by prompt group before estimating model profiles (e.g. 60/20/20 train/calibration/test); use the first two splits for task profiles and weight tuning. Keep labels and model outcomes for test questions hidden from the routing policy. The evaluator looks up the chosen model's recorded outcome after routing. This is offline counterfactual replay, not live inference.
- Compare weighted router, cheapest eligible, strongest eligible, seeded random eligible, task-only lookup, and a hindsight oracle on the same eligible candidates. The oracle sees labels only for retrospective analysis, never real-time decisions. Apply identical policy constraints to every baseline. Governance scenarios may be synthetic; label them as such.
- Plot cost versus task success as weights/quality targets change; include coverage, failures, policy violations, and per-task sample counts. If benchmark cost data are missing, report performance-only results or transparently estimated cost; do not make unsupported actual-cost or latency claims. Offline replay cannot measure current provider behavior, live routing overhead, retries or cascade behavior without the required observations.

**Stage B — original enterprise evaluation (small live pilot).**
Use the four personas to discover representative tasks, not to assume which model is best. Target 40 sanitized or synthetic/public prompts (~10 per persona), three models = 120 initial calls before repeats; reduce to a 10–20 prompt smoke test if the sprint or approved spending limit is tight. Maintain an independent held-out set and label the small sample as preliminary. Treat public benchmark results as general evidence and enterprise tasks as application-specific evidence; do not silently pool scores with incompatible meanings. Use actual provider usage and timings, record failures and all attempts, and preserve the original rubric.

| Evaluator | Input and scoring |
|---|---|
| CodeEvaluator | Run prewritten tests against generated code in a restricted isolated environment; report pass fraction and task-level success. |
| ExtractionEvaluator | Parse and validate JSON; compare fields against labeled expected values; distinguish schema validity and semantic correctness. |
| RubricEvaluator | Blind human assessment of supported claims, omissions and relevance for UX/design/PM tasks; an independent LLM judge may supplement, not replace, validation. |
| SQLQueryEvaluator (later) | Execute safe read-only queries against a frozen database, compare result sets with expected records; handle order/tolerance only as specified. |
| ToolCallEvaluator (later) | Validate correct function selection, arguments, allowed scope and actual task completion. Follow BFCL's distinction between structural and executable evaluation [6]. |

Implement an evaluator protocol such as evaluate(task, response) -> EvaluationResult(score, success, rubric_details, error_kind). Benchmark collection and routing replay are separate: the collector runs models and evaluates their outputs; the replay runner selects a model and reads its held-out result. Use JSONL or SQLite initially, with reproducible manifests, versions and split IDs; no production database is necessary for the gateway MVP. Do not execute arbitrary model-generated SQL or code against real company systems.

**Milestone acceptance:** a reproducible offline replay and baseline comparison with a documented data manifest; a real API smoke test if credentials and explicit spending permission are available; an honest report of limitations. Quantitative improvement is a hypothesis, not a condition to manufacture a positive result.

## 8. LLM concepts to demonstrate explicitly

- **Tokenization/context:** measure with each model's tokenizer (including system/tool messages, image tokens where applicable); reserve output, don't approximate with character count for hard capacity limits. The core accepts trusted precomputed token counts, which is an intentional limitation.
- **Autoregressive generation:** prefill processes prompt; decode generates successive tokens from conditional distribution. Temperature/top-p affect sampling and reproducibility. TTFT and time per output token measure different bottlenecks.
- **Attention + KV cache:** for L transformer layers, H_kv KV heads, head dimension d, T cached tokens and b bytes per element, approximate KV memory per sequence = 2 L H_kv d T b bytes excluding allocator overhead, sharing or sharding. GQA changes H_kv. Caching avoids recomputing previous K/V while attention still reads context. Cache eviction may mean reclaiming whole sequences/prefix blocks vs truncating live attention context; the latter can change output quality. Do not mix these.
- **Local inference lab (optional):** use an owned local model with a simple generation loop or simulator; compare cached vs uncached decode with same tokens, then FIFO vs LRU vs recomputation-aware eviction of inactive cache entries under memory limit; collect hit rate, memory, recomputed tokens, latency and output equivalence where applicable. Hosted gateways cannot control underlying KV tensors.
- **Structured output/tool use:** JSON validity is not semantic correctness; validate schema, allowed tool and arguments. Models propose tool calls; application executes approved deterministic functions. GibbsFree validates scientific constraints and requires confirmation for expensive/ambiguous runs.
- **Quality uncertainty:** model leaderboard aggregates don't imply per-request accuracy; use task cohort estimates and held-out comparisons. If a candidate is unprofiled, abstain or explicitly benchmark it offline.

## 9. Milestones and Astra handoff

| Stage | Deliverable | Exit criterion |
|---|---|---|
| 0 (provided) | Pure compiler/router, fixture configs, decision trace, unit tests | Offline tests pass; no policy bypass in covered cases |
| 1 | User interviews + data schema + actual model registry | Model spec sources and assumptions recorded; 40 prompt pilot designed |
| 2 | Provider protocol and two real adapters, explicit local classification boundary | Real calls report usage/errors; no requests outside allowed policy; credentials in environment only |
| 3 | Pilot and held-out benchmark CLI | Reproducible data manifest, baseline tables, cost/quality curves; no fixture values represented as measured |
| 4 | Thin FastAPI endpoint + auth/project binding + budget reservations | Trusted identity mapped server-side; fail closed; concurrency tests; retries respect remaining resources |
| 5 | GibbsFree integration | Natural language -> validated tool plan -> simulation; gateway independent of scientific code |
| stretch | Cascade, adaptive latency, local KV lab, UI | Evidence-driven; compare against baseline before claiming improvements |

**Decisions intentionally left to the author:** model/provider selection and spend cap; task taxonomy after interviews; quality rubric and acceptable loss; classifier approach; allocation of local GPU costs; whether private data may ever be hosted; evaluation split and ownership. Do not optimize the architecture before those choices are documented.

**Astra instructions:** read this document and README first. Run the tests; explain existing code and each assumption. Ask the author to approve milestone 1 choices; implement one small milestone per iteration, with tests and an ADR describing alternatives and reasons. Preserve pure policy compiler and decision traces; never silently relax constraints. Keep fixture and actual results separate; no made-up metrics. No calls to providers without credentials and explicit spend budget. This is a starting point for the author's engineering, not a finished production service.

## 10. Decision-by-decision collaboration workflow (Astra)

**Working agreement:** The author owns architecture and engineering judgment. Astra acts as a technical tutor, research partner, and implementation collaborator. Move quickly through small, meaningful decisions instead of either generating the whole application in one pass or turning the process into a lecture.

For each architectural decision, follow this loop:

1. **Frame the next decision.** Identify the specific problem, why it matters now, what was already decided, and any dependencies. Focus on one major decision at a time.
2. **Teach the fundamentals.** Briefly explain the relevant LLM or systems concept, with a concrete example tied to the gateway. Define unfamiliar terms without assuming prior knowledge.
3. **Present realistic alternatives.** Usually 2–3 options, including the simplest viable baseline. Compare correctness, complexity, cost, latency, reliability, governance, testability and future extensibility where relevant. Cite papers or official documentation when useful; distinguish evidence from assumptions.
4. **Recommend, then discuss.** Give a reasoned recommendation and explain what would change it. Ask the author to choose, challenge assumptions, or suggest an alternative. **Wait for the author's decision before implementing a substantial architectural change.** If the author wants a small experiment to resolve uncertainty, agree on the experiment rather than prematurely choosing a design.
5. **Implement only the agreed increment.** Keep changes small, readable, and aligned with existing interfaces. Use AI assistance freely for boilerplate, but explain the essential algorithm and any non-obvious code.
6. **Test and reflect.** Run relevant tests, demonstrate the behavior, report failures and limitations honestly, and show how the result supports or challenges the design rationale. Briefly check that the author can explain the key concept; offer deeper explanation on request.
7. **Record and advance.** Add a short architectural decision record (ADR); update this document or the milestone checklist only where needed. Present the next decision and repeat.

**Keep the pace fast:** routine refactoring, obvious syntax fixes, and test boilerplate do not require individual approval. Reserve the discussion loop for choices that affect behavior, interfaces, security, evaluation, or the long-term architecture. Group closely related low-risk choices and ask concise questions. Do not silently choose a major architecture just to finish a milestone.

### Suggested first decision sequence (provisional)

- What is the enterprise workload and what constitutes success?
- What inputs are available from the company, project, user and providers, and which are trusted?
- Which task taxonomy and model capability fields should the registry use?
- Which actual models and providers should be compared, under what experiment budget?
- How should tasks be identified and when should the system abstain?
- How should external inputs compile into effective hard constraints and soft objectives?
- How should quality, cost and latency be measured and the eligible models ranked?
- What execution, validation and fallback contracts should the gateway expose?
- What baseline experiments demonstrate improvement, and what results warrant iteration?
- When is the gateway ready to integrate with GibbsFree, and which adaptive routing or KV-cache experiments are worth adding?

These are starting questions, not predetermined answers. Reorder when discovery or experiments reveal a dependency.

### Minimal ADR template

Save one short record per consequential decision in docs/adr/ (e.g. 001-task-taxonomy.md).

- **Decision / status / date**
- **Context and constraints**
- **Alternatives and trade-offs**
- **Chosen approach and author's rationale**
- **Evidence or assumptions**
- **Verification:** test, experiment, or observable acceptance criterion
- **Revisit trigger:** what new evidence would justify changing the decision?

The learning output is as important as the software: maintain a trace of what the author understands, chose, tested and revised. The goal is a working, defensible system that the author can independently explain and extend.

## 11. Second workstream — GibbsFree Studio scientific data and integration

**Priority:** finish a defensible gateway MVP first. GibbsFree remains the separate flagship application and first real client. Do not require its database, MLIP or frontend to complete the gateway experiment. The gateway exposes model selection/generation and supports tool-call capability as a generic requirement; GibbsFree owns scientific data access, tool execution, simulation and validation.

### 11.1 Data sources and small seed database

| Source | Intended use | Provenance |
|---|---|---|
| Catalysis-Hub | Adsorption/reaction energies, surface geometries and related calculation/publication metadata. Preferred initial retrieval dataset, subject to availability/license. | [10] |
| Open Catalyst Project (OC20) | Selected DFT relaxation structures, energies and forces; useful for MLIP experiments. Do not download the full dataset for the MVP. | [11] |
| Materials Project | Bulk crystal structures and calculated material properties, where API access is available. | [12] |
| ASE DB (SQLite backend) | Local atomic structure storage, calculator information, energy/forces, constraints, searchable metadata. | [13] |

Start with 50–100 curated records covering a small catalyst family (e.g. Pt/Ni/Cu surfaces and CO adsorption where matching records actually exist). This is a proposed target, not a claim that matching data already exist. Verify source access and license; retain source record IDs, publication identifiers, dataset version, original units, calculation method/settings and ingestion date. Never substitute invented scientific values for missing data. Preserve raw provenance; normalize the fields needed for retrieval. Distinguish imported DFT values from generated MLIP predictions.

### 11.2 Storage and access options

Recommended initial design: ASE DB on SQLite for atomic structures and calculation properties, plus lightweight SQLite metadata/job tables (or equivalent validated metadata) for application workflows. Link structures via stable IDs. Avoid a vector database unless unstructured literature retrieval becomes a demonstrated requirement.

Proposed logical collections:
- structures: ID, source, formula, facet, adsorbate/site, geometry reference, constraints, periodicity and cell.
- calculations: ID, structure ID, calculator/version, method/settings, energy and units, force metric, convergence flag, reference state, provenance.
- simulation_jobs: ID, requested workflow spec, input/output structure IDs, status, timestamps, failure/convergence details, trajectory reference.
- references: publication/dataset identifiers, version, license and source URL.
- adsorption results: linked clean slab, adsorbed system and reference calculations, formula/definition, units and method comparability.

Three data access paradigms:
1. Text-to-SQL for flexible structured analytics (Spider 2.0 illustrates the difficulty of schema interpretation and multistep enterprise SQL).
2. RAG for unstructured papers or notes; separate retrieval quality from generation quality.
3. Typed tool calling for controlled scientific execution. Prefer this first for GibbsFree: the model proposes parameters, the application validates and executes a parameterized query or simulator. No arbitrary SQL writes or arbitrary Python execution.

Example tool contracts (proposed, not implemented):
- find_structures(material, facet, adsorbate, site, method)
- get_structure(structure_id)
- find_calculations(structure_id, method, converged_only)
- build_surface(material, miller_indices, size, vacuum)
- run_relaxation(structure_id, calculator_id, constraints, fmax, max_steps)
- compare_adsorption_energies(calculation_ids, reference_definition)

Validate tool arguments, data access, budget, calculator element coverage and scientific inputs. Require user clarification if a value changes scientific meaning and is ambiguous; confirm expensive computations. Write access is controlled by deterministic application code. Preserve evidence IDs and results in the final answer. Restrict retries, runtime and compute usage.

### 11.3 End-to-end demonstrator and evaluation

Target request: "Compare CO adsorption on Pt(111), Ni(111), and Cu(111). Retrieve existing calculations where available, and relax missing configurations."

Route the intent through the gateway; query records; assess method/reference comparability; build missing structures; run approved ASE/MLIP jobs; check convergence; save artifacts; compare adsorption energies only when the clean slab, adsorbed system, references, calculator/method and conventions are compatible. Distinguish predicted vs reference values. Geometry relaxation alone does not establish Gibbs free energy; vibrational/thermal/entropy corrections require additional methods and conditions.

Test with a frozen small database: correct retrieval IDs, missing-data detection, valid tool arguments, policy compliance, job completion and convergence reporting, grounded interpretation. Compare the same workflow under different LLM selections. These real tool-use observations may later inform gateway task profiles, but remain independent of general public benchmark results. Do not claim scientific accuracy or DFT equivalence without validation.

## 12. Two-day sprint plan — gateway first

This is a time-boxed target (~8–9 focused hours/day), assuming access to the repository, public benchmark files and usable credentials. The author and Astra use the decision-by-decision loop in Section 10 throughout. Spend time on reasoning and evidence, not feature count. Do not skip major design discussions to meet the deadline.

| Day 1 — research and core | Time | Output |
|---|---:|---|
| Read RouteLLM / LLMRouterBench methods, inspect available data | 1.5 h | Data feasibility + benchmark decision |
| Finalize problem, task taxonomy and constraints | 1 h | Approved scope/ADR |
| Review registry and policy compiler | 1 h | Harden validated settings and trusted inputs |
| Review and extend routing algorithms | 1.5 h | Explainable ranked decision, eligible baselines |
| Integrate model providers, subject to approval/credentials | 2 h | Two adapters or a documented offline-only path |
| Test invariants and run demo | 1 h | Passing tests, traceable selection |
| **Total** | **8 h** | **Working routing MVP** |

| Day 2 — evaluation and demonstration | Time | Output |
|---|---:|---|
| Import a public benchmark subset and set group-wise splits | 1.5 h | Versioned manifest and validated records |
| Implement evaluator/replay runner | 2 h | Reproducible benchmark CLI |
| Compare routing strategies and optionally run live smoke test | 1.5 h | Matched baseline outcomes |
| Analyze results and iterate on calibration split only | 1.5 h | Cost-quality curve, limitations, final held-out evaluation |
| Build a minimal CLI or small demonstration interface | 1 h | Visible policy and decision explanation |
| Document findings, ADRs and polish GitHub | 1 h | Reproducible portfolio README |
| **Total** | **8.5 h** | **Preliminary evaluated MVP** |

**Day 2 exit criteria:** one defensible engineering experiment, deterministic policy/compiler tests, at least cheapest/strongest eligible and weighted baselines, traceable outputs and a concise README. Report what actually worked. A small public replay with no live API is acceptable if access or spending blocks real calls; do not represent it as a live service. If public data cannot be imported within the timebox, document the blocker and run clearly labeled fixtures plus a small approved real pilot if feasible. Extend into day 3 rather than invent results.

**Defer:** enterprise SSO, production-grade budget enforcement, full UI, complex classifier training, SQL and function-calling benchmark integration, adaptive routing, local KV-cache labs, GibbsFree database ingestion and autonomous simulations. After the gateway MVP, prioritize a credible measured evaluation (allow 1–2 more days if required), then begin the GibbsFree data workstream. Rough estimates: adaptive routing 1–3 additional days, seed database/tool integration 3–5 days, autonomous relaxation 3–7 days; these depend on the existing scientific backend and compute access.

**Astra kickoff:** read README and this entire document, run existing tests, summarize the current scaffold and clearly identify the first unresolved decision: which public benchmark subset, model pool, and evaluation fields are feasible and why? Walk through the options and wait for the author's choice. Keep the two-day sprint as a prioritization aid, not permission to autonomously implement the whole system. At the end of each work block, summarize what was learned, implemented, tested, and what decision comes next.

## References (accessed 2026-12-19)

[1] Ong et al., RouteLLM: Learning to Route LLMs from Preference Data, ICLR 2025. https://arxiv.org/abs/2406.18665 ; https://proceedings.iclr.cc/paper_files/paper/2025/hash/5503a7c69d48a2f86fc00b3dc09de686-Abstract-Conference.html

[2] Chen, Zaharia, Zou, FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance, 2023. https://arxiv.org/abs/2305.05176

[3] Li et al., LLMRouterBench: A Massive Benchmark and Unified Framework for LLM Routing, Findings ACL 2026. https://aclanthology.org/2026.findings-acl.1881/ ; https://github.com/ynulihao/LLMRouterBench

[4] LiteLLM documentation, router strategies, deployment groups and reliability. https://docs.litellm.ai/docs/router/learn/strategies ; https://docs.litellm.ai/docs/router/learn/concepts

[5] IBM, Introducing IBM Bob, April 28, 2026. https://newsroom.ibm.com/2026-04-28-introducing-ibm-bob-ai-development-partner-that-takes-enterprises-from-ai-assisted-coding-to-production-ready-software

[6] Patil et al., Berkeley Function Calling Leaderboard: From Tool Use to Agentic Evaluation of Large Language Models, ICML 2025. https://proceedings.mlr.press/v267/patil25a.html

[7] Kwon et al., Efficient Memory Management for Large Language Model Serving with PagedAttention, SOSP 2023. https://arxiv.org/abs/2309.06180

[8] Hugging Face Transformers, How caching works. https://huggingface.co/docs/transformers/main/cache_explanation

[9] Lei et al., Spider 2.0: Evaluating Language Models on Real-World Enterprise Text-to-SQL Workflows. https://arxiv.org/abs/2411.07763 ; https://spider2-sql.github.io/

[10] Winther et al., Catalysis-Hub.org, an open electronic structure database for surface reactions. Scientific Data (2019). https://www.nature.com/articles/s41597-019-0081-y ; https://docs.catalysis-hub.org/en/latest/topics/index.html

[11] Chanussot et al., Open Catalyst 2020 (OC20) Dataset and Community Challenges. ACS Catalysis (2021). https://doi.org/10.1021/acscatal.0c04525

[12] Materials Project, downloading data / API documentation. https://docs.materialsproject.org/downloading-data/how-do-i-download-the-materials-project-database

[13] ASE documentation, A database for atoms. https://docs.ase-lib.org/ase/db/db.html

Additional references and benchmark-method discussion consulted 2026-12-20.
