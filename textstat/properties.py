"""Descriptors that give text classes their countable and filterable properties."""

from __future__ import annotations

import operator
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from types import FunctionType
from typing import Any, Generic, Self, TypeVar, cast, overload

Item = TypeVar("Item")
Value = TypeVar("Value")


class Condition(Generic[Item]):
    """Something that is true or false for a word or sentence. Used by `filter`.

    Combine conditions with `&` (and), `|` (or) and `~` (not). Python doesn't let a
    class change what `and`, `or` and `not` do, so those raise an error.
    """

    objtype: type[Item]

    @property
    def collection(self) -> str:
        """The name of the property that holds the objects to compare."""
        return cast(Any, self.objtype).collection

    def compare(self, item: object) -> bool:
        """Whether the condition is true for a word or sentence."""
        raise NotImplementedError

    def __and__(self, other: Condition[Item]) -> Condition[Item]:
        return self.__combine(all, other)

    def __or__(self, other: Condition[Item]) -> Condition[Item]:
        return self.__combine(any, other)

    def __invert__(self) -> Condition[Item]:
        return Negation(self.objtype, self)

    def __combine(self, operation: Callable, other: Condition[Item]) -> Condition[Item]:
        if not isinstance(other, Condition):
            return NotImplemented
        if self.collection != other.collection:
            raise TypeError(
                f"Can't combine a condition on {self.collection} with one on "
                f"{other.collection}"
            )
        return Combination(self.objtype, operation, (self, other))

    def __bool__(self) -> bool:
        raise TypeError(
            "A condition has no value of its own. To combine conditions, use & | ~ "
            "instead of `and`, `or` and `not`, with parentheses: "
            "(Word.length > 3) & (Word.length < 6)"
        )


@dataclass
class Combination(Condition[Item]):
    """Conditions that are combined with `&` or `|`."""

    objtype: type[Item]
    operation: Callable[[Iterable[bool]], bool]
    conditions: tuple[Condition[Item], ...]

    def compare(self, item: object) -> bool:
        return self.operation(condition.compare(item) for condition in self.conditions)


@dataclass
class Negation(Condition[Item]):
    """The opposite of a condition, made with `~`."""

    objtype: type[Item]
    condition: Condition[Item]

    def compare(self, item: object) -> bool:
        return not self.condition.compare(item)


@dataclass
class Comparison(Condition[Item]):
    """A condition on a property, such as `Word.length > 6`."""

    objtype: type[Item]
    property_name: str
    operation: Callable[[Any, Any], bool]
    other: object

    def compare(self, item: object) -> bool:
        return self.operation(getattr(item, self.property_name), self.other)


class Comparable(Condition[Item]):
    """What a filterable property returns when it is accessed on a class.

    Comparing it to a value makes a `Comparison`, instead of a bool. Without a
    comparison, it is the condition that the property is true, such as
    `Word.is_difficult`.
    """

    def __init__(self, prop_name: str, objtype: type[Item]):
        self.prop_name = prop_name
        self.objtype = objtype

    def compare(self, item: object) -> bool:
        return bool(getattr(item, self.prop_name))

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

    def _value(self, obj: object) -> Any:
        """The value for an object, which is only calculated the first time.

        The text of an object can't change, so its properties can't either. Callers get
        a copy of a collection, so that changing it doesn't change the stored value.
        """
        # The key is the property and not its name, because a subclass can use the
        # property that it replaces, with `super()`
        cache = vars(obj).setdefault("_cache", {})
        if self not in cache:
            cache[self] = self.fget(obj)

        value = cache[self]
        return value.copy() if isinstance(value, (list, set, dict)) else value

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
        return self if obj is None else self._value(obj)


class filterableproperty(_textstatproperty[Value]):
    """A property that can be used in `filter`, such as `Word.length > 6`."""

    @overload
    def __get__(self, obj: None, objtype: type[Item]) -> Comparable[Item]: ...
    @overload
    def __get__(self, obj: object, objtype: type | None = None) -> Value: ...
    def __get__(self, obj: object, objtype: Any = None) -> Any:
        return Comparable(self.prop_name, objtype) if obj is None else self._value(obj)


class typedproperty(_textstatproperty[Value]):
    """A `property` that can be used below `@citeable` without losing its type."""

    @overload
    def __get__(self, obj: None, objtype: type) -> Self: ...
    @overload
    def __get__(self, obj: object, objtype: type | None = None) -> Value: ...
    def __get__(self, obj: object, objtype: Any = None) -> Any:
        return self if obj is None else self._value(obj)
