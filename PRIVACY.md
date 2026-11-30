# Privacy

This Action does not accept a provider API key or authenticate a social-data account. It reads nonsecret workflow inputs, starts a local MCP process, and stores an operation description and request plan in a runner-local temporary JSON file. Planned URLs or bodies may contain the submitted input values. No report is uploaded by this Action and no telemetry is deliberately configured.

Package installation contacts public PyPI. The preview child has its inherited environment cleared and outbound socket calls rejected; no social-data API call is performed. Filesystem reports remain until the GitHub runner removes its temporary storage or the workflow owner removes them. Workflow/run retention is controlled by GitHub and the repository owner. Avoid uploading reports containing sensitive input.

GitHub can show action inputs and environment metadata in run logs. Never pass keys, tokens, passwords or personal records as parameters. This Action is not a secret-redaction service. Feedback and privacy enquiries can use the support channels at https://socialmediascraper.org/ .
