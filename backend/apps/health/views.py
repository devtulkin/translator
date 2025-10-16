from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.status import HTTP_200_OK


@api_view(["GET"])
def health_check(request: Request) -> Response:
    """Return a basic health status payload."""

    return Response({"status": "ok"}, status=HTTP_200_OK)
