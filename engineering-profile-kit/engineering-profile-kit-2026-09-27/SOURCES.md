# 공식 출처

검토일: 2026-09-27. 기능 검토는 공식 문서/저장소를 사용했다. 사용자 머신의 설치본과 같은 revision을 확인한 목록은 아니며, 설치 시 immutable revision을 따로 해상한다.

## 하네스와 표준

- https://github.com/can1357/oh-my-pi
- https://omp.sh/docs/context-files
- https://omp.sh/docs/skills
- https://omp.sh/docs/roles
- https://omp.sh/docs/approvals
- https://omp.sh/docs/plugins
- https://omp.sh/docs/mcp
- https://omp.sh/docs/code-intelligence
- https://developers.openai.com/codex/guides/agents-md
- https://developers.openai.com/codex/skills
- https://developers.openai.com/codex/mcp
- https://developers.openai.com/codex/plugins
- https://developers.openai.com/codex/hooks
- https://agentskills.io/specification
- https://modelcontextprotocol.io/specification/latest

## 도구

- Ponytail: https://github.com/DietrichGebert/ponytail
- Caveman: https://github.com/juliusbrussee/caveman
- Headroom: https://github.com/headroomlabs-ai/headroom
- Context Mode: https://github.com/mksglu/context-mode
- Taste Skill: https://github.com/leonxlnx/taste-skill
- StyleSeed: https://github.com/bitjaru/styleseed
- Graphify: https://github.com/Graphify-Labs/graphify
- Cua: https://github.com/trycua/cua
- LLM Wiki: https://github.com/nashsu/llm_wiki
- Superpowers: https://github.com/obra/superpowers
- Context7: https://github.com/upstash/context7
- Serena: https://github.com/oraios/serena
- Vercel Skills CLI: https://github.com/vercel-labs/skills
- Ruler: https://github.com/intellectronica/ruler
- RTK: https://github.com/rtk-ai/rtk
- QMD: https://github.com/tobi/qmd
- Repomix: https://github.com/yamadashy/repomix
- CASS: https://github.com/dicklesworthstone/coding_agent_session_search
- Beads: https://github.com/gastownhall/beads
- Playwright CLI: https://github.com/microsoft/playwright-cli
- Playwright MCP: https://github.com/microsoft/playwright-mcp
- Chrome DevTools MCP: https://github.com/ChromeDevTools/chrome-devtools-mcp
- agent-browser: https://github.com/vercel-labs/agent-browser
- browser-use: https://github.com/browser-use/browser-use
- Figma MCP: https://developers.figma.com/docs/figma-mcp-server/
- Anthropic Skills: https://github.com/anthropics/skills
- Vercel Agent Skills: https://github.com/vercel-labs/agent-skills
- Unity MCP (CoplayDev): https://github.com/CoplayDev/unity-mcp
- Dart / Flutter MCP: https://dart.dev/tools/mcp-server
- GitHub CLI: https://github.com/cli/cli
- GitHub MCP Server: https://github.com/github/github-mcp-server
- Sentry MCP: https://github.com/getsentry/sentry-mcp
- ast-grep: https://github.com/ast-grep/ast-grep
- Promptfoo: https://github.com/promptfoo/promptfoo
- MCP Inspector: https://github.com/modelcontextprotocol/inspector
- chezmoi: https://www.chezmoi.io/
- mise: https://github.com/jdx/mise
- Nix / flakes: https://nixos.org/manual/nix/stable/command-ref/new-cli/nix3-flake.html
- uv: https://github.com/astral-sh/uv
- Dev Containers CLI: https://github.com/devcontainers/cli
- just: https://github.com/casey/just
- Lefthook: https://github.com/evilmartians/lefthook
- Semgrep: https://github.com/semgrep/semgrep
- Gitleaks: https://github.com/gitleaks/gitleaks
- Trivy: https://github.com/aquasecurity/trivy
- OSV-Scanner: https://github.com/google/osv-scanner
- Ruff: https://github.com/astral-sh/ruff
- Pyright: https://github.com/microsoft/pyright
- cargo-nextest: https://github.com/nextest-rs/nextest
- cargo-deny: https://github.com/EmbarkStudios/cargo-deny
- ShellCheck: https://github.com/koalaman/shellcheck
- actionlint: https://github.com/rhysd/actionlint
- Hyperfine: https://github.com/sharkdp/hyperfine
- Hypothesis: https://github.com/HypothesisWorks/hypothesis
- proptest: https://github.com/proptest-rs/proptest
- fast-check: https://github.com/dubzzz/fast-check
- ripgrep: https://github.com/BurntSushi/ripgrep
- fd: https://github.com/sharkdp/fd
- jq: https://github.com/jqlang/jq
- pre-commit: https://github.com/pre-commit/pre-commit

## 사용자 제공 원문

reference/agents.original.md: 첨부 agents.md의 바이트 동일 보존본. 행별 이관 위치는 MIGRATION_MAP.ko.md를 참조한다.

## 사실과 제안의 구분

도구가 무엇을 제공하는지, 기본 discovery 경로, 문서화된 hook 동작은 출처 기반 사실이다. core/프로필 분리, 우선순위, 3-worker 기본값, 도구 선택·비활성 정책, 시험 목록은 사용자의 지침을 바탕으로 설계한 제안이다. 절감률·품질 향상률·모델 간 일관성 점수는 측정하지 않았으며 주장하지 않는다.
