"""A tiny in-memory stand-in for a MongoDB-style query matcher.

This reproduces the actual root cause of NoSQL injection: a field value
from client JSON is passed straight into a query without checking that
it's the plain scalar type the developer assumed (a string), so a client
who submits an *object* instead -- e.g. {"$ne": ""} -- gets operator
semantics instead of an equality check.
"""
import re


def _match_value(actual, expected) -> bool:
    if isinstance(expected, dict):
        for op, arg in expected.items():
            if op == "$ne":
                if actual == arg:
                    return False
            elif op == "$eq":
                if actual != arg:
                    return False
            elif op == "$gt":
                if not (isinstance(actual, (int, float)) and actual > arg):
                    return False
            elif op == "$lt":
                if not (isinstance(actual, (int, float)) and actual < arg):
                    return False
            elif op == "$in":
                if actual not in arg:
                    return False
            elif op == "$regex":
                if not isinstance(actual, str) or not re.search(arg, actual):
                    return False
            else:
                return False
        return True
    return actual == expected


def find_one(collection, query: dict):
    for doc in collection:
        if all(_match_value(doc.get(k), v) for k, v in query.items()):
            return doc
    return None
