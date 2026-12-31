# Directionary app: legal and safety handoff checklist

Documentation only. For the app developer. The Privacy Policy and Terms of Use on the website are **drafts** awaiting publication approval; this list says what the app and the pages need to agree on before release. Nothing here describes contract terms.

## 1. Accepting the Terms at registration
- [ ] Registration requires an explicit action to accept the Terms of Use (for example an unticked checkbox plus a button). Do not rely on "by continuing you agree".
- [ ] The Terms and the Privacy Policy are linked from the registration screen and open the live pages (`/terms/`, `/privacy/`). Links are readable with a screen reader and reachable by keyboard and switch access.
- [ ] Record, per account, which Terms version was accepted and the timestamp (UTC). Also record the Privacy Policy version shown. Decide a versioning scheme once the final text exists.
- [ ] When the Terms change materially, ask existing users to accept the new version.

## 2. In-app safety acknowledgement
- [ ] Show a short safety acknowledgement before first use (and again after a material change): Directionary is supplementary to O&M training and mobility aids; routes may be incomplete, inaccurate or outdated; there is no real-time obstacle detection and no guarantee of safe navigation; use your own judgement.
- [ ] Use the draft summary on `/agreement/` ("Before You Begin") as the basis for the in-app screen. It is a short summary, not a replacement for the Terms or Privacy Policy, and links to both. Wording is a draft awaiting GDS publication approval. Keep it consistent with the website's "A guide, not a guarantee." notice. Keep it short and screen-reader friendly. Record that it was acknowledged, with version and timestamp.

## 3. In-app route reporting
- [ ] Every route has a clearly labelled way to report it as inaccurate, potentially unsafe or inappropriate.
- [ ] Report captures route name or ID, approximate location, and a description of the problem. Do not ask for more personal data than needed.
- [ ] Decide who receives and reviews reports. Do not promise response times or outcomes in the UI.
- [ ] If a block or hide option exists for other users' content, document it. Update the Terms and Support page to match what exists.

## 4. Account deletion
- [ ] Confirm whether a user can start account deletion inside the app (app store policies expect this when accounts can be created; check current Apple and Google wording).
- [ ] Implement and test deletion of all associated personal data, including private and published routes, reports and FAQ questions linked to the account. The current app has no photo upload UI; include uploaded photos if that feature is added. Until then requests go by email to `directionary@guidedogs.org.sg`.
- [x] Policy decision: deleted data is not kept for a separate retention period.
- [ ] Confirm the live Firebase project's backup settings match that decision, and confirm how requesters are verified.

## 5. Actual personal data collection and retention
Complete this table from the app and its backend, then use it to finish the Privacy Policy and the store privacy forms (Apple privacy labels, Google Play Data safety). Verified facts only.

| Item | Collected? | Purpose | Visible to others? | Stored where | Retention |
|---|---|---|---|---|---|
| Email address | | | | | |
| Username / display name | | | | | |
| Sign-in method and any third-party sign-in | | | | | |
| Routes, directions, clues, landmarks (text) | | | | | |
| Audio, photos or other files in routes | | | | | |
| Location (foreground / background) | | | | | |
| Feedback, bug reports and FAQ questions | | | | | |
| Analytics / crash reporting (tool names) | | | | | |
| Push notification tokens | | | | | |
| Third-party services that process data | | | | | |

Current build notes: the app has no photo upload UI. Firebase Storage rules exist for a future photo feature, and that feature must delete uploaded photos when a route or account is deleted. The app initializes Firebase Messaging for foreground notifications but does not call `getToken` or store push notification tokens on the server. Confirm that again if push sending is added.

- [ ] Hosting provider and region(s); any transfer outside Singapore.
- [ ] Security measures that are actually in place (list only what is verified).
- [ ] Minimum age is 16: decide how the app applies it.
- [ ] Data breach response owner and process.
- [ ] Named contact able to handle access, correction and withdrawal-of-consent requests.

## Website follow-up once the above is confirmed
- [ ] Check `/privacy/` and `/privacy/play-store.html` against the release build and the store privacy forms.
- [ ] Add effective dates when the texts are approved.
