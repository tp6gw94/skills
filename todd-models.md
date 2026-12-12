# Todd mode subagent model configuration, maintained by hand. One line per role. ~/.agents/pstack-models.md does not apply.
# `inherit-parent` or `auto` runs on the parent chat model (omit the subagent `model`). Alias entries in a panel list still count toward its fan-out.
# budget: unlimited (max); explicit per-role efforts below take precedence.
# Pi model values use provider/id:effort; the effort suffix is a subagent reasoning override, not part of the registry model ID.
# DeepSeek uses :max with the current registered thinkingLevelMap.
# Gateway Muse and GLM use Pi's generic Anthropic thinking budget for :high.
# Fallback policy: if a primary model is unavailable because of authentication, quota, rate limits, provider outage, or model resolution failure, retry the affected role with its fallback below and report the switch. Do not switch for task/tool failures or silently lower reasoning.
# Apply fallbacks to every occurrence, including panel entries. Preserve the panel count. These are agent instructions, not provider-side automatic failover.
# fallback: opencode-go/deepseek-v4.1-flash:max -> openai-codex/gpt-6-luna:max
feature, refactoring: openai-codex/gpt-6-luna:max
code-simplifier: openai-codex/gpt-6-luna:max
bug-fix: openai-codex/gpt-6.2-sol:medium
perf-issue: openai-codex/gpt-6-luna:max
hillclimb: openai-codex/gpt-6-luna:max
judgment and prose: openai-codex/gpt-6.3-astra:medium
hardest tasks: openai-codex/gpt-6.3-astra:medium
runtime verification: openai-codex/gpt-6-luna:max
how explorer: openai-codex/gpt-6-luna:max
how explainer: openai-codex/gpt-6.2-sol:medium
why investigators: openai-codex/gpt-6-luna:max
why synthesizer: openai-codex/gpt-6.2-sol:medium
reflect tooling: openai-codex/gpt-6-luna:max
reflect judgment, divergent, synthesizer: openai-codex/gpt-6.3-astra:medium
arena runners: openai-codex/gpt-6-luna:max, openai-codex/gpt-6-luna:max
arena cross-judge pool: openai-codex/gpt-6.3-astra:medium
swarm workers: openai-codex/gpt-6-luna:max, openai-codex/gpt-6-luna:max
architect runners: openai-codex/gpt-6.2-sol:high
