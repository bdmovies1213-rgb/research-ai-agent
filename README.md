# Research AI

An evidence-first research assistant MVP.

## Features
- Search a topic using Wikipedia's public API for background summaries.
- Discover scholarly publication metadata through Crossref.
- Display direct source links.
- Export a Markdown research report.

## Run locally
Open `index.html` in a modern browser with an internet connection. No build step or API key is required.

## How it works
The browser calls the public Wikipedia MediaWiki API and Crossref REST API. Results are displayed with links to the source records. Export creates a Markdown report.

## Limitations
- This MVP retrieves and organizes source records; it does not independently verify factual claims or generate AI-written synthesis.
- Wikipedia is an encyclopedia, not a primary source.
- Crossref metadata may be incomplete and a publication may be paywalled.
- API availability and browser network policies can affect results.

## Next improvements
Add a backend, AI-based synthesis with citations, source quality scoring, deduplication, and PDF export.
