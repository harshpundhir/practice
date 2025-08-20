# pg_trgm

```
CREATE EXTENSION IF NOT exists pg_trgm
```

- similarity based on trigram similarity
- trigram: a sequence of three consecutive characters
- trigram similarity: number of trigrams that two strings share

```
SELECT similarity('hello', 'hallo');
```
- similarity: 0.8 -> because 'hello' and 'hallo' share 3 out of 4 trigrams

# fuzzystrmatch
```
CREATE EXTENSION IF NOT exists fuuzystrmatch
```
#### levenshtein distance and soundex

- levenshtein distance: number of characters that must be changed to change one string to another
- soundex: phonetic algorithm for indexing names by sound, as pronounced in English

