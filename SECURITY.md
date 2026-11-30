# Security boundary

The candidate uses an immutable, hash-verified adapter and the official MCP SDK over stdio. Its client has no execute-tool branch. The subprocess clears inherited credentials, forces execution off/budget zero, and rejects Python socket operations through an audit hook. This guard is not an OS-level sandbox or a claim of independent security certification.

Untrusted operation names and JSON inputs are not interpolated into shell source. Duplicate JSON keys and known credential-field names are refused, and parameter values are not echoed by the client. Do not enter secrets under any field: GitHub itself may display workflow inputs. The report can contain parameter values in a plan URL/body and is not automatically uploaded.

The setup phase downloads packages from PyPI with pinned versions and an isolated pip configuration. It needs internet access; future releases should update dependency pins after review. No GitHub token is required by the preview process. Use minimum workflow permissions, synthetic examples, a standard public-repository runner and reviewed full action commit pins.

Before publication, contact the candidate reviewer about defects. After a repository is actually published, its security contact/process must be confirmed there. The current candidate does not invent a nonexistent security advisory URL. Product support is available through https://socialmediascraper.org/ .
