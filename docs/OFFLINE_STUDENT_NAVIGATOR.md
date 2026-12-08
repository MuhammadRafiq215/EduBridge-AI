# Offline Student Navigator

## What runs locally

The Student Navigator's built-in Q&A path uses two small scikit-learn components trained or indexed from files shipped in this repository:

1. A TF-IDF + Logistic Regression intent classifier is fitted from the phrase examples in `data/navigator/offline_knowledge.json` when the process first loads the engine.
2. A TF-IDF retrieval index is fitted over the curated knowledge cards in that same file. The best matching card supplies a pre-written explanation; the system does not ask a hosted model to write an answer.

The source-aware fallback searches the existing local `data/knowledge/source_registry.json` through `EducationalKnowledgeBase`. It returns stored notes and official source links, not generated explanations.

No API key, hosted model, internet request or external inference service is required for this Navigator Q&A path at runtime. The wider EduBridge app may still use Supabase for optional account/profile persistence and other separately configured services.

## Current starter dataset

- 81 curated knowledge cards.
- 264 labelled example phrases used to fit the intent classifier.
- 14 learning categories: study planning, active learning, exam revision, concept learning, computer science, career exploration, mathematics, physics, chemistry, biology, data science, research skills, English language and digital literacy.
- Original explanations covering core concepts, study methods, source evaluation, responsible AI use and portfolio planning.
- Source-registry retrieval for exam-specific questions when a sufficiently relevant reviewed record exists.

The expanded library is a broader general-education reference, not a complete school curriculum, a full set of exam-board specifications, or a generative tutor. More cards improve topic coverage, but they do not automatically guarantee correctness; answers still require editorial review and subject-specific verification. Similarity scores measure text overlap, not answer accuracy. The classifier's predicted intent is a routing signal, not a validated psychological or academic assessment.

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

## Interface and answer experience

The Student Navigator now uses a consistent learning-studio palette, a clearer question panel, subject imagery, and answer cards that distinguish curated explanations from locally retrieved official records. The sidebar includes a wider workspace selector and a contextual image for the selected workspace. The Welcome page introduces AI Teacher as a learning space without foregrounding provider implementation details; the Dashboard includes additional learning imagery.

The AI Teacher page no longer displays a copy-paste local provider configuration snippet or a visible 120-second timeout setting. Provider configuration remains a deployment concern rather than a student-facing task.

## Limitations and future work

This is an explainable retrieval prototype, not a locally trained foundation model. To support broader open-ended explanations without an API, a separate local language model would need to run on the same machine or server and would bring hardware, latency, safety and maintenance requirements. The Streamlit Cloud deployment cannot access a model running on a learner's own laptop through localhost. The current offline Navigator intentionally stays small, deterministic and transparent.
