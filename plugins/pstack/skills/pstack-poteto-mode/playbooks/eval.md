### Eval

**You own the experiment design. Plan, blind, run, synthesize.** Use direct verification for mechanical fixes and add only controls that could change the decision.

**Non-negotiables for blinding:**

- No `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate`, or `pstack-arena` in any directory, file, or prompt the candidate sees.
- The candidate prompt looks like an organic user request. State the goal, not the meta.
- No chain-eliciting cues. Don't ask the candidate to list which skills, principles, or files they applied. Ask for design notes generally and grade chain-following from code shape, not self-report.
- Sanitize directory and slug names. Use project-shaped names a user might pick.
- Don't tell the candidate other candidates exist.
- The judge can know it's judging but sees outputs by sanitized label only, never by model name.
- Comparing two variants: one judge scores both sets in a single pass on one scale, blind to which set each came from. For pairwise judgments, swap A/B order across two passes and count reversals as ties. Check whether the judge consistently prefers longer outputs.

**Steps:**

1. **Preregister.** Freeze variants, paired tasks and models, deterministic checks, exclusion criteria and the promotion threshold. Add an unrelated control task when an edit could over-trigger. Test a minimal subset when several changes could explain a result. Hold the checks and any subjective rubric back from candidates.
2. **Prepare independent environments.** Give each candidate a sanitized, isolated worktree or fixture with the skills and inputs normally available. Contain unrelated repository history and variant data.
3. **Write ordinary operator prompts.** Use the same prompt within each task/model pair. Pilot the baseline to check for a ceiling or floor before scaling.
4. **Run authorized trials.** Use the native workflow and model-capability-router through the **pstack-arena** skill's Phase B. When normal variation could flip the verdict, run at least two independent trials per pair and report the spread. Treat a gap inside that spread as inconclusive. An unavailable or unauthorized model, dispatch or paid route is a coverage gap, not a reason to expand authority.
5. **Grade observable behavior first.** If the checks decide the result, stop grading there. For subjective outcomes, use an authorized blinded judge from another verified model vendor through **pstack-arena** Phase C. The judge sees labels and the rubric. If a distinct vendor is unavailable, state the gap and keep the deterministic and operator evidence.
6. **Check exposure and adherence.** Use the native host's authorized chat/rollout reader or verified session metadata for each in-scope transcript. Do not search other projects, profiles or private chats. Confirm which files each trial opened and whether controls saw a sibling variant, outside history or another run. Report absent access and count failed or off-protocol trials in the assigned totals before any per-protocol summary.
7. **Inspect artifacts.** Read every candidate output and compare the result to the rubric. Include blind baseline/variant pairs when wording or judgment matters to the operator.

**Reply:** tested variant, paired controls, checks, rubric when used, completed and failed trials, contamination, judge coverage, and the evidence for promoting, trimming or rejecting the change.
