# GitHub evidence and profile review

Reviewed on 11 December 2026. GitHub’s public account API returned 44 repositories. The review covered repository names, fork flags, descriptions and available default-branch READMEs, with directory checks for the six pin candidates. Forty-two repositories had a readable README. GitHub’s README endpoint returned 404 for `conda_cheat_sheet` and `LeetCode_problem_solution`. This was a review of documentation and repository contents. Experiments and model quality have not been independently reproduced. [Public inventory](https://api.github.com/users/shaficse/repos?per_page=100)

## Deployment

The checkout’s fetch and push remote is `https://github.com/shafi-collab/shafi.git`. The publishing repository is the public `shaficse/shaficse.github.io`. A read-only authenticated Pages API query returned `build_type=legacy`, `source.branch=main`, `source.path=/` and `status=built`. The successful Pages deployment was built from `656efeaacce1917862f7f17097ca47f845f0711b`, which matches the local baseline. The public site links back to this profile. [Publishing repository](https://github.com/shaficse/shaficse.github.io) · [Pages settings API, requires authorized access](https://api.github.com/repos/shaficse/shaficse.github.io/pages) · [Workflow history](https://github.com/shaficse/shaficse.github.io/actions)

## Baseline outbound links

An HTTP GET check followed redirects for the 26 unique external anchor URLs in the English and Japanese homepages, public CV and 404 page at the baseline commit. Twenty-three returned HTTP 200. The obsolete Agentic-RAG repository returned 404. The Symmetry DOI resolved to MDPI, which returned 403 to the checker. Crossref independently returned the registered article. LinkedIn returned 999 to the automated client, so its profile contents were not independently verified in that check. The profile URL is owner-supplied. [Crossref record](https://api.crossref.org/works/10.3390/sym17071155)

## Profile corrections and pin recommendations

The current profile gives “M.Sc” and combines the Tokyo roles into a single senior-consultant role starting in 2019. The proposed README uses the M.Eng. terminology supplied in the website and public CV, and describes the work without implying that the current senior title applied throughout. The proposal links the portfolio's existing public contact section. Use it as a draft for owner review. [Existing profile README](https://github.com/shaficse/shaficse) · [Proposed README](github-profile-proposal.md)

The six repositories in the proposal are also the recommended pins. The first two expose experimental protocols, the next two provide inspectable implementations of document and image workflows, the fifth separates ingestion from retrieval, and the sixth introduces agent control flow as a tutorial. GitHub identifies all six as non-forks. A repository's fork flag alone does not establish scientific originality.

## Catalogue decisions

The catalogue retains the 18 original project entries, with one dead URL replaced by its documented counterpart. It adds the requested ReAct tutorial, the search implementation previously combined with résumé parsing, an image–text research project and a clearly attributed course fork. Formal research outputs appear in the publication catalogue. The list excludes unrelated account repositories and upstream research code such as the M3AE fork.

| Record | Source and correction |
| --- | --- |
| Document RAG assistant | The old Agentic-RAG-Ollama-LangChain-Chat link returned HTTP 404. The current README describes local Ollama inference, Chroma during ingestion and Pinecone at query time. This setup requires Pinecone for the UI retrieval path. [Repository](https://github.com/shaficse/RAG-Ollama-LangChain-Chat) |
| Local retrieval example | A separate project uses LangChain, FAISS and Ollama and includes image-input examples. [Repository](https://github.com/shaficse/langchain-rag-with-ollama) |
| Contract review | The notebook implements a fixed graph with four stages. Dynamic tool selection is described as a prospective extension. No public evidence for policy redlines or deployment outcomes. [Repository](https://github.com/shaficse/langgraph-ollama-contract-review) |
| ReAct agent | Course-style implementation covering state, conditional routing, tool calls and tool responses. [Repository](https://github.com/shaficse/react-agent-langgraph) |
| Image retrieval | PyTorch VGG16, HDF5 and cosine similarity are documented. The old site's FAISS and TensorFlow tags did not match. [Repository](https://github.com/shaficse/ImageSimilaritySearch) |
| Translation | The README reports loss, perplexity and elapsed time for three attention mechanisms on OPUS-100. The prior catalogue's BLEU/SacreBLEU description lacked supporting results. [Repository](https://github.com/shaficse/Machine-Translation-En-Bn) |
| Student initialization | The comparison uses four layer-selection strategies on a small GLUE subset. Naming of first/last layers is ambiguous in the README, so the portfolio describes the selections without claiming a universal winner. [Repository](https://github.com/shaficse/distilBERT-Student-Layers-Initialization) |
| Campus assistant and instruction tuning | The first documents retrieval over collected AIT information. The second uses a small Alpaca subset with DistilGPT-2 and Flask. Neither establishes a production deployment. [Campus prototype](https://github.com/shaficse/Customized-GPT) · [Fine-tuning exercise](https://github.com/shaficse/Instruction-Tuning) |
| Healthcare | The MedQuAD README credits a team, including Shafi on data cleaning, experiments and integration. The heart-disease repository describes a group classification demo. Both are educational and have no established clinical validation. [Language prototype](https://github.com/shaficse/medicalChatBot) · [Classification demo](https://github.com/shaficse/HeartDiseasePrediction) |
| Captioning and fairness | The captioning README directs readers to TensorFlow's tutorial. The VAE README credits an existing bias-mitigation approach. Both are labeled educational implementations. [Captioning](https://github.com/shaficse/Image-Captioning-with-Attention-Mechanism) · [VAE](https://github.com/shaficse/Debiasing_Variational_Autoencoder) |
| Résumé parsing and retrieval | The former extracts structured fields from PDFs. A separate Reuters-based assignment investigates word embeddings for search. [Parser](https://github.com/shaficse/Resume-Parser) · [Retrieval](https://github.com/shaficse/Search-Engine) |
| Multimodal study and course fork | The meme project documents an image-to-text and classification pipeline, with a report of human label review. The LangGraph course is a fork of emarco177's materials. [Meme study](https://github.com/shaficse/Meme_Analysis) · [Fork](https://github.com/shaficse/langgraph-course) · [Upstream](https://github.com/emarco177/langgraph-course) |
| Plant disease | At review time the MMFN public repository contained only its README, describing the image/text manuscript and a future source release. Treat it as a project record. [Project record](https://github.com/shaficse/MMFN) |

Each record in the project catalogue links directly to its source repository. Searchable tags use documented software, data or model names.

## Suggested README improvements for the pin candidates

| Repository | Suggested edit for the owner |
| --- | --- |
| DistilBERT student initialization | Show the exact zero-based teacher layer indices per variant and include the sampling seed and split definitions beside the comparison table. |
| English–Bangla translation | Add one held-out input with each model's prediction and the reference translation. Identify the checkpoint used for that example. |
| Contract review | Align the environment setup with the tracked filename `requirments.txt`, or rename it to `requirements.txt` in the project. Add a synthetic clause alongside each intermediate node output. |
| Image similarity | Align the command with the tracked `imgSimSearch.py` entry point. Specify how to regenerate the HDF5 file on a new collection. |
| RAG assistant | Include a small reproducible example that checks the indexed passages before generating the answer. Document how to confirm that ingestion and retrieval use the same Pinecone index. |
| ReAct tutorial | Add a saved example trace showing both the branch that calls a tool and the branch that terminates without a tool. |
