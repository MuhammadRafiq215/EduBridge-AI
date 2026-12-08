# Supervised generative tutor setup

## What this integration does

EduBridge supports an opt-in OpenAI Responses API backend for original, multi-turn educational explanations. It uses the official HTTPS API endpoint and requests inline moderation results for both the model input and generated output with `omni-moderation-latest`.

The application fails closed if moderation is missing, returns an error, or cannot be checked. It does not stream unreviewed partial output to students. The request sets `store=false`, disables image input for this integration, and sends only the latest 12 conversation messages plus the system instructions and any relevant retrieved learning evidence.

This is a supervised generation backend, not a model trained from scratch. EduBridge improves grounding by adding relevant reviewed local lesson cards and exact-scope official examination records to the model context. The model still has limitations and can make mistakes.

## Adult approval is required before activation

The student developer is under 18. A parent or legal guardian must review the provider's current terms, account eligibility, under-18 safeguards, privacy and retention rules, and billing. The adult must own/manage the provider account, create and store the API key, and manage any spending controls. Do not share the API key in chat, source code, GitHub, or student-facing forms.

OpenAI's Terms of Use say that users under 18 need parent or legal guardian permission. OpenAI also publishes additional guidance for applications serving minors. Review both documents before any public deployment:

- [OpenAI Terms of Use](https://openai.com/policies/terms-of-use/)
- [Under-18 API guidance](https://developers.openai.com/api/docs/guides/safety-checks/under-18-api-guidance)
- [Moderation guide](https://developers.openai.com/api/docs/guides/moderation)

## Cost and model choice

API usage is billed separately from ordinary ChatGPT use. It is not safe to assume that API calls are free. Check the live [API pricing page](https://developers.openai.com/api/docs/pricing), available models and account spend controls before activation. If the project budget is zero, leave the hosted provider disabled until an adult has confirmed an eligible no-cost arrangement with appropriate independent safety screening.

The current model-selection guide recommends GPT-6.2 Sol with medium reasoning effort as a starting point for many API workflows. This is a starting point for evaluation, not a guarantee of best results or free usage. The model ID must be available to the adult-managed API project:

- [Model selection guide](https://developers.openai.com/api/docs/guides/model-selection)
- [Model catalogue](https://developers.openai.com/api/docs/models)

## Streamlit Secrets configuration

Only an authorised adult should enter this in the Streamlit deployment's Secrets settings after reviewing terms and billing. Replace the placeholder with a key created and managed by that adult. Never commit this file or the real key to GitHub.

```toml
[ai]
enabled = true
provider = "openai_responses"
api_key = "ADULT_MANAGED_API_KEY"
base_url = "https://api.openai.com/v1"
model = "gpt-6.2-sol"
reasoning_effort = "medium"
timeout = 60
```

To keep the model disabled, omit the `[ai]` section or set `enabled = false`. The code does not activate a provider merely because a key is present; explicit enablement is required.

## Safety and privacy behaviour

- Requests use the official OpenAI Responses API endpoint only; this adapter does not trust generic compatible endpoints as if they had the same moderation controls.
- The request asks for input and output moderation results using `omni-moderation-latest`.
- EduBridge verifies both moderation results before displaying an answer. Missing or error results stop the response.
- Unreviewed partial output is not streamed to the student.
- `store=false` is sent with each Responses API request.
- OpenAI says API data is not used to train or improve its models unless the customer opts in. Abuse-monitoring logs may still be retained for up to 30 days by default. Read the current [data controls guide](https://developers.openai.com/api/docs/guides/your-data); `store=false` is not the same as zero data retention.
- The integration is text-only for now. Screenshot input remains disabled until an appropriate image moderation and review path is implemented.
- Saved learner profile context is sent only when the learner opts in. Chat history remains temporary unless the learner separately enables the existing private-history feature.
- Moderation is an additional safeguard, not a guarantee that every unsafe or inaccurate response will be caught. Human review, age-appropriate product design, reporting and continuous testing remain necessary.

## Answer-quality strategy

1. Keep official examination records separate from general concept teaching.
2. Retrieve a relevant curated EduBridge lesson card when available and pass it as clearly labelled non-official learning context.
3. Include official source context only when the question is relevant to the exact jurisdiction, qualification, subject, year and session.
4. Tell the model to check arithmetic, formula use, units, assumptions and source scope; to express uncertainty; and never invent citations.
5. Evaluate representative questions across Mathematics, Physics, Chemistry, Biology, Computer Science, English, Data Science, study skills and career exploration.
6. Review failures, improve original knowledge cards and tests, and compare model settings using the same evaluation questions.
7. Never describe a model as perfectly accurate or claim that adding more prompt examples has trained its underlying weights.

## Release checklist

- [ ] Parent/guardian has reviewed provider terms, account eligibility and under-18 safeguards.
- [ ] Parent/guardian has reviewed data retention and approved the data flow.
- [ ] Parent/guardian has checked current pricing and configured a safe spending limit.
- [ ] API key is stored only in Streamlit Secrets and is not present in Git history.
- [ ] A text-only test succeeds with both moderation results present.
- [ ] Tests confirm flagged input, flagged output, missing moderation and moderation errors are handled safely.
- [ ] Evaluation questions have been reviewed by knowledgeable subject reviewers.
- [ ] Public deployment and student-facing copy have been reviewed before activation.
