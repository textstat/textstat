"""Descriptors that give text classes their countable and filterable properties."""

from __future__ import annotations

import operator
from collections.abc import Callable
from dataclasses import dataclass
from types import FunctionType
from typing import Any, Generic, Self, TypeVar, cast, overload

Item = TypeVar("Item")
Value = TypeVar("Value")


@dataclass
class Comparison(Generic[Item]):
    """A condition on a property, such as `Word.length > 6`. Used by `filter`."""

    objtype: type[Item]
    property_name: str
    operation: Callable[[Any, Any], bool]
    other: object

    @property
    def collection(self) -> str:
        """The name of the property that holds the objects to compare."""
        return cast(Any, self.objtype).collection

    def compare(self, item: object) -> bool:
        return self.operation(getattr(item, self.property_name), self.other)


class Comparable(Generic[Item]):
    """What a filterable property returns when it is accessed on a class.

    Comparing it to a value makes a `Comparison`, instead of a bool.
    """

    def __init__(self, prop_name: str, objtype: type[Item]):
        self.prop_name = prop_name
        self.objtype = objtype

    def _comparison(self, operation: Callable, other: object) -> Comparison[Item]:
        return Comparison(self.objtype, self.prop_name, operation, other)

    def __eq__(self, other: object) -> Comparison[Item]:  # ty: ignore[incompatible-method-override]
        return self._comparison(operator.eq, other)

    def __ne__(self, other: object) -> Comparison[Item]:  # ty: ignore[incompatible-method-override]
        return self._comparison(operator.ne, other)

    def __lt__(self, other: object) -> Comparison[Item]:
        return self._comparison(operator.lt, other)

    def __gt__(self, other: object) -> Comparison[Item]:
        return self._comparison(operator.gt, other)

    def __le__(self, other: object) -> Comparison[Item]:
        return self._comparison(operator.le, other)

    def __ge__(self, other: object) -> Comparison[Item]:
        return self._comparison(operator.ge, other)

    def contains(self, other: object) -> Comparison[Item]:
        return self._comparison(operator.contains, other)

    def startswith(self, other: str) -> Comparison[Item]:
        return self._comparison(str.startswith, other)

    def endswith(self, other: str) -> Comparison[Item]:
        return self._comparison(str.endswith, other)


class _textstatproperty(Generic[Value]):
    def __init__(self, fget: Callable[[Any], Value]) -> None:
        self.fget = fget
        self.__doc__ = fget.__doc__

    @property
    def prop_name(self) -> str:
        return cast(FunctionType, self.fget).__name__

    def __set__(self, obj: object, value: object) -> None:
        raise AttributeError(f"can't set attribute '{self.prop_name}'")


class textproperty(_textstatproperty[Value]):
    """A list of parts of a text, such as its words.

    `Stats` adds a `unique_<name>`, `<singular name>_count` and
    `<singular name>_frequencies` property for each one.
    """

    @overload
    def __get__(self, obj: None, objtype: type) -> Self: ...
    @overload
    def __get__(self, obj: object, objtype: type | None = None) -> Value: ...
    def __get__(self, obj: object, objtype: Any = None) -> Any:
        return self if obj is None else self.fget(obj)


class filterableproperty(_textstatproperty[Value]):
    """A property that can be used in `filter`, such as `Word.length > 6`."""

    @overload
    def __get__(self, obj: None, objtype: type[Item]) -> Comparable[Item]: ...
    @overload
    def __get__(self, obj: object, objtype: type | None = None) -> Value: ...
    def __get__(self, obj: object, objtype: Any = None) -> Any:
        return Comparable(self.prop_name, objtype) if obj is None else self.fget(obj)


class typedproperty(_textstatproperty[Value]):
    """A `property` that can be used below `@citeable` without losing its type."""

    @overload
    def __get__(self, obj: None, objtype: type) -> Self: ...
    @overload
    def __get__(self, obj: object, objtype: type | None = None) -> Value: ...
    def __get__(self, obj: object, objtype: Any = None) -> Any:
        return self if obj is None else self.fget(obj)
