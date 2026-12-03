import sys
import zmq

DEFAULT_PORT = 6002

# Code pattern for default/user inputted port adapted from input-validation microservice for CS361 group
def get_port(args):
    if not args:
        return DEFAULT_PORT

    try:
        port = int(args[0])
    except ValueError:
        sys.exit("Port must be a number")
    if not 1 <= port <= 65535:
        sys.exit("Port must be between 1 and 65535")
    return port

class RequestError(Exception):
    """Request is invalid, respond with error."""

def is_equal(record_value, filter_value):
    return record_value == filter_value

def is_contained(record_value, filter_value):
    return filter_value in record_value

def is_greater_than(record_value, filter_value):
    return record_value > filter_value

def is_less_than(record_value, filter_value):
    return record_value < filter_value

OPERATORS = {
    "eq": is_equal,
    "contains": is_contained,
    "gt": is_greater_than,
    "lt": is_less_than
}

def compare(record_value, operator, filter_value):
    try:
        return OPERATORS[operator](record_value, filter_value)
    except TypeError:
        return False

def record_matches(record, condition):
    field = condition["field"]

    if field not in record:
        return False

    return compare(record[field], condition["operator"], condition["value"])


def validate_request(request):
    if not isinstance(request, dict):
        raise RequestError("Request must be valid JSON.")

    for val in ("records", "conditions"):
        if val not in request:
            raise RequestError(f"Missing required field: '{val}.")

def validate_records(records):
    if not isinstance(records, list) or not all(isinstance(record, dict) for record in records):
        raise RequestError("Records must be a list of objects.")

def validate_single_condition(condition):
    required = ("field", "operator", "value")

    if not isinstance(condition, dict) or not all(key in condition for key in required):
        raise RequestError("Each condition must include 'field', 'operator', and 'value'.")

    if not isinstance(condition["field"], str):
        raise RequestError("Condition field must be a string.")

    operator = condition["operator"]

    if not isinstance(operator, str) or operator not in OPERATORS:
        raise RequestError("Unknown operator, check README.")

def validate_conditions(conditions):
    if not isinstance(conditions, list) or not conditions:
        raise RequestError("Conditions must be be a non-empty list.")

    for condition in conditions:
        validate_single_condition(condition)

def get_combination(logic):

    if logic not in ("and", "or"):
        raise RequestError("Logic must be 'and' or 'or'.")

    return all if logic == "and" else any

def format_request(request):
    validate_request(request)
    validate_records(request["records"])
    validate_conditions(request["conditions"])
    combine = get_combination(request.get("logic", "and"))

    return [
        record for record in request["records"]
        if combine(record_matches(record, condition) for condition in request["conditions"])
    ]

def handle_req(request):
    try: 
        return {"status": "ok", "records": format_request(request)}
    except RequestError as e:
        return {"status": "error", "message": str(e)}

def main():
    port = get_port(sys.argv[1:])
    address = f"tcp://*:{port}"
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind(address)
    print(f"Randomization service listening on {address}")

    try: 
        while True:
            try: 
                request = socket.recv_json()
            except ValueError:
                socket.send_json({"status": "error", "message": "Request must be valid JSON."})
                continue
            socket.send_json(handle_req(request))
    except KeyboardInterrupt:
        print("\n Shutting down.")
    finally: 
        socket.close()
        context.term()


if __name__ == "__main__":
    main()