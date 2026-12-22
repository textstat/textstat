"""Decorator for adding citation metadata to methods."""

from __future__ import annotations

import functools
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, Generic, Protocol, Self, TypeVar, overload

from textstat.formula import Formula
from textstat.properties import typedproperty

from .formatters import get_formatter, list_formatters
from .metadata import Citation

Result = TypeVar("Result")


class CitableMethod(Generic[Result]):
    """Wrapper for methods with citation metadata.

    This descriptor enables dual access patterns:
    - Instance access (text.method()): Returns bound method that works normally
    - Class access (Text.method): Returns CitableMethod for citation access

    Attributes:
        func: The original function being wrapped
        citation: Citation metadata for this method
    """

    # Copied from the function
    __name__: str
    __qualname__: str

    def __init__(
        self,
        func: Callable[..., Result],
        citation: Citation,
        instance: Any = None,
        owner: type | None = None,
    ):
        self.func = func
        self.citation = citation
        self.instance = instance
        self.owner = owner

        functools.update_wrapper(self, func)

    def __repr__(self) -> str:
        """Return a string representation similar to functions/methods."""
        if self.instance is not None:
            return f"<bound citeable method {self.__qualname__} of {self.instance!r}>"
        else:
            return f"<citeable function {self.__qualname__} at {hex(id(self))}>"

    def __get__(self, instance: Any, owner: type | None = None) -> Self:
        """Descriptor protocol: handle instance vs class access.

        Args:
            instance: The instance accessing the method (None for class access).
            owner: The class that owns the method.

        Returns:
            For instance access: a new CitableMethod bound to the instance
            For class access: a new CitableMethod for citation access
        """
        # This object is shared by all instances of the class, so it can't hold
        # the instance itself.
        return type(self)(self.func, self.citation, instance, owner)

    def __call__(self, *args: Any, **kwargs: Any) -> Result:
        """Call the wrapped function.

        Handles four cases:
        - Method called on instance: self.instance is set, inject it as first arg
        - Method called on class with explicit instance: pass args through
        - Method called on class without instance: error!
        - Standalone function: both are None, pass args directly
        """
        if self.instance is not None:
            # Called as a method on an instance (e.g., text.method())
            return self.func(self.instance, *args, **kwargs)
        elif self.owner is not None:
            # Called on class (e.g., Text.method(...))
            # Check if first arg is an instance - if so, it's an explicit unbound call
            if args and isinstance(args[0], self.owner):
                # Called with explicit instance (e.g., Text.method(instance))
                return self.func(*args, **kwargs)
            else:
                # Called without proper instance - this is an error
                raise TypeError(
                    f"{self.owner.__name__}.{self.__name__}() missing required "
                    f"positional argument: 'self' (must be called on an instance)"
                )
        else:
            # Called as a standalone function
            return self.func(*args, **kwargs)

    def cite(self, style: str = "harvard") -> str:
        """Generate citation in specified style.

        Args:
            style: Citation style name (e.g., "harvard", "apa", "mla").

        Returns:
            Formatted citation string.

        Raises:
            ValueError: If the citation style is unknown.

        Example:
            >>> Text.flesch_reading_ease.cite("harvard")
            "Flesch, R. (1948) 'A new readability yardstick'..."
        """
        return get_formatter(style).format(self.citation)

    @property
    def citation_styles(self) -> list[str]:
        """List available citation styles.

        Returns:
            Sorted list of available citation style names.

        Example:
            >>> Text.flesch_reading_ease.citation_styles
            ['apa', 'bibtex', 'chicago', 'harvard', 'mla']
        """
        return list_formatters()


class CitableProperty(CitableMethod[Result]):
    """A property with citation metadata.

    On an instance (text.reading_time) it is the value of the property. On the class
    (Text.reading_time) it gives access to the citation.
    """

    def __repr__(self) -> str:
        return f"<citeable property {self.__qualname__} at {hex(id(self))}>"

    # On an instance this gives the value, and not a method
    @overload
    def __get__(self, instance: None, owner: type) -> Self: ...
    @overload
    def __get__(self, instance: object, owner: type | None = None) -> Result: ...
    def __get__(  # ty: ignore[incompatible-method-override]
        self, instance: Any, owner: type | None = None
    ) -> Any:
        if instance is None:
            return super().__get__(None, owner)
        return self.func(instance)


if TYPE_CHECKING:  # pragma: no cover

    class CitableFormula(CitableMethod[float]):
        """What a cited formula is for type checkers, so that they know `rounding`."""

        def __call__(self, *args: Any, rounding: int | None = None) -> float: ...


class _Decorator(Protocol):  # pragma: no cover
    @overload
    def __call__(self, target: typedproperty[Result], /) -> CitableProperty[Result]: ...
    @overload
    def __call__(self, target: property, /) -> CitableProperty[Any]: ...
    @overload
    def __call__(self, target: Formula, /) -> CitableFormula: ...
    @overload
    def __call__(self, target: Callable[..., Result], /) -> CitableMethod[Result]: ...


def citeable(**metadata: Any) -> _Decorator:
    """Decorator to add citation metadata to a method.

    This decorator wraps a method with citation information, allowing users to:
    1. Call the method normally from instances
    2. Access citation information from the class

    Args:
        **metadata: Citation metadata fields (authors, title, year, etc.)
            See Citation class for available fields.

    Returns:
        Decorator function that wraps the method.

    Raises:
        TypeError: If required citation fields are missing.

    Example:
        ```
        @citeable(
            authors=["Flesch, R."],
            title="A new readability yardstick",
            year=1948,
            source=JournalSource(
                name="Journal of Applied Psychology",
                volume=32,
                issue=3,
                pages="221-233",
            ),
            doi="10.1037/h0057532",
        )
        def flesch_reading_ease(self) -> float:
            return (
                206.835
                - (1.015 * self.avg("words", per="sentences"))
                - (84.6 * self.avg("syllables", per="words"))
            )
        ```

    Usage:
        ```
        # Normal method call
        text = Text("Example text")
        score = text.flesch_reading_ease()  # Returns float

        # Citation access
        citation = Text.flesch_reading_ease.cite("harvard")  # Returns string
        metadata = Text.flesch_reading_ease.citation  # Returns Citation object
        styles = Text.flesch_reading_ease.citation_styles  # Returns list
        ```
    """

    def decorator(target: Callable | property | typedproperty, /) -> Any:
        """Inner decorator that creates CitableMethod wrapper.

        Args:
            func: The function to decorate.

        Returns:
            CitableMethod wrapper around the function.
        """
        if isinstance(target, (property, typedproperty)):
            wrapper, func = CitableProperty, target.fget
        else:
            wrapper, func = CitableMethod, target

        if not callable(func):
            raise TypeError(f"Cannot decorate {type(func).__name__}: not callable")

        return wrapper(func, Citation(**metadata))

    return decorator
