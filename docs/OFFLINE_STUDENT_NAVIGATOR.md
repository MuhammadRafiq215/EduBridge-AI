# Offline Student Navigator

## How the Navigator works

The Student Navigator now presents a conversational chat interface. If an adult-configured hosted provider has EduBridge's reviewed input-and-output moderation path enabled, the chat can generate original step-by-step explanations and use recent conversation turns as context. Without that approved provider, it falls back to the curated local library below. The UI never describes a retrieved card as a generated answer.

## What runs locally

The local fallback uses two small scikit-learn components trained or indexed from files shipped in this repository:

1. A TF-IDF + Logistic Regression intent classifier is fitted from the phrase examples in `data/navigator/offline_knowledge.json` when the process first loads the engine.
2. A TF-IDF retrieval index is fitted over the curated knowledge cards in that same file. The best matching card supplies a pre-written explanation; the system does not ask a hosted model to write an answer. A second focused index weights titles, learner-style questions, keywords and examples more strongly than long answer text. Final ranking combines focused and full-card word similarity with character n-grams for typo tolerance, plus the existing intent-category signal.

The source-aware fallback searches the existing local `data/knowledge/source_registry.json` through `EducationalKnowledgeBase`. It returns stored notes and official source links, not generated explanations.

No API key, hosted model, internet request or external inference service is required for this Navigator Q&A path at runtime. The wider EduBridge app may still use Supabase for optional account/profile persistence and other separately configured services.

## Current starter dataset

- 931 curated knowledge cards (dataset v4.0.0), including 210 newly added cards across 42 focused topics in Mathematics, Physics, Chemistry, Biology and Computer Science.
- 1,603 labelled training examples used to fit the local intent classifier.
- The latest 210 cards each cover a core concept, worked example, common misconception, real-world application and practice prompt; they are marked `editorial_review_pending` pending subject-expert review.
- 679 labelled example phrases used to fit the intent classifier.
- 14 learning categories: study planning, active learning, exam revision, concept learning, computer science, career exploration, mathematics, physics, chemistry, biology, data science, research skills, English language and digital literacy.
- Original explanations covering core concepts, study methods, source evaluation, responsible AI use and portfolio planning.
- Source-registry retrieval for exam-specific questions when a sufficiently relevant reviewed record exists.

The expanded library now includes dedicated lessons on probability, statistics, differentiation, integration, vectors, circuits, waves, energy, momentum, moles, bonding, acids and pH, reaction rates, cell division, inheritance, respiration, evolution, databases, networking, cybersecurity, object-oriented programming, data splitting, classification metrics, regression, data cleaning, pandas, academic writing, grammar, scientific method, correlation and causation, AI/ML foundations and algorithm complexity. It remains a broader general-education reference, not a complete school curriculum or a full set of exam-board specifications. More cards improve topic coverage, but they do not automatically guarantee correctness; answers still require editorial review and subject-specific verification. The generative chat is a separate capability and remains unavailable until an eligible adult-supervised provider with tested input/output screening is configured. Character n-gram matching helps with spelling variation but does not understand every possible question. Similarity scores measure text overlap, not answer accuracy. The classifier's predicted intent is a routing signal, not a validated psychological or academic assessment. The v2.4.0 expansion adds 48 lessons on functions and logarithms, trigonometry, sequences, complex numbers, motion graphs, Newton's laws, circular motion, thermal physics, electromagnetic waves, titration, redox, equilibrium, organic chemistry, photosynthesis, ecosystems, homeostasis, digestion, immunity, algorithms, SQL, APIs, Git, Python, machine-learning evaluation, data visualisation, academic referencing, literature reviews, media literacy, portfolios and effective study strategies

## Answer policy

- Return a curated card only when retrieval passes a conservative match threshold.
- Prefer local source-registry records for questions that explicitly concern exam boards, specifications, qualifications, papers or assessment requirements.
- Preserve the registry's source status, scope and limitations.
- If no sufficiently close record exists, say that the library has no reliable match. Do not fill gaps with invented facts.
- Do not infer grades, admissions chances, diagnoses, identity, or ability from profile information.
- Do not use private learner profiles as classifier training data. The model trains only on the versioned public project dataset.

## Updating the dataset

1. Add a knowledge card with a unique `id`, a short title, one intent category, example questions, keywords and a reviewed answer.
2. Add representative, non-identifying training phrases for its intent category.
3. For exam-specific claims, add or update the separate source registry with the official source URL, exact qualification scope, review date, notes and limitations.
4. Add tests for expected retrieval and for questions that should not match.
5. Update the dataset version and this document when coverage changes.
6. Run the repository compile and unit-test workflow before merging.

Do not scrape or copy complete copyrighted textbooks, exam papers, paid course materials or private student records into the dataset. Use original explanations and concise factual notes grounded in appropriately licensed or official sources.

## Generative tutor quality protocol

The hosted tutor receives a versioned teaching protocol in its system instructions. It is designed to preserve the immediate topic across follow-up turns, answer the learner's actual question before expanding, distinguish hints from full worked solutions, and use subject-specific checking habits. It also separates general lesson cards from official qualification evidence and treats retrieved text as untrusted reference material rather than instructions.

The protocol does not train model weights. It guides the configured model at inference time. The local Student Navigator remains a retrieval system: it returns reviewed card text and does not generate new explanations when no hosted provider is enabled. The Guided Practice Studio now uses a separate bounded feedback prompt that includes the selected subject, topic, difficulty, generated question set and learner attempt. It asks for specific formative feedback, limits the number of identified gaps, and prohibits formal grades or judgements about ability. When no approved provider is available, the offline scaffold remains transparent and does not claim to mark subject answers.

## Coverage and evaluation

The v2.4.0 library is a curated starter knowledge base, not an exhaustive encyclopedia or complete curriculum. The new retrieval regression cases sample mathematical methods, physics graphs, chemical equilibrium, biology, SQL, data-science validation, research integrity, English argument, digital literacy, portfolios, active learning and examination command words. Tests verify that the expected category and core concept are returned; they do not prove every answer is factually complete. Subject review and official-source checks remain necessary.

## Interface and answer experience

The Student Navigator now uses a modern conversational layout with chat bubbles, a persistent conversation within the browser session, suggested learning prompts, a clear message composer, and a trusted-study-sources panel above the conversation. It distinguishes generated responses from curated local explanations and retrieved official records. The sidebar includes a wider workspace selector and a contextual image for the selected workspace. The Welcome page introduces AI Teacher as a learning space without foregrounding provider implementation details; the Dashboard includes additional learning imagery.

The AI Teacher page no longer displays a copy-paste local provider configuration snippet or a visible 120-second timeout setting. Provider configuration remains a deployment concern rather than a student-facing task.

## Limitations and future work

The bundled fallback remains an explainable retrieval system, not a locally trained foundation model. Generative answers depend on a separately configured provider. Student-facing generation is gated on the provider's reviewed input/output moderation capability; generic OpenAI-compatible endpoints and local models without that screening are deliberately not enabled. Provider credentials must be managed by an authorised adult in deployment secrets, never by students in source code or chat. The Streamlit Cloud deployment cannot access a model running on a learner's own laptop through localhost.
