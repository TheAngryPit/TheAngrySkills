# coreyhaines31/marketingskills Skill Mirror

Mirrored skill: ai-seo
Published skill: marketing-ai-seo
Source: https://github.com/coreyhaines31/marketingskills.git
Source path: skills/ai-seo
Branch: main
Commit: 90606af73c0848bc7d86e011a2e305c83961e0b3

This skill is vendored from upstream with a `marketing-` prefix to avoid global skill-name collisions. The mirrored frontmatter name and references to sibling skill paths are adapted to the published names; upstream scripts, assets, instructions, licensing, and workflow logic otherwise remain upstream material.

Reviewed local correction (ai-seo/scripts/check-ai-crawlers.mjs): Keep the script comment accurate under both upstream and mirrored skill names.

Reviewed local correction (ai-seo/scripts/check-ai-crawlers.mjs): Reject unsupported protocols and URL credentials before requesting a crawler target.

Reviewed local correction (ai-seo/scripts/check-ai-crawlers.mjs): Allow up to five same-origin redirects and bound decoded response reads. Cancel redirects and unread tails.

Reviewed local correction (ai-seo/scripts/check-ai-crawlers.mjs): Explain the crawler transport limits in command help.

Reviewed local correction (ai-seo/scripts/check-ai-crawlers.mjs): Apply the robots.txt limit without truncating access rules.
