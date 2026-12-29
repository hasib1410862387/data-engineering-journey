# Assignment 7 — My City Report

- **My mobile number's last digit:** 4
- **City intentionally omitted:** Rajshahi

## Duplicate City Handling

I chose to stop the pipeline with a clear error message when duplicate city names are found. This prevents ambiguous manager assignments and avoids incorrect revenue reporting. The validation checks the city column before merging the city data with orders. One possible downside is that even if duplicate entries have the same manager, the pipeline will stop until the duplicate is corrected.

## AI Usage Note

I used ChatGPT to solve the environment setup issue and debug issues for couple of times. Also I used chatgtp to review my code and result.
