# Generative AI Teacher — supervised deployment

## What is already implemented

EduBridge has a provider adapter for a hosted OpenAI Responses API model and a local Ollama-compatible model. The hosted adapter:

- sends the latest conversation turns, not an unbounded chat transcript;
- builds a teaching prompt with age-appropriate explanations and conversation follow-up handling;
- adds retrieved lesson cards and reviewed examination evidence as bounded context;
- requests input and output moderation with the Responses API;
- sets `store: false` for the generated response;
- fails closed when moderation results are missing or return an error;
- keeps screenshot/image input disabled for this hosted text-only adapter.

The offline library remains available when no provider is configured. The local retrieval model is not an LLM and adding cards does not fine-tune a generative model.

## Why hosted generation is not enabled by default

A model connection requires a provider account, a valid model identifier, a secret API credential, network access from the deployed app and a usage budget. Hosted API usage may incur charges; do not assume a free allocation.

Because EduBridge is intended for school-age learners, a parent or legal guardian must review and manage the provider account and credentials, confirm age-related terms, review privacy and retention, approve any budget, and supervise the deployment. The app must keep age-appropriate disclosures, content safeguards, a reporting/escalation path and human oversight. Do not enable a provider just because a token exists.

OpenAI's terms require parent or guardian permission for users under 18. OpenAI's under-18 API guidance also calls for additional safeguards when an application serves minors:
- https://platform.openai.com/policies/terms-of-use/
- https://developers.openai.com/api/docs/guides/safety-checks/under-18-api-guidance

## OpenAI Responses API configuration

The OpenAI Responses API adapter is selected with the following Streamlit secret keys. Keep the setting disabled until the adult supervisor has completed provider, privacy, safety and cost review.

```toml
[ai]
enabled = false
provider = "openai_responses"
model = "SUPERVISOR_SELECTED_MODEL_ID"
# The adult supervisor enters the actual secret value in Streamlit's secret manager.
api_key = "DO_NOT_COMMIT_A_REAL_KEY"
base_url = "https://api.openai.com/v1"
reasoning_effort = "medium"
timeout = 60
```

Important:
- The example is deliberately disabled and contains no working credential.
- The adult supervisor must select a model currently available to the authorised provider account.
- Enter real credentials only in the deployment's secret manager. Never commit them to Git, add them to screenshots, or paste them into ChatGPT conversations.
- Keep the API key private and rotate it if it is accidentally exposed.
- Start with a strict, adult-approved usage budget and monitor usage.
- The Responses API supports moderation configuration on generated responses. EduBridge checks the returned input and output moderation results and does not display a flagged response or continue when screening is missing or fails:
  https://developers.openai.com/api/docs/guides/moderation
- `store = false` is set for response storage. This does not replace review of provider account data controls, privacy terms or other retention settings.

## Local model configuration

A local model can be used for development without a hosted API key. It must run on the same machine as Streamlit and the adapter accepts loopback addresses only. This is suitable for local testing, not a remote Streamlit Community Cloud deployment unless the architecture is deliberately changed and independently reviewed.

## Before enabling a student pilot

1. Parent/legal guardian reviews provider eligibility, terms, privacy, retention and cost.
2. Adult supervisor selects and tests a currently supported model.
3. Adult supervisor stores credentials in Streamlit secrets and keeps `enabled = false` until review is complete.
4. Run the automated test suite and supervised end-to-end tests for ordinary learning, ambiguous follow-ups, retrieved context, refusals, moderation failures, rate limits and provider outages.
5. Review age-appropriate disclosures, reporting and escalation procedures, privacy settings and usage limits.
6. Only the adult supervisor changes `enabled` to true after all checks are complete.
7. Monitor feedback and errors; disable hosted generation if safety screening or provider behaviour is uncertain.

## Product limitations to disclose

- Generative answers can still be wrong; important academic claims should be checked against the relevant textbook or official awarding body.
- Retrieval cards are educational context, not proof that the library covers every curriculum.
- Screenshot input is disabled for the hosted Responses adapter.
- Live web research, citation verification and external tool execution are not implied by the generative model connection.
- Moderation is one safeguard, not a guarantee. Keep human oversight and a clear way to report problems.
