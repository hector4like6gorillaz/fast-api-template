from math import ceil
from typing import Any, Dict, Generic, List, Optional, Type, TypeVar

from pydantic import BaseModel, ValidationError
from pydantic.generics import GenericModel
from sqlalchemy import func, select, Select
from sqlalchemy.ext.asyncio import AsyncSession

from app.shared.pagination.validation_errors import PaginationFormatError
from app.shared.pagination.user_schemas import PaginationParams

T = TypeVar("T", bound=BaseModel)


class PaginatedResult(GenericModel, Generic[T]):
    """
    A generic container for paginated query results.

    This class should be instantiated using the `create` classmethod, which
    handles the calculation of pagination details and robust error handling.

    Attributes:
        results (List[T]): The list of items for the current page.
        pagination (Dict[str, Any]): A dictionary containing pagination metadata.
    """

    results: List[T]
    pagination: Dict[str, Any]

    @classmethod
    def create(
        cls,
        results: List[T],
        pagination_params: PaginationParams,
        total_items: int,
        base_url: str,
    ) -> "PaginatedResult[T]":
        """
        Creates a PaginatedResult instance with calculated pagination details.

        This factory method abstracts the complexity of calculating total pages,
        and constructing next/previous page URLs. It also provides a centralized
        point for validation and error handling.

        Args:
            results (List[T]): The list of paginated items.
            pagination_params (PaginationParams): The pagination parameters
                (page, limit, search) from the request.
            total_items (int): The total number of items across all pages.
            base_url (str): The base URL for generating pagination links.

        Returns:
            PaginatedResult[T]: A new instance of the PaginatedResult.

        Raises:
            PaginationFormatError: If the resulting data fails Pydantic validation.
        """
        total_pages = (
            ceil(total_items / pagination_params.limit)
            if pagination_params.limit > 0
            else 0
        )
        current_page = pagination_params.page

        pagination_dict = {
            "perPage": pagination_params.limit,
            "currentPage": current_page,
            "totalPages": total_pages,
            "totalItems": total_items,
            "nextPage": cls._build_url(
                base_url,
                current_page + 1,
                pagination_params.limit,
                total_pages,
                pagination_params.search,
            ),
            "prevPage": cls._build_url(
                base_url,
                current_page - 1,
                pagination_params.limit,
                total_pages,
                pagination_params.search,
            ),
        }

        try:
            return cls(results=results, pagination=pagination_dict)
        except ValidationError as e:
            # This will now correctly catch validation errors during pydantic's own init
            raise PaginationFormatError(data=e.errors())

    @staticmethod
    def _build_url(
        base_url: str,
        page: int,
        limit: int,
        total_pages: int,
        search: Optional[str],
    ) -> Optional[str]:
        """
        Builds the URL for the next or previous page.

        Args:
            base_url (str): The base URL for the endpoint.
            page (int): The page number to include in the URL.
            limit (int): The number of items per page.
            total_pages (int): The total number of pages available.
            search (Optional[str]): An optional search query to include.

        Returns:
            Optional[str]: The constructed URL, or None if the page is out of bounds.
        """
        if page <= 0 or page > total_pages:
            return None

        url = f"{base_url}?page={page}&limit={limit}"
        if search:
            url += f"&search={search}"
        return url


async def paginate(
    query: Select,
    session: AsyncSession,
    pagination: PaginationParams,
    response_schema: Type[T],
    base_url: str = "",
) -> PaginatedResult[T]:
    """
    Applies pagination to a SQLAlchemy query and returns a PaginatedResult.

    This function automates the process of counting total items, applying
    limit/offset to the query, and wrapping the results in a
    PaginatedResult object.

    Args:
        query (Select): The SQLAlchemy select statement to paginate.
        session (AsyncSession): The database session to use for query execution.
        pagination (PaginationParams): The pagination parameters from the request.
        base_url (str): The base URL for generating next/prev pagination links.
        response_schema (Type[T]): The Pydantic schema to validate the results against.

    Returns:
        PaginatedResult[T]: A paginated result object containing the query
        results and pagination metadata.
    """
    # --- Get the total count of items
    count_query = select(func.count()).select_from(query.alias())
    total_items = await session.scalar(count_query) or 0

    # --- Apply limit and offset
    paginated_query = query.limit(pagination.limit).offset(
        (pagination.page - 1) * pagination.limit
    )
    result = await session.execute(paginated_query)
    rows = result.scalars().all()

    # --- Validate the rows against the response schema
    validated_results = [
        response_schema.model_validate(row, from_attributes=True) for row in rows
    ]

    return PaginatedResult.create(
        results=validated_results,
        pagination_params=pagination,
        total_items=total_items,
        base_url=base_url,
    )
