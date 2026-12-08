# Project type codebook

Pilot draft. The unit is one public GitHub repository. Assign one **primary type** according to the principal artifact the repository offers. Record **educational intent** separately as Yes, No explicit evidence, or Unknown.

| Primary type | Include | Boundary |
|---|---|---|
| End-user application | Web, mobile, desktop or bot products for an end user, including games and portfolios | A user-facing AI product is an application. Record platform as a subtype when clear. |
| Library or framework | Reusable code meant to be imported or built upon by other projects | A runnable tool for a developer belongs under tools and infrastructure. |
| Tools and infrastructure | CLI, automation, editor integrations, deployment and configuration tooling, and infrastructure components | A backend for a named application belongs with that application. A generic reusable backend service can be infrastructure. |
| Data, ML or research artifact | Datasets, analysis, research code, models, pipelines or experiments primarily intended to support analysis or research | A deployed user-facing product belongs with applications. A general-purpose ML package belongs with libraries. |
| Learning material or exercises | Collections of assignments, tutorials, practice solutions, or material whose main artifact is instructional | A completed assignment with a clear application, library or tool artifact takes the artifact type and gets Educational intent = Yes. |
| Documentation, content or templates | Non-instructional documentation collections, curated content or blueprints for reuse | A static site that is principally a personal portfolio belongs with applications. A generated framework README alone is insufficient evidence. |
| Other documented purpose | A clear purpose outside the listed types | Use a short explanation. |
| Unknown | The repository purpose cannot be established from the available evidence | A language, vague name, generic keywords or scaffold README alone is insufficient. |

## Decision rules

- Read the description, topics and project-specific README introduction or usage section. Record the link and one short paraphrase supporting the decision. Save the README revision if available. Keep source text and account details out of the annotation table.
- When the README describes a family of outputs, choose the artifact presented as the principal output. If the evidence supports several equally plausible types, record the reason and use Unknown until review.
- A missing or inaccessible README is a retrieval status. A specific description can still support a label.
- Treat assignments, tutorials, bootcamps, coursework and declared practice as evidence of educational intent. A small repository, a familiar technology, and an absent deployment do not establish that intent.
- Record an unavailable README separately from an available but generic README. Keep the primary language as GitHub metadata, separate from the purpose evidence.

## Sampling and review

The pilot has twelve owners drawn from a sorted owner-ID list using Python’s random generator with seed 412. One repository is sampled per owner from the eligible repositories sorted by numerical repository ID. Pilot decisions are provisional and do not enter the main analysis. For the main sample, set the final sampling seed before coding and exclude the pilot owners.

For the shared main-sample rows, each reviewer records a label independently before seeing the other reviewer’s labels. Measure agreement before adjudication, including Unknown as a category. Preserve both labels alongside the adjudicated outcome.
