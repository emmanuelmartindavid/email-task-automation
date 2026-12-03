# MailFlow roadmap

1. Independent offline draft planner, input validation, synthetic recipients and cross-platform tests.
2. Template catalog, strict rendering and durable idempotent draft history.
3. Preview UI and explicit local recording; preserve legacy desktop workflows. CI exercises offscreen PyQt interactions.
4. Separate opt-in draft-only classic Outlook adapter, fake object-model integration tests and packaged Windows offline executable.
5. Reproducible demonstration, documentation, portfolio and release.

The original Outlook application is retained as legacy. The new preview never sends or saves Outlook messages. The separate opt-in Outlook CLI can save synthetic drafts to the default Drafts folder, never sends, and is tested only with fakes.

The release validation exercises 500 synthetic branches, 5,000 draft identities, reordered replay and an intentional conflict. Distribution includes the unsigned Windows preview executable, screenshot and benchmark JSON only after CI passes.
