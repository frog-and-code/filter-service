# Filter Microservice
 
The filter microservice takes a list of records and one or more conditions, and returns only the records that match. When the request is valid, it responds with a list of matching records. When invalid, it responds with an error message.
 
| Request | Response |
|-|-|
| one condition | Every record that matches the condition. An empty list if none match. |
| multiple conditions | Every record that matches all conditions (`and`, the default) or at least one condition (`or`). |
 
Records are returned unchanged and in their original order.
 
### Request Fields
 
| Field | Required | Type | Default | Description |
|---|---|---|---|---|
| `records` | Y | list of objects | N/A | The records to filter. May be empty. |
| `conditions` | Y | list of objects | N/A | One or more conditions (see below). Must not be empty. |
| `logic` | N | string | `"and"` | `"and"` keeps records that match every condition. `"or"` keeps records that match at least one. |
 
### Condition Fields
 
| Field | Required | Type | Description |
|---|---|---|---|
| `field` | Y | string | Name of the record field to test. Records without this field never match. |
| `operator` | Y | string | One of the operators listed below. |
| `value` | Y | any JSON value | The value to compare against. |
 
### Operators
 
| Operator | Matches when... |
|---|---|
| `eq` | The field is equal to `value`. |
| `contains` | A string field includes `value` as a substring, or a list field has `value` as one of its items. |
| `gt` | The field is greater than `value`. |
| `lt` | The field is less than `value`. |
 
Values that can't be compared, such as a string field against a number `value`, simply don't match.
 
## Example Requests
 
The examples below use these maze cells:
 
```json
[
    {"row": 0, "col": 0, "walls": 2, "distance": 0},
    {"row": 3, "col": 4, "walls": 3, "distance": 12},
    {"row": 1, "col": 2, "walls": 3, "distance": 5},
    {"row": 2, "col": 2, "walls": 1, "distance": 7}
]
```
 
Exact match, dead ends (cells with 3 walls):
 
```json
{
    "records": [
        {"row": 0, "col": 0, "walls": 2, "distance": 0},
        {"row": 3, "col": 4, "walls": 3, "distance": 12},
        {"row": 1, "col": 2, "walls": 3, "distance": 5},
        {"row": 2, "col": 2, "walls": 1, "distance": 7}
    ],
    "conditions": [
        {"field": "walls", "operator": "eq", "value": 3}
    ]
}
```
 
Greater than, cells more than 6 steps from the start:
 
```json
{
    "records": [
        {"row": 0, "col": 0, "walls": 2, "distance": 0},
        {"row": 3, "col": 4, "walls": 3, "distance": 12},
        {"row": 1, "col": 2, "walls": 3, "distance": 5},
        {"row": 2, "col": 2, "walls": 1, "distance": 7}
    ],
    "conditions": [
        {"field": "distance", "operator": "gt", "value": 6}
    ]
}
```
 
AND, dead ends more than 6 steps from the start:
 
```json
{
    "records": [
        {"row": 0, "col": 0, "walls": 2, "distance": 0},
        {"row": 3, "col": 4, "walls": 3, "distance": 12},
        {"row": 1, "col": 2, "walls": 3, "distance": 5},
        {"row": 2, "col": 2, "walls": 1, "distance": 7}
    ],
    "conditions": [
        {"field": "walls", "operator": "eq", "value": 3},
        {"field": "distance", "operator": "gt", "value": 6}
    ]
}
```
 
OR, cells at the start or with only 1 wall:
 
```json
{
    "records": [
        {"row": 0, "col": 0, "walls": 2, "distance": 0},
        {"row": 3, "col": 4, "walls": 3, "distance": 12},
        {"row": 1, "col": 2, "walls": 3, "distance": 5},
        {"row": 2, "col": 2, "walls": 1, "distance": 7}
    ],
    "conditions": [
        {"field": "distance", "operator": "lt", "value": 1},
        {"field": "walls", "operator": "lt", "value": 2}
    ],
    "logic": "or"
}
```
 
## Example Responses
 
Successful request (always a list, even for one match):
 
```json
{
    "status": "ok",
    "records": [
        {"row": 3, "col": 4, "walls": 3, "distance": 12}
    ]
}
```
 
Successful request with no matches (an empty list, not an error):
 
```json
{
    "status": "ok",
    "records": []
}
```