# ENV: start here (this folder is FOR CLAUDE; results for the human go to ../OUTPUT)

## Project in one paragraph
Goal: clean bottom-up growth of a vanadium-nitride MXene (V2N-type, V-N-V sandwiches + terminations) as a film on a substrate; no intercalation;
constant-composition precursor feed; layer sequence written by a *surface state machine* (ring counter of ~5-6 clocks: V, N, V, spacer phases, optional etch),
not by external modulation. Spacer/termination = Cl, O, F, A-element (open question, decided by computational screening). Catalysis is allowed in precursors
and in the spacer layer (catalyst poisoned by nitride = switch). Substrate is a design variable (Al, alloys, doped, Ni or other metal sublayer).
Full machine-readable state: `STATE.json`. Human-facing results: `../OUTPUT/README.md`. Reference PDFs: `../Inbox/refDoc/`.

## Start procedure (do this first in any new chat)
1. The GitHub token is in the **project instructions** of the claude.ai project MXn (not in chat): read it from there, do not ask for it again; do NOT store it in memory, files or commits. Clone with a header, never put the token in a URL or in `.git/config`:
   `AUTH=$(printf 'USERNAME:%s' "$TOKEN" | base64 -w0); git -c http.extraheader="AUTHORIZATION: basic $AUTH" clone https://github.com/czts-spec/MXn.git`
   The repo is PUBLIC: never commit secrets. Prefer a fine-grained token (repo contents + actions, this repo only); never echo the token in replies or logs.
2. `bash ENV/bootstrap.sh && source ENV/env.sh` (ASE + micromamba + QE 7.x; ~3-5 min). Pseudopotentials are already in `ENV/pseudo` (PAW pslibrary 1.0.0 generated with ld1.x).
3. Read `ENV/STATE.json` (state, results, rejected hypotheses, next steps), then `OUTPUT/README.md`.
3b. **Knowledge base:** `KB/README.md` → `KB/GAPS.md` (what the project lacks) → `KB/INDEX.md` (37 PDFs + 3 links, ranked). Verify quotes with `python3 KB/tools/kb.py build && kb.py find "regex" -d <id>`. Выжимка по авторскому формализму «геометрия ограничения» (`Inbox/LD`): `KB/topics/geometry-over-chemistry.md`. Missing sources/prompts for external agents (Qwen4, Gemini, Z, Perplexity): `SEND/`; their replies go to `Inbox/replies/`.
4. Heavy compute: **GitHub Actions** (public repo, 4 vCPU / 16 GB per job, up to 20 parallel jobs, 6 h/job) instead of the sandbox (1 core, ~3.9 GB, 300 s per tool call).
   Dispatch: `curl -X POST -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" https://api.github.com/repos/czts-spec/MXn/actions/workflows/slabs.yml/dispatches -d '{"ref":"main"}'`
   Poll: `GET /repos/czts-spec/MXn/actions/runs?per_page=5`; results are committed by the `collect` job into `OUTPUT/slabs/`.
   Add new workflows under `.github/workflows/`, new drivers under `ENV/src/`.
5. Subagents: the claude.ai chat runtime has none (checked 2026-12-08). Parallelism = GitHub Actions matrix (`.github/workflows/`) + `ProcessPoolExecutor`; external agents via `SEND/`. If the runtime offers them (e.g. Claude Code), use them for parallel literature checks and parallel DFT-analysis tasks.

6. **Gemini / Google AI Studio** (проект `gen-lang-client-0143501495`): из песочницы недоступен; вызов только через Actions `gemini.yml`, секрет `GEMINI_API_KEY`. Инструкция, лимиты, приватность: `ENV/gemini/README.md`. Неопубликованное (`Inbox/LD`) в Gemini не слать: free-tier данные идут на обучение.

## Working rules (user preferences)
- Reply in Russian (user mixes Russian + English technical terms), terse, action-oriented, no filler.
- Develop/run scripts through the code tool; show source, execution logs, final results and list of saved files.
- On any tool error/unavailability: report it immediately, estimate current chat context length (tokens/characters), emit a full JSON "MACHINE TRUTH" (physical models, parameters, status, rejected hypotheses) and instructions for transferring context to a new chat.
- Verify claims against sources (web search / fetch); mark what is memory-based or unverified. Do not rush; the user wants the machine understood before computation.
- Save deliverables for the user into `OUTPUT/` (and to /mnt/user-data/outputs if available).

## Gotchas learned the hard way
- apt `quantum-espresso` 6.7 crashes (buffer overflow) at pseudopotential read: use conda-forge `qe` (7.6).
- Do not name a script `queue.py` (shadows the stdlib module, breaks scipy import).
- Background processes die when a tool call returns; tool calls are limited (300 s): chunk long jobs (`max_seconds` in QE) or use Actions.
- Long data lines in ld1.x UPF files break old QE readers: `bootstrap`/pseudo files are already re-wrapped.
- I2 in a 12 A box exceeded 3.9 GB RAM (OOM) at 45/360 Ry: use 9 A box. Molecules: Gamma only, smearing needs tot_magnetization for triplets.
- All energies use PBE+D3 and 45/360 Ry (slightly below suggested cutoffs for F, Br, Ru): compare only numbers computed with identical settings.
- V-based screening has no Hubbard U yet; Fe/Ni treated ferromagnetic; B2 V-M mixing proxy is unreliable for Al, Zr, Ni (real intermetallics differ).
- Actions artifacts and logs cannot be downloaded from the sandbox (blob domain blocked): results are committed by the workflow (`ENV/src/commit_results.sh`); re-collect an old run with `collect.yml` (input `run_id`).
- Workflow YAML: never put a colon inside an unquoted `run:` command (use `run: |`); validate with `yaml.safe_load` before pushing. `nk` pools must not exceed MPI processes.
- Do NOT delete old failed workflow runs (user decision): they stay in the Actions list as history, e.g. runs 48936911280 and 48936910265 (invalid YAML in commit 28045e8, fixed in 735d421).
