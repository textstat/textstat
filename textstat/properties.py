"""Descriptors that give text classes their countable and filterable properties."""

from __future__ import annotations

import operator
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass
class Comparison:
    """A condition on a property, such as `Word.length > 6`. Used by `filter`."""

    objtype: type
    property_name: str
    operation: Callable[[Any, Any], bool]
    other: object

    @property
    def collection(self) -> str:
        """The name of the property that holds the objects to compare."""
        return self.objtype.collection

    def compare(self, item: object) -> bool:
        return self.operation(getattr(item, self.property_name), self.other)


class Comparable:
    """What a filterable property returns when it is accessed on a class.

    Comparing it to a value makes a `Comparison`, instead of a bool.
    """

    def __init__(self, prop_name: str, objtype: type):
        self.prop_name = prop_name
        self.objtype = objtype

    def _comparison(self, operation: Callable, other: object) -> Comparison:
        return Comparison(self.objtype, self.prop_name, operation, other)

    def __eq__(self, other: object) -> Comparison:  # type: ignore[override]
        return self._comparison(operator.eq, other)

    def __ne__(self, other: object) -> Comparison:  # type: ignore[override]
        return self._comparison(operator.ne, other)

    def __lt__(self, other: object) -> Comparison:
        return self._comparison(operator.lt, other)

    def __gt__(self, other: object) -> Comparison:
        return self._comparison(operator.gt, other)

    def __le__(self, other: object) -> Comparison:
        return self._comparison(operator.le, other)

    def __ge__(self, other: object) -> Comparison:
        return self._comparison(operator.ge, other)

    def contains(self, other: object) -> Comparison:
        return self._comparison(operator.contains, other)

    def startswith(self, other: str) -> Comparison:
        return self._comparison(str.startswith, other)

    def endswith(self, other: str) -> Comparison:
        return self._comparison(str.endswith, other)


class _textstatproperty:
    def __init__(self, fget: Callable) -> None:
        self.fget = fget
        self.__doc__ = fget.__doc__

    @property
    def prop_name(self) -> str:
        return self.fget.__name__

    def __set__(self, obj, value):
        raise AttributeError(f"can't set attribute '{self.prop_name}'")


class textproperty(_textstatproperty):
    """A list of parts of a text, such as its words.

    `Stats` adds a `unique_<name>`, `<singular name>_count` and
    `<singular name>_frequencies` property for each one.
    """

    def __get__(self, obj, objtype=None) -> Any:
        return self if obj is None else self.fget(obj)


class filterableproperty(_textstatproperty):
    """A property that can be used in `filter`, such as `Word.length > 6`."""

    def __get__(self, obj, objtype=None) -> Any:
        return Comparable(self.prop_name, objtype) if obj is None else self.fget(obj)
