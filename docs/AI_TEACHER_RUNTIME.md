# AI Teacher runtime setup

## Supported runtime modes

EduBridge supports three explicitly configured modes:

1. **Local model server** — sends prompts to a local Ollama-compatible service on the same computer as Streamlit. No hosted AI account or API key is required for this mode.
2. **Supervised OpenAI Responses API** — uses the official Responses API with inline input/output moderation, no response storage requested, and a text-only student experience. It requires an adult-managed account, API key, model selection and explicit approval of current terms, under-18 safeguards, privacy and billing.
3. **Hosted OpenAI-compatible provider** — requires an API key, model name, provider endpoint and confirmation that the account, deployment and data handling comply with the provider's terms. Generic compatible endpoints are not trusted as moderated for student-facing generation.

EduBridge does not ask learners for a date of birth or age in its student profile. External model providers and hosting platforms can still have their own terms. Do not bypass account requirements or use another person's credentials without permission.

## Local mode on Windows (development only)

1. Install the local model runtime from the [official Ollama Windows download page](https://ollama.com/download/windows).
2. Start the runtime.
3. In PowerShell, use the runtime's documented model command to install and start a model. Use a model that your computer can reasonably run; memory and speed depend on the model and hardware.
4. Check the installed model name with `ollama list`.
5. Add the following to the local Streamlit secrets file at `.streamlit/secrets.toml` (create this file locally; it is ignored by Git):

```toml
[ai]
provider = "local"
model = "YOUR_INSTALLED_MODEL_NAME"
base_url = "http://127.0.0.1:11434"
supports_vision = false
```

6. Start EduBridge locally with `streamlit run app.py`.
7. Open AI Teacher and ask a short test question.

The local adapter calls the native `/api/chat` endpoint with streaming disabled. It sends no Authorization header and only accepts loopback addresses (`localhost`, `127.0.0.1`, or `::1`). However, the current student-facing interface deliberately does not use local or other unmoderated providers for generation. They remain unavailable until an independent input-and-output screening layer has been implemented, tested and approved.

## Important deployment distinction

A Streamlit Community Cloud app runs on Streamlit's server. Its `localhost` is the cloud server, not your Windows laptop. Therefore, the local mode above is for running EduBridge and the local model runtime on the same computer. It does not make the deployed public app reach your laptop.

For a hosted deployment, an authorised adult must configure an eligible provider through Streamlit Secrets only after its terms, account eligibility, privacy, retention and pricing are confirmed. The recommended supervised integration is documented in [SUPERVISED_GENERATIVE_TUTOR.md](SUPERVISED_GENERATIVE_TUTOR.md). It uses the official Responses API and verifies inline input/output moderation before showing a complete response. A generic OpenAI-compatible endpoint without the reviewed moderation path remains disabled. Example shape:

```toml
[ai]
provider = "openai_compatible"
api_key = "YOUR_PROVIDER_KEY"
model = "YOUR_PROVIDER_MODEL"
base_url = "https://YOUR_PROVIDER_ENDPOINT/v1"
supports_vision = false
```

Never commit secrets to GitHub, place them in source code, or paste them into the AI Teacher chat. Do not use a service-role database key in the application.

## Learner privacy

- EduBridge's student profile does not request age or date of birth.
- Saved profile context is sent to the model only after the learner actively enables the profile-sharing checkbox.
- Only the latest 12 text messages are sent as conversation context.
- Screenshots are sent only when image support is enabled; screenshots are not saved in EduBridge's chat-history table.
- Permanent chat history is off by default and requires sign-in plus explicit opt-in.
- To enable persistent history, apply `supabase/chat_history_schema.sql` in the correct Supabase project. The migration is not run automatically.
- Learners can delete their saved chat history from the AI Teacher workspace.

## Current limitations

- A local model's answer quality and speed depend on the chosen model and the computer's hardware.
- The local provider is not a cloud-hosted service and cannot serve the Streamlit Cloud deployment through the laptop's loopback address.
- A hosted provider is not active unless valid settings are supplied in Streamlit Secrets. The Responses API integration is text-only and fails closed if either inline moderation result is missing or erroneous.
- API `store=false` does not mean zero data retention. Review the provider's current abuse-monitoring and application-state policies before activation.
- Vision support is model-dependent and must be explicitly enabled.
- Retrieved official sources help ground exam-board answers but do not guarantee complete global syllabus coverage or perfect answers.

## Technical references

- [Ollama Windows download](https://ollama.com/download/windows)
- [Ollama API overview](https://github.com/ollama/ollama/blob/main/docs/api.md)
- [Ollama chat endpoint](https://github.com/ollama/ollama/blob/main/docs/api.md#generate-a-chat-completion)
