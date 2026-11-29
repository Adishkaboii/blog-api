from rest_framework.pagination import PageNumberPagination

POSTS_PAGE_SIZE = 10

class PostPagination(PageNumberPagination):
    """Paginate posts using a fixed page size."""

    page_size = POSTS_PAGE_SIZE
