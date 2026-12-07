..............

RetryingExtractor uses inheritance to behave like an Extractor and composition to reuse another Extractor inside it.
This makes the code flexible and reusable because retry logic stays separate from extraction logic.
Yes, we can wrap a future ApiExtractor inside RetryingExtractor without changing its code, as long as it follows the Extractor interface.
