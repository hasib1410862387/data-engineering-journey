# Assignment 7 — My City Report

- **My mobile number's last digit:** 4
- **City intentionally omitted:** Rajshahi

## Duplicate City Handling

I chose to stop the pipeline with a clear error message when duplicate city names are found. This prevents ambiguous manager assignments and avoids incorrect revenue reporting. The validation checks the city column before merging the city data with orders. One possible downside is that even if duplicate entries have the same manager, the pipeline will stop until the duplicate is corrected.

## AI Usage Note

I used ChatGPT to understand Pandas operations, debug issues, and learn about data cleaning, merging, timezone conversion, and grouping. I reviewed and ran the code myself and checked the results of each experiment to understand the behavior of the pipeline.