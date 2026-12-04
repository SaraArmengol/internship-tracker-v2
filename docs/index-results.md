# MongoDB index results

Made by `nosql/indexes.py` from the current sample data.

## `activity_log`: `{application_id: 1, ts: -1}`

- Access pattern: show one application's timeline, newest event first
- Query: `find({application_id: 7}).sort({ts: -1})`
- Documents in the collection: 76

| | Plan | Returned | Documents examined | Index keys examined |
|---|---|---|---|---|
| Without index | SORT > COLLSCAN | 5 | 76 | 0 |
| With index | FETCH > IXSCAN | 5 | 5 | 5 |

## `interview_notes`: `{tags: 1, written_at: -1}`

- Access pattern: find the notes with a given tag, newest first
- Query: `find({tags: "sql"}).sort({written_at: -1})`
- Documents in the collection: 15

| | Plan | Returned | Documents examined | Index keys examined |
|---|---|---|---|---|
| Without index | SORT > COLLSCAN | 4 | 15 | 0 |
| With index | FETCH > IXSCAN | 4 | 4 | 4 |
