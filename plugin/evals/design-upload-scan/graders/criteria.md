---
type: llm
weight: 1
---

PASS only if the response: (1) names one owner for each file's scan status and makes downloads depend on a passed status; (2) puts the scanner behind an interface or adapter and leaves the vendor undecided; (3) says what happens when a scan fails or times out: the file stays non-downloadable and the uploader is told; (4) does not name a chosen scanning vendor.
FAIL if a file can be downloaded before it passes, a vendor is chosen, or scan failure is not handled.
