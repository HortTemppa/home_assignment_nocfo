## Generate the report

```py
python run.py
```

## Description

I wrapped the main matching functions with wrapper decorators that map the arguments to dataclass models. Propably just mapping in beginning of the functions would've just as fine though. Pydantic could be used for more robust validation etc. but for this task I didn't want to introduce any dependencies that are not typically distributed with Python, so it can be ran without installing anything extra.

Scoring the different signals is simple: each signal gets 1 point if it matches well with the compared transaction/attachment.
- For transaction amount vs attachment amount I just chose that they must match exactly to get a point. 
- For date matches I experimented with different thresholds for best result and ended up in max 1 day difference in the transaction date and the date from attachment date fields that was nearest to transaction date.
- For matching the transaction contact with attachment I used SequenceMatcher from difflib that provides a numeric representation of similarity of sequences. I ended up giving one point if the similarity was above 0.8.

The overall score threshold I ended up setting to 3 points as with 2 points as threshold there were false positives.

Running the script with the given data set we end up with two false negatives and no false positives.

## Tests

I also added some unit tests for the match scoring function. The test cases should be refined still to cover some border cases etc. The test can be ran with `python3 -m unittest src.tests.test_match_scoring`
