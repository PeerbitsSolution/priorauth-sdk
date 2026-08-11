# GitHub Repository Checklist

The source tree is ready to push and is distributed directly from GitHub.

## Completed

- [x] Set the organization to [`PeerbitsSolution`](https://github.com/PeerbitsSolution).
- [x] Remove organization-specific placeholders and package-index publishing configuration.
- [x] Configure GitHub installation, contribution, security, CI, and CodeQL documentation.
- [x] Add synthetic fixtures, tests, licensing, and terminology notices.

## Optional post-push settings

- [ ] Enable branch protection, Actions, CodeQL, Dependabot, and private vulnerability reporting.
- [ ] Add repository topics: `fhir`, `prior-authorization`, `da-vinci-pas`, `cms-0057-f`, `healthcare`, `python`.

## Stable release gates

- [ ] Confirm the current published PAS version and review compatibility changes.
- [ ] Complete PAS/RCM subject-matter and terminology/IP review.
- [ ] Validate generated examples with the pinned PAS package and external FHIR tooling.
- [ ] Run CI, CodeQL, dependency, secret, and synthetic-data reviews.
- [ ] Replace version `0.1.0` with `1.0.0` only after all stable-release gates pass.
- [ ] Create a signed `vX.Y.Z` tag and attach the wheel and source archive to the GitHub Release.
