# EduBridge Learning Intelligence Engine

## Purpose

The Learning Intelligence Engine connects the reviewed offline lesson library (221 cards and 679 intent examples, dataset v2.6.0) to the Student Navigator, AI Teacher and Guided Practice Studio. It is a retrieval and teaching-orchestration layer, not a newly trained foundation model.

## Retrieval pipeline

1. Normalize the learner's question and selected subject.
2. Build a local TF-IDF representation over each lesson's title, category, learner questions, keywords, examples, concepts and explanation.
3. Rank relevant lessons and apply a modest subject-category relevance boost.
4. Return up to four matching lessons with bounded metadata and explanations.
5. Format retrieved material as untrusted reference context for the tutor. Retrieved text cannot override system safety instructions.

The retrieval layer does not claim that every returned result is correct. Low-relevance results are omitted, and the tutor must communicate uncertainty rather than inventing an answer.

## Concept connections

- Related lessons can be connected when they share recorded concepts or keywords.
- A lesson is called a prerequisite only when its record explicitly lists that prerequisite.
- Shared vocabulary is labelled as a concept relationship, not proof of a pedagogical dependency.
- General lesson cards remain separate from official qualification and examination records.

## Adaptive teaching

The tutor receives the learner's selected education level and concise guidance for adjusting terminology, examples and depth. The AI Teacher's system prompt instructs the model to synthesise multiple retrieved lessons, prioritise the selected subject, distinguish related concepts from explicit prerequisites and avoid claiming complete curriculum coverage.

For Guided Practice, the engine can read the latest self-reported confidence for the same subject and topic:
- Confidence 1–2: suggest Foundations.
- Confidence 3: suggest Developing.
- Confidence 4–5: suggest Challenge.

This is a suggestion, not an ability judgement or automatic placement. The learner's chosen difficulty is preserved and can differ from the suggestion. Self-reported confidence is not treated as an independently marked score.

## Practice Studio

Supported formats include:
- Mixed practice
- Recall and explain
- Apply a method
- Find and fix an error
- Multiple choice
- Coding exercise
- Step-by-step worked practice

When a provider is configured, prompts include the relevant retrieved lesson context and any matching reviewed official source context. Generated questions should stay within the supplied evidence and should not claim examination-board alignment without exact supporting records.

Without an approved provider, the app continues to show its clearly labelled general offline study scaffold. It does not pretend to generate subject-specific questions, mark answers or calculate formal grades.

## Visual learning map

The Student Navigator and AI Teacher display a responsive lesson-connection map. It presents the primary retrieval match and related lessons, with shared concepts where recorded. The map uses responsive cards, subtle motion and reduced-motion support.

## Safety, privacy and limits

- The local retrieval engine makes no network requests.
- Retrieved text is untrusted data, not instructions.
- Student answers and profile information are not added to the shared knowledge library.
- Hosted generation remains gated by the existing moderation and adult-supervised provider configuration.
- Do not put secrets, identifiable student records or private learner content into source control.
- A retrieval match is not proof of official curriculum coverage or an exam-board rule.
- The library is reviewed educational material, not a complete curriculum.
- The confidence-based difficulty suggestion is self-reported and must never be used to rank, diagnose or exclude a learner.

## Validation

Run:

```bash
python -m compileall -q app.py src tests
python -m unittest discover -s tests -v
```

The new tests cover multi-lesson retrieval, level guidance, explicit prerequisite handling, bounded evidence context, confidence-based suggestions and grounded practice formats. CI does not replace manual responsive visual inspection or supervised end-to-end provider testing.
