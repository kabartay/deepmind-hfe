# Submission (owner steps on Kaggle)

Everything here happens in the owner's browser; nothing is automated.

1. **Join** https://www.kaggle.com/competitions/hfe-competition and accept the rules. Done 2026-12-06.
2. **Submit a task** on https://www.kaggle.com/benchmarks/deepmind/hfe ("Submit a task"):
   - attach the image with "Choose file" and check that its name appears;
   - paste the prompt and the success criteria (the answer from `candidates/<id>/candidate.yaml`);
   - pick a task type and write a short description of the twist;
   - press Run. Each run spends the daily quota (USD 10, about USD 0.30-0.50 a run).
3. **Read every response** before submitting:
   - "I can't see an image" or a guessed number means the image was not attached: fix it and rerun;
   - "The model couldn't answer" is an error, not a failure: rerun once;
   - check the judge did not misread a right answer.
4. **Submit.** The official run gives each model 4 attempts and takes 10-20 minutes; Select stays
   disabled until it finishes.
5. **Select 2 finals** ("Select up to 2 tasks for final evaluation") before 2026-12-15 23:59 UTC.
   Done 2026-12-15 (D12).
6. **Record** each sandbox result in the candidate's `notes` and in docs/DESIGN.md section 4.

The repository is public since 2026-12-17 (DESIGN D13). Selected tasks may enter a future HFE dataset.
