# Week 12 pilot

Twelve owners and one repository per owner were sampled from the A4 frame. The selection rule is recorded in [codebook.md](codebook.md). On 8 December 2026, the [GitHub REST README endpoint](https://docs.github.com/en/rest/repos/contents#get-a-repository-readme) returned eight README files. For the other four, the README endpoint returned HTTP 404, while the repository metadata endpoint confirmed all four repository IDs.

The labels below are Codex-assisted examples for checking the method. They are provisional and have not received independent human review. Six cases had enough evidence for a preliminary label. This was a small pilot and the counts do not estimate the distribution in the main sample.

| Repository ID | README evidence | Primary type | Educational intent | Decision note |
|---|---|---|---|---|
| [494337629](https://github.com/Sarvarbek019/RLG) | HTTP 404 | Unknown | Unknown | No description, topics or default README. The API returned the repository metadata. |
| [848657346](https://github.com/kerimdauren/smart-terminal) | [README](https://github.com/kerimdauren/smart-terminal/blob/main/README.md), `c2aecfe93273` | Unknown | Unknown | The description and README identify Go without explaining the terminal project's purpose. |
| [348606044](https://github.com/abdulgafur24/image-uploader-frontend) | [README](https://github.com/abdulgafur24/image-uploader-frontend/blob/master/README.md), `64e343e1846d` | End-user application | Yes | The repository name identifies an image-uploader frontend and the saved description identifies a coding challenge. The README is a framework scaffold. |
| [1311010918](https://github.com/AlisherBS/pc-to-phone-audio) | [README](https://github.com/AlisherBS/pc-to-phone-audio/blob/main/README.md), `3cb0487aaa16` | End-user application | No explicit evidence | The README describes a browser-accessible app for streaming a computer's audio to a phone. |
| [1127162045](https://github.com/rzaripov1990/taza-launcher) | HTTP 404 | Unknown | Unknown | Launcher in the repository name does not identify what the project launches. No description, topics or default README. |
| [749355347](https://github.com/6akee/crm-app) | [README](https://github.com/6akee/crm-app/blob/main/README.md), `5111d8452f03` | End-user application | No explicit evidence | The README and description identify a Django CRM application. |
| [657708263](https://github.com/warmsnow17/image_determinator) | [README](https://github.com/warmsnow17/image_determinator/blob/master/README.md), `17d0c1463b31` | End-user application | No explicit evidence | The README describes a service where users submit images and receive classifications. |
| [914156614](https://github.com/dxmvsh/donut-chart) | HTTP 404 | Unknown | Unknown | The name could refer to a component, chart example or exercise. No additional documentation in the checked sources. |
| [841951882](https://github.com/Fariza6625/green-api-test) | HTTP 404 | Unknown | Unknown | The name and the word test do not establish what the repository delivers or why it was created. |
| [1368032231](https://github.com/bytewx/wx-api) | [README](https://github.com/bytewx/wx-api/blob/main/README.md), `3b61dc37b946` | Tools and infrastructure | No explicit evidence | The description and README document a reusable HTTP service that serves weather data and forecasts. |
| [231234564](https://github.com/crayxt/ecl-data-reader.jl) | [README](https://github.com/crayxt/ecl-data-reader.jl/blob/master/README.md), `75fc91a3f848` | Learning material or exercises | Yes | The README describes the code as a short demonstration of how to read a simulator's binary files. |
| [1279110102](https://github.com/Zhangirkhan/kinder) | [README](https://github.com/Zhangirkhan/kinder/blob/main/README.md), `7c73a34e8550` | Unknown | Unknown | The retrieved file contains a title without a description of the repository's purpose. |

## Protocol implications

- Separate README retrieval status from coding status. Some available READMEs consist of a scaffold or a title. A specific description can still establish a type.
- A coding challenge can produce a concrete application. The separate educational-intent field captures that fact while retaining the artifact type.
- Normalize ordinary text encodings, including UTF-16, before judging whether a README is missing useful content. Treat updated README evidence as observed on retrieval day and record its file revision.
- Prepare the main sampling draw separately. The team will independently code the overlap before computing agreement or reporting a main-sample distribution.
