# AskPit and Writing for Astra

AskPit keeps Matt’s workflow map and routes writing tasks to Writing for Astra. It is explicitly invoked. [Writing for Astra](../skills/engineering/writing-for-astra/PROVENANCE.md) explains how to adapt source changes for the target model and host.

The scheduled [review workflow](../.github/workflows/review-matt-cursor-upstreams.yml) compares each package with its accepted source files. A change to Writing for Agents or its support files puts the Astra review instructions in the Matt PR. The manual fallback can open an issue. Neither path overwrites a skill or approves a release.

Use `python3 scripts/sync-matt-adaptations.py --check` to validate the Matt packages. For an approved AskPit refresh, use `python3 scripts/sync-ask-pit.py --upstream /path/to/checkout`. Writing for Astra is edited independently. Review the diff, update the matching source record and verify the host before publishing.
